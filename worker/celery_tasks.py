from app.core.celery_app import celery_app
from app.services.email_service import send_email
from app.database.db import SessionLocal
from app.models.models import Task, User, TaskStatus
from datetime import datetime


@celery_app.task
def send_task_notification_email(task_id: int, action: str):
    """Celery task to send an email notification about a task."""
    db = SessionLocal()
    try:
        task = db.query(Task).get(task_id)
        if not task or not task.assigned_user:
            return

        user_email = task.assigned_user.email
        subject = ""
        body = ""

        if action == "assigned":
            subject = f"New Task Assigned: {task.title}"
            body = (
                f"Hi,\n\nYou have been assigned a new task: '{task.title}'.\n"
                f"Project: {task.project.name}\n"
                f"Due Date: {task.due_date or 'Not set'}\n\n"
                "Thanks!"
            )
        elif action == "status_changed":
            subject = f"Task Status Updated: {task.title}"
            body = (
                f"Hi,\n\nThe status of your task '{task.title}' has been updated to '{task.status.value}'.\n\n"
                "Thanks!"
            )

        if subject and body:
            send_email(to_email=user_email, subject=subject, body=body)
    finally:
        db.close()


@celery_app.task
def send_daily_overdue_tasks_summary():
    """Celery Beat task to send a daily summary of overdue tasks to users."""
    db = SessionLocal()
    try:
        users = db.query(User).all()
        today = datetime.utcnow()

        for user in users:
            overdue_tasks = db.query(Task).filter(
                Task.assigned_user_id == user.id,
                Task.due_date < today,
                Task.status != TaskStatus.done
            ).all()

            if overdue_tasks:
                subject = "Daily Summary of Your Overdue Tasks"
                body = "Hi,\n\nHere is a list of your overdue tasks:\n\n"
                for task in overdue_tasks:
                    body += f"- {task.title} (Due: {task.due_date.strftime('%Y-%m-%d')})\n"
                body += "\nPlease review them at your earliest convenience.\n\nThanks!"
                send_email(to_email=user.email, subject=subject, body=body)
    finally:
        db.close()