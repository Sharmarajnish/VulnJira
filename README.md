# SecureFlow - Enterprise Vulnerability Management Platform

<div align="center">

![SecureFlow Logo](https://img.shields.io/badge/SecureFlow-Enterprise%20Security-blue?style=for-the-badge&logo=shield-alt)

**Production-ready vulnerability management with intelligent Jira integration**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/Flask-2.0+-green.svg)](https://flask.palletsprojects.com/)

</div>

## 🚀 Features

### Multi-Scan Type Support
- **Application Security**: SAST, DAST, code vulnerabilities
- **Dependencies**: npm, pip, maven, gradle vulnerabilities  
- **Infrastructure as Code**: Terraform, CloudFormation, Kubernetes
- **Container Security**: Docker, container image vulnerabilities

### Enterprise Integration
- **Jira Integration**: Automatic ticket creation with rich metadata
- **Team Assignment**: Pattern-based assignee mapping
- **CVE Integration**: Detailed vulnerability information with remediation
- **Bulk Operations**: Process hundreds of vulnerabilities efficiently

### Production-Ready UI
- Modern glass morphism design with smooth animations
- Responsive mobile-first interface
- Real-time dashboard with security metrics
- Interactive scan type selection with dynamic examples

### Supported Security Tools
- **Application**: SonarQube, Checkmarx, Veracode, Bandit, ESLint Security
- **Dependencies**: npm audit, pip-audit, OWASP Dependency Check, Snyk, WhiteSource
- **Infrastructure**: Checkov, TFSec, Terrascan, Kube-score, AWS Config
- **Container**: Trivy, Clair, Twistlock, Aqua Security, Docker Scout

## 🛠️ Quick Start

### Prerequisites
- Python 3.8+
- Flask 2.0+
- PostgreSQL (optional, SQLite by default)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/secureflow.git
cd secureflow
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set environment variables**
```bash
export SESSION_SECRET="your-secret-key-here"
export DATABASE_URL="sqlite:///instance/secureflow.db"  # or PostgreSQL URL
```

4. **Run the application**
```bash
python main.py
```

5. **Access the application**
Open http://localhost:5000 in your browser

## 📋 Configuration

### Jira Setup
1. Navigate to **Configuration** in the application
2. Enter your Jira details:
   - **Jira URL**: https://your-domain.atlassian.net
   - **Username**: your-email@company.com
   - **API Token**: [Generate from Jira Account Settings](https://id.atlassian.com/manage-profile/security/api-tokens)
   - **Project Key**: Your Jira project key (e.g., SEC, BUG)
   - **Issue Type**: Bug (or custom type)

3. Click **Test Connection** to verify setup

### Team Assignment
Add file pattern mappings to automatically assign vulnerabilities:
- **Pattern**: `src/auth/*` → **Assignee**: security-team@company.com
- **Pattern**: `*.py` → **Assignee**: backend-team@company.com
- **Pattern**: `frontend/*` → **Assignee**: frontend-team@company.com

## 📊 Usage Examples

### Application Security Scan
```json
[
  {
    "file": "src/auth/login.py",
    "line": 42,
    "severity": "critical",
    "type": "SQL Injection",
    "description": "User input directly concatenated into SQL query",
    "recommendation": "Use parameterized queries: cursor.execute('SELECT * FROM users WHERE id = ?', [user_id])",
    "cve": "CVE-2021-44228",
    "cve_details": "Remote code execution vulnerability",
    "impact": "Could lead to complete database compromise"
  }
]
```

### Dependency Scan
```json
[
  {
    "file": "package.json",
    "line": 15,
    "severity": "high",
    "type": "Vulnerable Dependency",
    "description": "Using outdated version of express with security vulnerabilities",
    "recommendation": "Update to express@4.18.2 or later: npm install express@latest",
    "cve": "CVE-2022-24999",
    "package_name": "express",
    "current_version": "4.16.0",
    "fixed_version": "4.18.2"
  }
]
```

### Infrastructure Scan
```json
[
  {
    "file": "terraform/main.tf",
    "line": 25,
    "severity": "medium",
    "type": "Insecure Configuration",
    "description": "S3 bucket allows public read access",
    "recommendation": "Set bucket ACL to private and use bucket policies",
    "resource": "aws_s3_bucket.example",
    "rule_id": "CKV_AWS_20"
  }
]
```

## 🏗️ Architecture

### Core Components
- **Flask Application**: Web framework with SQLAlchemy ORM
- **Jira Service**: RESTful API integration with authentication
- **Vulnerability Processor**: Multi-format scan parsing and validation
- **Team Assignment**: Pattern-based automatic assignee mapping

### Database Schema
- **VulnerabilityScan**: Scan metadata and statistics
- **Vulnerability**: Individual findings with CVE and remediation data
- **JiraConfig**: Integration settings and credentials
- **AssigneeMapping**: Team assignment patterns

### Security Features
- Secure session management with configurable secrets
- Input validation and sanitization
- SQL injection protection with parameterized queries
- Comprehensive error handling and logging

## 🚀 Deployment

### Docker Deployment
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "main:app"]
```

### Environment Variables
```bash
SESSION_SECRET=your-secret-key-here
DATABASE_URL=postgresql://user:password@host:port/database
JIRA_URL=https://your-domain.atlassian.net
```

### Production Checklist
- [ ] Set strong SESSION_SECRET
- [ ] Use PostgreSQL for production database
- [ ] Configure reverse proxy (nginx/Apache)
- [ ] Enable SSL/TLS certificates
- [ ] Set up log aggregation
- [ ] Configure monitoring and alerts

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Documentation**: Check the [wiki](https://github.com/yourusername/secureflow/wiki) for detailed guides
- **Issues**: Report bugs or request features via [GitHub Issues](https://github.com/yourusername/secureflow/issues)
- **Security**: Report security issues privately to security@yourcompany.com

## 🙏 Acknowledgments

- Built with Flask and modern web technologies
- Inspired by enterprise security workflows
- Community contributions and feedback

---

<div align="center">
Made with ❤️ for the security community
</div>