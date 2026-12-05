import time

import schedule

from scraper import job

schedule.every(1).hours.do(job)

print("Scheduler started, waiting...")
job()  # run once immediately at startup

while True:
    schedule.run_pending()
    time.sleep(30)
