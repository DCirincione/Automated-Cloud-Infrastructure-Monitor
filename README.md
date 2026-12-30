# Automated Cloud Infrastructure Monitor

A Python-based cloud infrastructure monitoring service designed to automate database connectivity checks, track response times, maintain historical monitoring records, and deliver mobile notifications when connectivity issues are detected.

The application was developed to monitor Supabase databases supporting multiple real-world web applications, reducing the need for manual connectivity checks.

## Features

- Automated database connectivity checks across multiple Supabase projects.
- Response time measurement in milliseconds.
- Centralized historical monitoring logs stored in PostgreSQL.
- Mobile push notifications for failed database checks through ntfy.
- Exception handling and error logging.
- Environment-based credential management.
- Secure FastAPI endpoint using Bearer token authentication.
- Serverless deployment through Vercel.
- Scheduled execution twice daily through Vercel Cron Jobs.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic and automation |
| FastAPI | REST API endpoint |
| PostgreSQL | Historical monitoring data |
| Supabase | Cloud database infrastructure |
| Requests | HTTP requests and notification delivery |
| ntfy | Mobile push notifications |
| python-dotenv | Environment variable management |
| Vercel | Serverless deployment and scheduled execution |
| Git / GitHub | Version control |

## System Architecture

The monitoring service follows an automated workflow:

1. Vercel triggers the monitoring endpoint according to the configured schedule.
2. FastAPI validates the incoming authorization header.
3. The application retrieves the credentials for each configured database.
4. Database connectivity checks are performed and response times are measured.
5. Monitoring results are stored in a centralized Supabase database.
6. If a connectivity check fails, a mobile push notification is sent.
7. The API returns a message indicating that the monitoring run has finished.

## Database Structure

Monitoring results are stored in a centralized `monitoring_logs` table.

| Column | Data Type | Description |
|---|---|---|
| id | UUID | Unique monitoring record identifier |
| project_name | TEXT | Name of the monitored project |
| status | TEXT | Result of the connectivity check |
| response_time_ms | DOUBLE PRECISION | Measured response time in milliseconds |
| checked_at | TIMESTAMPTZ | Timestamp of the monitoring check |
| error_message | TEXT | Error information, if applicable |

Each monitored database contains a dedicated `health_check` table, allowing the application to verify database connectivity without accessing application-specific records.

## Security

The application implements several security measures:

- Database credentials and authorization tokens are stored in environment variables.
- Sensitive environment files are excluded from version control.
- The monitoring endpoint requires Bearer token authentication.
- Unauthorized requests are rejected before database operations are performed.
- Row Level Security is enabled on monitoring tables.
- Monitored databases expose a dedicated, read-only health check table rather than application-specific data.

## Installation and Local Development

Clone the repository and navigate to the project directory.

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file containing the required environment variables:

```env
SUPABASE_URL=
SUPABASE_SECRET=
CRON_SECRET=
NTFY_URL=

SUPABASE_URL_PROJECT_NAME=
SUPABASE_KEY_PROJECT_NAME=
```

Configure the monitored project names and their corresponding environment variables in the application.

Start the local development server:

```bash
uvicorn main:app --reload
```

## API Endpoint

### GET /api/monitor

Executes the database monitoring workflow.

**Required header:**

```text
Authorization: Bearer YOUR_CRON_SECRET
```

**Successful execution response:**

```json
{
    "message": "Monitoring run finished"
}
```

**Unauthorized response — HTTP 401:**

```json
{
    "detail": "Unauthorized"
}
```

A successful HTTP response indicates that the monitoring workflow has finished, not necessarily that every monitored database is healthy.

## Automated Scheduling

The application is deployed through Vercel and configured to execute twice daily using the following cron schedule:

```text
0 2,14 * * *
```

The monitoring workflow is scheduled for 02:00 and 14:00 UTC without requiring a continuously running local computer.

## Testing

The application has been tested locally and in production, including:

- Successful database connectivity checks.
- Failed database connectivity checks.
- Historical monitoring record insertion.
- Mobile notification delivery.
- Missing authorization rejection.
- Invalid authorization rejection.
- Authorized endpoint execution.
- Production deployment and endpoint authentication.

## Future Improvements

- Web-based infrastructure monitoring dashboard.
- Historical response time visualization.
- Database check success rate analytics.
- Configurable performance thresholds.
- Website and API endpoint monitoring.
- Automated retry mechanisms.
- Concurrent database connectivity checks.
- Expanded logging and automated testing.

## Project Purpose

This project was developed to strengthen practical experience in Python automation, backend development, database management, API integration, cloud infrastructure, and application security while solving a real operational need across multiple cloud-hosted applications.

## Author

Daniel Cirincione

Portfolio: https://danielcirincione.com
