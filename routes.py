import json
import logging
from flask import render_template, request, redirect, url_for, flash, jsonify
from app import app, db
from models import JiraConfig, AssigneeMapping, VulnerabilityScan, Vulnerability, JiraTicketLog
from jira_service import JiraService
from vulnerability_processor import VulnerabilityProcessor

logger = logging.getLogger(__name__)

@app.route('/')
def index():
    """Dashboard showing recent scans and statistics"""
    try:
        # Get recent scans
        recent_scans = VulnerabilityScan.query.order_by(
            VulnerabilityScan.scan_date.desc()
        ).limit(10).all()
        
        # Get overall statistics
        total_scans = VulnerabilityScan.query.count()
        total_vulnerabilities = Vulnerability.query.count()
        tickets_created = Vulnerability.query.filter_by(ticket_status='created').count()
        
        # Get Jira configuration status
        jira_config = JiraConfig.query.filter_by(is_active=True).first()
        jira_configured = jira_config is not None
        
        return render_template('index.html',
                             recent_scans=recent_scans,
                             total_scans=total_scans,
                             total_vulnerabilities=total_vulnerabilities,
                             tickets_created=tickets_created,
                             jira_configured=jira_configured)
    except Exception as e:
        logger.error(f"Error loading dashboard: {str(e)}")
        flash(f"Error loading dashboard: {str(e)}", "error")
        return render_template('index.html', 
                             recent_scans=[], 
                             total_scans=0, 
                             total_vulnerabilities=0, 
                             tickets_created=0,
                             jira_configured=False)

@app.route('/config', methods=['GET', 'POST'])
def config():
    """Jira configuration and assignee mapping"""
    if request.method == 'POST':
        try:
            action = request.form.get('action')
            
            if action == 'save_jira':
                # Deactivate existing configurations
                JiraConfig.query.update({'is_active': False})
                
                # Create new configuration
                config = JiraConfig(
                    jira_url=request.form['jira_url'].rstrip('/'),
                    username=request.form['username'],
                    api_token=request.form['api_token'],
                    project_key=request.form['project_key'],
                    issue_type=request.form['issue_type'],
                    is_active=True
                )
                db.session.add(config)
                db.session.commit()
                
                # Test the connection
                jira_service = JiraService()
                success, message = jira_service.test_connection()
                
                if success:
                    flash(f"Jira configuration saved and tested successfully: {message}", "success")
                else:
                    flash(f"Jira configuration saved but connection test failed: {message}", "warning")
            
            elif action == 'add_mapping':
                mapping = AssigneeMapping(
                    file_pattern=request.form['file_pattern'],
                    assignee_email=request.form['assignee_email'],
                    team_name=request.form.get('team_name', ''),
                    priority=int(request.form.get('priority', 1))
                )
                db.session.add(mapping)
                db.session.commit()
                flash("Assignee mapping added successfully", "success")
            
            elif action == 'delete_mapping':
                mapping_id = request.form.get('mapping_id')
                mapping = AssigneeMapping.query.get(mapping_id)
                if mapping:
                    db.session.delete(mapping)
                    db.session.commit()
                    flash("Assignee mapping deleted successfully", "success")
                else:
                    flash("Mapping not found", "error")
            
            return redirect(url_for('config'))
            
        except Exception as e:
            logger.error(f"Error saving configuration: {str(e)}")
            flash(f"Error saving configuration: {str(e)}", "error")
    
    # GET request - load current configuration
    try:
        jira_config = JiraConfig.query.filter_by(is_active=True).first()
        assignee_mappings = AssigneeMapping.query.order_by(
            AssigneeMapping.priority.desc(),
            AssigneeMapping.file_pattern
        ).all()
        
        return render_template('config.html', 
                             jira_config=jira_config,
                             assignee_mappings=assignee_mappings)
    except Exception as e:
        logger.error(f"Error loading configuration: {str(e)}")
        flash(f"Error loading configuration: {str(e)}", "error")
        return render_template('config.html', 
                             jira_config=None,
                             assignee_mappings=[])

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    """Upload and process vulnerability scan files"""
    if request.method == 'POST':
        try:
            if 'scan_file' not in request.files:
                flash("No file selected", "error")
                return redirect(url_for('upload'))
            
            file = request.files['scan_file']
            if file.filename == '':
                flash("No file selected", "error")
                return redirect(url_for('upload'))
            
            scan_name = request.form.get('scan_name') or file.filename
            scan_type = request.form.get('scan_type', 'application')
            file_format = request.form.get('file_format', 'json')
            auto_create_tickets = request.form.get('auto_create_tickets') == 'on'
            
            # Read file content
            file_content = file.read().decode('utf-8')
            
            # Process the scan
            processor = VulnerabilityProcessor()
            scan = processor.process_scan_file(file_content, scan_name, file_format, scan_type)
            
            flash(f"Scan processed successfully: {scan.total_vulnerabilities} vulnerabilities found", "success")
            
            # Auto-create tickets if requested
            if auto_create_tickets and scan.total_vulnerabilities > 0:
                vulnerability_ids = [v.id for v in scan.vulnerabilities]
                jira_service = JiraService()
                results = jira_service.batch_create_tickets(vulnerability_ids)
                
                scan.tickets_created = results['successful']
                db.session.commit()
                
                flash(f"Ticket creation completed: {results['successful']} successful, {results['failed']} failed", "info")
            
            return redirect(url_for('scan_details', scan_id=scan.id))
            
        except Exception as e:
            logger.error(f"Error processing scan file: {str(e)}")
            flash(f"Error processing scan file: {str(e)}", "error")
    
    return render_template('upload.html')

@app.route('/scans/<int:scan_id>')
def scan_details(scan_id):
    """Show details of a specific scan"""
    try:
        scan = VulnerabilityScan.query.get_or_404(scan_id)
        vulnerabilities = Vulnerability.query.filter_by(scan_id=scan_id).all()
        
        # Get statistics
        processor = VulnerabilityProcessor()
        stats = processor.get_scan_statistics(scan_id)
        
        return render_template('tickets.html',
                             scan=scan,
                             vulnerabilities=vulnerabilities,
                             stats=stats,
                             scans=[],
                             severities=[],
                             statuses=[],
                             assignees=[],
                             current_filters={})
    except Exception as e:
        logger.error(f"Error loading scan details: {str(e)}")
        flash(f"Error loading scan details: {str(e)}", "error")
        return redirect(url_for('index'))

@app.route('/tickets')
def tickets():
    """Show all tickets and vulnerability management"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = 50
        
        # Get filter parameters
        scan_id = request.args.get('scan_id', type=int)
        severity = request.args.get('severity')
        status = request.args.get('status')
        assignee = request.args.get('assignee')
        
        # Build query
        query = Vulnerability.query
        
        if scan_id:
            query = query.filter_by(scan_id=scan_id)
        if severity:
            query = query.filter_by(severity=severity)
        if status:
            query = query.filter_by(ticket_status=status)
        if assignee:
            if assignee == 'unassigned':
                query = query.filter(Vulnerability.assignee_email.is_(None))
            else:
                query = query.filter_by(assignee_email=assignee)
        
        vulnerabilities = query.order_by(
            Vulnerability.created_at.desc()
        ).paginate(page=page, per_page=per_page, error_out=False)
        
        # Get filter options
        scans = VulnerabilityScan.query.order_by(VulnerabilityScan.scan_date.desc()).all()
        severities = db.session.query(Vulnerability.severity).distinct().all()
        statuses = db.session.query(Vulnerability.ticket_status).distinct().all()
        assignees = db.session.query(Vulnerability.assignee_email).distinct().all()
        
        return render_template('tickets.html',
                             vulnerabilities=vulnerabilities,
                             scans=scans,
                             severities=[s[0] for s in severities],
                             statuses=[s[0] for s in statuses],
                             assignees=[a[0] for a in assignees if a[0]],
                             current_filters={
                                 'scan_id': scan_id,
                                 'severity': severity,
                                 'status': status,
                                 'assignee': assignee
                             })
    except Exception as e:
        logger.error(f"Error loading tickets: {str(e)}")
        flash(f"Error loading tickets: {str(e)}", "error")
        return render_template('tickets.html', 
                             vulnerabilities=None,
                             scans=[],
                             severities=[],
                             statuses=[],
                             assignees=[],
                             current_filters={})

@app.route('/api/create_tickets', methods=['POST'])
def api_create_tickets():
    """API endpoint to create Jira tickets for selected vulnerabilities"""
    try:
        data = request.get_json()
        vulnerability_ids = data.get('vulnerability_ids', [])
        
        if not vulnerability_ids:
            return jsonify({'error': 'No vulnerability IDs provided'}), 400
        
        jira_service = JiraService()
        results = jira_service.batch_create_tickets(vulnerability_ids)
        
        return jsonify(results)
        
    except Exception as e:
        logger.error(f"Error creating tickets via API: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/test_jira', methods=['POST'])
def api_test_jira():
    """API endpoint to test Jira connection"""
    try:
        jira_service = JiraService()
        success, message = jira_service.test_connection()
        
        return jsonify({
            'success': success,
            'message': message
        })
        
    except Exception as e:
        logger.error(f"Error testing Jira connection: {str(e)}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/api/scan_stats/<int:scan_id>')
def api_scan_stats(scan_id):
    """API endpoint to get scan statistics"""
    try:
        processor = VulnerabilityProcessor()
        stats = processor.get_scan_statistics(scan_id)
        
        if not stats:
            return jsonify({'error': 'Scan not found'}), 404
        
        return jsonify(stats)
        
    except Exception as e:
        logger.error(f"Error getting scan stats: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.errorhandler(404)
def page_not_found(e):
    return render_template('base.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('base.html'), 500
