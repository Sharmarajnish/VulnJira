# Overview

SecureFlow is a production-ready Flask web application that provides comprehensive vulnerability management with Jira integration. The system supports multiple scan types (application security, dependencies, infrastructure, containers) and automatically creates detailed Jira tickets with CVE information, remediation guidance, and intelligent team assignment.

**Production Features:**
- Multi-scan type support: Application Security, Dependencies, Infrastructure as Code, Container Security  
- Modern glass morphism UI with responsive design and smooth animations
- Advanced vulnerability data with CVE details, business impact, and references
- Enterprise-grade team assignment with pattern-based mapping
- Rich Jira ticket creation with detailed remediation guidance
- Real-time dashboard with security metrics and status tracking
- Support for 20+ security tools (SonarQube, Snyk, Trivy, Checkov, etc.)
- Production-ready error handling and comprehensive logging

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Backend Framework
- **Flask**: Chosen as the web framework for its simplicity and rapid development capabilities
- **SQLAlchemy**: Used as the ORM with SQLite as the default database for easy deployment and development
- **Declarative Base**: Modern SQLAlchemy approach using DeclarativeBase for model definitions

## Database Design
- **SQLite**: Default database for local development with easy migration to PostgreSQL via environment variables
- **Core Models**:
  - `JiraConfig`: Stores Jira connection settings and authentication
  - `AssigneeMapping`: Maps file patterns to team members for automatic ticket assignment
  - `VulnerabilityScan`: Records of uploaded scans with metadata
  - `Vulnerability`: Individual vulnerability entries linked to scans
  - `JiraTicketLog`: Tracks created Jira tickets (referenced but not fully implemented)

## Service Layer Architecture
- **JiraService**: Handles all Jira API interactions including authentication, connection testing, and ticket creation
- **VulnerabilityProcessor**: Processes uploaded scan files and determines assignees based on file pattern matching
- **Pattern Matching**: Uses regex-based file pattern matching to automatically assign vulnerabilities to team members

## Authentication & Security
- **Basic Authentication**: Uses Jira username/API token for external service authentication
- **Session Management**: Flask sessions with configurable secret key
- **Proxy Support**: ProxyFix middleware for deployment behind reverse proxies

## File Processing
- **Multi-format Support**: Handles JSON, CSV, and text-based vulnerability scan reports
- **Async Processing**: Designed for background processing of large scan files
- **File Upload**: Standard HTML form-based file upload with size limitations

## Frontend Architecture
- **Bootstrap**: Dark theme UI framework for responsive design
- **Server-side Rendering**: Traditional Flask template rendering with Jinja2
- **JavaScript Enhancement**: Client-side enhancements for API calls and UI interactions
- **Font Awesome**: Icon library for consistent UI elements

# External Dependencies

## Third-party Services
- **Jira Cloud/Server**: Primary integration for ticket creation and management via REST API v3
- **Jira Authentication**: Uses username/API token authentication model

## Python Libraries
- **Flask**: Web framework and core application server
- **SQLAlchemy**: Database ORM and connection management
- **Requests**: HTTP client for Jira API interactions
- **Werkzeug**: WSGI utilities and middleware support

## Frontend Dependencies
- **Bootstrap**: CSS framework loaded from CDN
- **Font Awesome**: Icon fonts loaded from CDN
- **Custom JavaScript**: API wrapper functions and UI enhancements

## Database Options
- **SQLite**: Default development database
- **PostgreSQL**: Production database option via DATABASE_URL environment variable
- **Connection Pooling**: Configured with pool recycling and health checks

## Configuration Management
- **Environment Variables**: DATABASE_URL, SESSION_SECRET for deployment flexibility
- **Database Migrations**: Automatic table creation on application startup
- **Multi-environment Support**: Development and production configuration separation