"""Background task scheduler for periodic tasks"""

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

scheduler = AsyncIOScheduler()

def start_scheduler():
    """Start the background task scheduler"""
    if not scheduler.running:
        scheduler.start()

def stop_scheduler():
    """Stop the background task scheduler"""
    if scheduler.running:
        scheduler.shutdown()
