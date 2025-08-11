import requests
import json
import logging
import time
from typing import Dict, Any, Optional, Tuple
from models import JiraConfig, JiraTicketLog, Vulnerability
from app import db

logger = logging.getLogger(__name__)

class JiraService:
    def __init__(self):
        self.config = None
        self.session = requests.Session()
        self.max_retries = 3
        self.retry_delay = 2  # seconds
        
    def load_config(self) -> bool:
        """Load active Jira configuration"""
        try:
            self.config = JiraConfig.query.filter_by(is_active=True).first()
            if not self.config:
                logger.error("No active Jira configuration found")
                return False
            
            # Set up authentication
            self.session.auth = (self.config.username, self.config.api_token)
            self.session.headers.update({
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            })
            return True
        except Exception as e:
            logger.error(f"Failed to load Jira configuration: {str(e)}")
            return False
    
    def test_connection(self) -> Tuple[bool, str]:
        """Test Jira connection and credentials"""
        if not self.load_config() or not self.config:
            return False, "No active Jira configuration found"
        
        try:
            url = f"{self.config.jira_url}/rest/api/3/myself"
            response = self.session.get(url, timeout=10)
            
            if response.status_code == 200:
                user_info = response.json()
                return True, f"Connected as {user_info.get('displayName', 'Unknown')}"
            else:
                return False, f"Authentication failed: {response.status_code}"
                
        except requests.exceptions.RequestException as e:
            return False, f"Connection error: {str(e)}"
    
    def get_severity_priority_mapping(self) -> Dict[str, str]:
        """Map vulnerability severity to Jira priority"""
        return {
            'critical': 'Highest',
            'high': 'High', 
            'medium': 'Medium',
            'low': 'Low'
        }
    
    def create_ticket_description(self, vulnerability: Vulnerability) -> str:
        """Create detailed ticket description"""
        description = f"""
**Vulnerability Details**

*File:* {vulnerability.file_path}
*Line Number:* {vulnerability.line_number}
*Severity:* {vulnerability.severity.upper()}
*Type:* {vulnerability.vulnerability_type}

**Description**
{vulnerability.description}
"""
        
        if vulnerability.recommendation:
            description += f"""
**Recommendation**
{vulnerability.recommendation}
"""
        
        if vulnerability.cve_id:
            description += f"""
**CVE Information**
*CVE ID:* {vulnerability.cve_id}
"""
            if vulnerability.cve_details:
                description += f"*Details:* {vulnerability.cve_details}\n"
        
        if vulnerability.impact:
            description += f"""
**Business Impact**
{vulnerability.impact}
"""
        
        if vulnerability.references:
            description += f"""
**References**
{vulnerability.references}
"""
        
        description += f"""
**Scan Information**
*Scan ID:* {vulnerability.scan_id}
*Detected:* {vulnerability.created_at.strftime('%Y-%m-%d %H:%M:%S UTC')}
"""
        
        return description
    
    def create_jira_ticket(self, vulnerability: Vulnerability) -> Tuple[bool, str, Optional[str]]:
        """
        Create a Jira ticket for a vulnerability
        Returns: (success, message, ticket_key)
        """
        if not self.config:
            if not self.load_config() or not self.config:
                return False, "Jira configuration not available", None
        
        attempt = 1
        last_error = ""
        
        while attempt <= self.max_retries:
            try:
                # Log the attempt
                log_entry = JiraTicketLog(
                    vulnerability_id=vulnerability.id,
                    attempt_number=attempt,
                    status="attempting"
                )
                db.session.add(log_entry)
                db.session.commit()
                
                # Prepare ticket data
                severity_priority_map = self.get_severity_priority_mapping()
                priority = severity_priority_map.get(vulnerability.severity.lower(), 'Medium')
                
                summary = f"[{vulnerability.severity.upper()}] {vulnerability.vulnerability_type} in {vulnerability.file_path}:{vulnerability.line_number}"
                description = self.create_ticket_description(vulnerability)
                
                ticket_data = {
                    "fields": {
                        "project": {
                            "key": self.config.project_key
                        },
                        "summary": summary,
                        "description": {
                            "type": "doc",
                            "version": 1,
                            "content": [
                                {
                                    "type": "paragraph",
                                    "content": [
                                        {
                                            "type": "text",
                                            "text": description
                                        }
                                    ]
                                }
                            ]
                        },
                        "issuetype": {
                            "name": self.config.issue_type
                        },
                        "priority": {
                            "name": priority
                        }
                    }
                }
                
                # Add assignee if available
                if vulnerability.assignee_email:
                    # First, try to find the user by email
                    user_search_url = f"{self.config.jira_url}/rest/api/3/user/search"
                    user_params = {"query": vulnerability.assignee_email}
                    user_response = self.session.get(user_search_url, params=user_params, timeout=10)
                    
                    if user_response.status_code == 200:
                        users = user_response.json()
                        if users:
                            ticket_data["fields"]["assignee"] = {
                                "accountId": users[0]["accountId"]
                            }
                            logger.info(f"Assigned ticket to {users[0]['displayName']}")
                
                # Create the ticket
                url = f"{self.config.jira_url}/rest/api/3/issue"
                response = self.session.post(url, json=ticket_data, timeout=30)
                
                if response.status_code == 201:
                    ticket_info = response.json()
                    ticket_key = ticket_info["key"]
                    ticket_url = f"{self.config.jira_url}/browse/{ticket_key}"
                    
                    # Update vulnerability record
                    vulnerability.jira_ticket_key = ticket_key
                    vulnerability.jira_ticket_url = ticket_url
                    vulnerability.ticket_status = "created"
                    
                    # Log success
                    log_entry.status = "success"
                    log_entry.jira_response = json.dumps(ticket_info)
                    
                    db.session.commit()
                    
                    logger.info(f"Created Jira ticket {ticket_key} for vulnerability {vulnerability.id}")
                    return True, f"Ticket created: {ticket_key}", ticket_key
                
                else:
                    try:
                        error_response = response.json()
                        if "errors" in error_response and "project" in error_response["errors"]:
                            error_msg = f"Invalid project key '{self.config.project_key}'. Please check your Jira configuration."
                        else:
                            error_msg = f"Jira API error {response.status_code}: {response.text}"
                    except:
                        error_msg = f"Jira API error {response.status_code}: {response.text}"
                    
                    logger.error(error_msg)
                    last_error = error_msg
                    
                    # Log the error
                    log_entry.status = "failed"
                    log_entry.error_message = error_msg
                    log_entry.jira_response = response.text
                    
                    db.session.commit()
                    
                    # Don't retry on client errors (4xx)
                    if 400 <= response.status_code < 500:
                        vulnerability.ticket_status = "failed"
                        vulnerability.error_message = error_msg
                        db.session.commit()
                        return False, error_msg, None
                    
            except requests.exceptions.RequestException as e:
                error_msg = f"Network error on attempt {attempt}: {str(e)}"
                logger.error(error_msg)
                last_error = error_msg
                
                # Log the error
                log_entry.status = "failed"
                log_entry.error_message = error_msg
                db.session.commit()
                
            except Exception as e:
                error_msg = f"Unexpected error on attempt {attempt}: {str(e)}"
                logger.error(error_msg)
                last_error = error_msg
                
                # Log the error
                log_entry.status = "failed"
                log_entry.error_message = error_msg
                db.session.commit()
            
            # Wait before retry
            if attempt < self.max_retries:
                logger.info(f"Retrying in {self.retry_delay} seconds...")
                time.sleep(self.retry_delay)
                self.retry_delay *= 2  # Exponential backoff
            
            attempt += 1
        
        # All attempts failed
        vulnerability.ticket_status = "failed"
        vulnerability.error_message = last_error
        db.session.commit()
        
        return False, f"Failed after {self.max_retries} attempts. Last error: {last_error}", None
    
    def batch_create_tickets(self, vulnerability_ids: list) -> Dict[str, Any]:
        """Create tickets for multiple vulnerabilities"""
        results = {
            "total": len(vulnerability_ids),
            "successful": 0,
            "failed": 0,
            "details": []
        }
        
        for vuln_id in vulnerability_ids:
            vulnerability = Vulnerability.query.get(vuln_id)
            if not vulnerability:
                results["failed"] += 1
                results["details"].append({
                    "vulnerability_id": vuln_id,
                    "status": "failed",
                    "message": "Vulnerability not found"
                })
                continue
            
            success, message, ticket_key = self.create_jira_ticket(vulnerability)
            
            if success:
                results["successful"] += 1
                results["details"].append({
                    "vulnerability_id": vuln_id,
                    "status": "success",
                    "message": message,
                    "ticket_key": ticket_key
                })
            else:
                results["failed"] += 1
                results["details"].append({
                    "vulnerability_id": vuln_id,
                    "status": "failed",
                    "message": message
                })
        
        return results
