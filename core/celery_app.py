from celery import Celery
from celery.schedules import crontab
from app.core.config import settings

# Initialize the Celery application
celery_app = Celery(
    "tasks",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.worker.celery_tasks"]
)

celery_app.conf.update(
    task_track_started=True,
)

# Setup periodic tasks (Celery Beat)
celery_app.conf.beat_schedule = {
    'send-daily-overdue-summary': {
        'task': 'app.worker.celery_tasks.send_daily_overdue_tasks_summary',
        # Runs every day at 8:00 AM UTC
        'schedule': crontab(hour=8, minute=0),
    },
}