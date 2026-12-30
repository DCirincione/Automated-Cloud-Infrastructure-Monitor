import os 
import time
from datetime import datetime, timezone

import requests
from dotenv import load_dotenv
from supabase import create_client, Client

from fastapi import FastAPI, Header, HTTPException

app=FastAPI()

load_dotenv()
projects = [
    "CAPSTONE",
    "NOFOMARKETING",
    "PPF",
    "HAMPTONS",
    "RIVERHEAD_BEV"
]

#health check section
def check_database(project, url, key):
        start_time = time.perf_counter()
        try:
            supabase: Client = create_client(url, key)
            #fetch status from table
            response = supabase.table("health_check").select("status").execute()
            end_time = time.perf_counter()
            total_time = (end_time - start_time) * 1000 #find response time and convert to millisecond
            if not response.data:
                 return "unhealthy", total_time, "No health check data found"
            else:
                return response.data[0]["status"], total_time, None #return status as string and response time
        except Exception as e:
            end_time = time.perf_counter()
            total_time = (end_time - start_time) * 1000 #find response time and convert to millisecond
            print(f"{project} encountered an error: {e}")
            return f"unhealthy", total_time, str(e)

#monitoring results
def log_results(project, url, secret, status, response_time, error_message=None):
    try:
        supabase: Client = create_client(url, secret)
        response = (
            supabase.table("monitoring_logs")
            .insert({"project_name": project, 
                    "status": status, 
                    "response_time_ms": round(response_time, 2),
                    "error_message": error_message
                    })
            .execute()
        )
        return True
    except Exception as e:
        print((f"{project} logging failed"))
        return False


def send_notification(project, response_time, error_message):
    try:
        ntfy_url = os.getenv("NTFY_URL")
        response = requests.post(
            ntfy_url,
            data = f"Database: {project}\n Response_time: {response_time:.2f}ms\n Error: {error_message}",
            headers = {
                "Title": "Database Monitoring System",
                "Priority": "default"
            },
            timeout=10
        )
        response.raise_for_status()
        return True
    except Exception as e:
        print(f"{project} notification failed")
        return False


#main loop
@app.get("/api/monitor")
def run_monitor(authorization: str | None = Header(default=None)):
    cron_secret = os.getenv("CRON_SECRET")
    expected_authorization = f"Bearer {cron_secret}"
    if not cron_secret or authorization != expected_authorization:
        raise HTTPException(status_code=401, detail="Unauthorized")

    portfolio_url = os.getenv(f"SUPABASE_URL")
    secret = os.getenv(f"SUPABASE_SECRET")
    for project in projects:
        url = os.getenv(f"SUPABASE_URL_{project}")
        key = os.getenv(f"SUPABASE_KEY_{project}")
        if not url or not key or not secret or not portfolio_url:
            print(f"Missing credentials. {project} skipped")
        else:
            status, response_time, error_message = check_database(project, url, key)
            log_results(project, portfolio_url, secret, status, response_time, error_message)
            if status == "unhealthy":
                send_notification(project, response_time, error_message)

    return {"message": "Monitoring run finished"}

