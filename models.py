from app import db
from datetime import datetime
from sqlalchemy import Text, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship

class JiraConfig(db.Model):
    """Configuration for Jira integration"""
    id = db.Column(Integer, primary_key=True)
    jira_url = db.Column(String(255), nullable=False)
    username = db.Column(String(100), nullable=False)
    api_token = db.Column(String(255), nullable=False)
    project_key = db.Column(String(20), nullable=False)
    issue_type = db.Column(String(50), nullable=False, default="Bug")
    created_at = db.Column(DateTime, default=datetime.utcnow)
    is_active = db.Column(Boolean, default=True)

class AssigneeMapping(db.Model):
    """Mapping of file patterns to assignees"""
    id = db.Column(Integer, primary_key=True)
    file_pattern = db.Column(String(255), nullable=False)  # e.g., "src/auth/*", "*.py"
    assignee_email = db.Column(String(255), nullable=False)
    team_name = db.Column(String(100))
    priority = db.Column(Integer, default=1)  # Higher number = higher priority
    created_at = db.Column(DateTime, default=datetime.utcnow)

class VulnerabilityScan(db.Model):
    """Record of vulnerability scans"""
    id = db.Column(Integer, primary_key=True)
    scan_name = db.Column(String(255), nullable=False)
    scan_type = db.Column(String(50), default='application')  # application, dependencies, infrastructure, containers
    scan_date = db.Column(DateTime, default=datetime.utcnow)
    total_vulnerabilities = db.Column(Integer, default=0)
    tickets_created = db.Column(Integer, default=0)
    status = db.Column(String(50), default="processing")  # processing, completed, failed
    error_message = db.Column(Text)
    
    # Relationship to vulnerabilities
    vulnerabilities = relationship("Vulnerability", back_populates="scan")

class Vulnerability(db.Model):
    """Individual vulnerability record"""
    id = db.Column(Integer, primary_key=True)
    scan_id = db.Column(Integer, ForeignKey('vulnerability_scan.id'), nullable=False)
    file_path = db.Column(String(500), nullable=False)
    line_number = db.Column(Integer, nullable=False)
    severity = db.Column(String(20), nullable=False)  # critical, high, medium, low
    vulnerability_type = db.Column(String(100), nullable=False)
    description = db.Column(Text, nullable=False)
    recommendation = db.Column(Text)
    cve_id = db.Column(String(50))
    cve_details = db.Column(Text)
    impact = db.Column(Text)
    references = db.Column(Text)
    
    # Jira ticket information
    jira_ticket_key = db.Column(String(50))
    jira_ticket_url = db.Column(String(500))
    ticket_status = db.Column(String(50), default="pending")  # pending, created, failed
    assignee_email = db.Column(String(255))
    error_message = db.Column(Text)
    created_at = db.Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    scan = relationship("VulnerabilityScan", back_populates="vulnerabilities")

class JiraTicketLog(db.Model):
    """Log of Jira ticket creation attempts"""
    id = db.Column(Integer, primary_key=True)
    vulnerability_id = db.Column(Integer, ForeignKey('vulnerability.id'), nullable=False)
    attempt_number = db.Column(Integer, default=1)
    status = db.Column(String(50), nullable=False)  # success, failed, retry
    jira_response = db.Column(Text)
    error_message = db.Column(Text)
    created_at = db.Column(DateTime, default=datetime.utcnow)
