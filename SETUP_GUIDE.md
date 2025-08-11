# SecureFlow Setup Guide

## Quick Fix for Jira Connection Issue

If you see "Connection Failed! Authentication failed: 401", this means the Jira configuration was lost when the database was recreated. Here's how to fix it:

### 1. Navigate to Configuration
Go to the **Configuration** page in the application (gear icon in the navigation)

### 2. Re-enter Jira Details
Fill in your Jira configuration:
- **Jira URL**: `https://precogs-team.atlassian.net` (or your Jira URL)
- **Username**: Your email address
- **API Token**: Generate a new one from [Jira Account Settings](https://id.atlassian.com/manage-profile/security/api-tokens)
- **Project Key**: Your project key (e.g., `ACJ`)
- **Issue Type**: `Bug` or your preferred type

### 3. Test Connection
Click "Test Connection" to verify the setup works correctly.

### 4. Add Team Assignments (Optional)
Set up automatic assignee mapping:
- Pattern: `src/auth/*` → Assignee: `security-team@company.com`
- Pattern: `*.py` → Assignee: `backend-team@company.com`

## Production Deployment

### Environment Variables
Create a `.env` file based on `.env.example`:
```bash
cp .env.example .env
# Edit .env with your actual values
```

### Docker Deployment
```bash
# Build and run with Docker Compose
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f web
```

### Manual Deployment
```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export SESSION_SECRET="your-secret-key"
export DATABASE_URL="postgresql://user:pass@host:5432/db"

# Run with Gunicorn
gunicorn --bind 0.0.0.0:5000 --workers 4 main:app
```

## Security Considerations

1. **Change Default Secrets**: Always use strong, unique SESSION_SECRET
2. **Database Security**: Use PostgreSQL with encrypted connections in production
3. **HTTPS**: Configure SSL/TLS certificates for web traffic
4. **API Tokens**: Rotate Jira API tokens regularly
5. **Access Control**: Implement proper authentication and authorization

## Troubleshooting

### Common Issues
- **Database Errors**: Ensure DATABASE_URL is correct and database is accessible
- **Jira 401 Errors**: Re-configure Jira settings as described above  
- **File Upload Issues**: Check MAX_CONTENT_LENGTH setting
- **Performance**: Increase Gunicorn workers for high load

### Support
- Check application logs for detailed error messages
- Verify environment variables are properly set
- Test Jira connectivity outside the application if needed