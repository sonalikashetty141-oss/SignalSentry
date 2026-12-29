import time

from app.database import SessionLocal
from app.models import MonitoredAPI
from app.services.api_monitor import check_api

def get_all_apis():

    db = SessionLocal()

    try:
        apis = db.query(MonitoredAPI).all()

        return apis

    finally:
        db.close()

def run_monitoring():

    apis = get_all_apis()

    for api in apis:

        result = check_api(api.url, api_id=api.id)

        print("API Name:", api.name)
        print("Monitoring Result:", result)
        print("--------------------------")

if __name__ == "__main__":

    print("SignalSentry Automatic Monitoring Started!")

    while True:

        run_monitoring()

        print("Next check in 60 seconds...")

        time.sleep(60)