from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.database.db import get_db
from app.deps import get_current_user
from app.models import models
from app.schemas import schemas
from app.worker.celery_tasks import send_task_notification_email

router = APIRouter()


@router.post("/", response_model=schemas.Task, status_code=201)
def create_task(task: schemas.TaskCreate, db: Session = Depends(get_db),
                current_user: models.User = Depends(get_current_user)):
    """Create a new task."""
    # Verify the project exists and belongs to the current user
    project = db.query(models.Project).filter(models.Project.id == task.project_id,
                                              models.Project.owner_id == current_user.id).first()
    if not project:
        raise HTTPException(status_code=404,
                            detail="Project not found or you do not have permission to add tasks to it.")

    # Verify assigned user exists (if provided)
    if task.assigned_user_id:
        assigned_user = db.query(models.User).filter(models.User.id == task.assigned_user_id).first()
        if not assigned_user:
            raise HTTPException(status_code=404, detail=f"User with id {task.assigned_user_id} not found.")

    db_task = models.Task(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)

    # Send an email notification if the task is assigned to someone
    if db_task.assigned_user_id:
        send_task_notification_email.delay(db_task.id, "assigned")

    return db_task


@router.get("/", response_model=List[schemas.Task])
def list_tasks(
        status: Optional[schemas.TaskStatus] = Query(None, description="Filter by task status"),
        priority: Optional[schemas.PriorityLevel] = Query(None, description="Filter by priority level"),
        due_date: Optional[datetime] = Query(None, description="Filter by due date (tasks due on or before this date)"),
        project_id: Optional[int] = Query(None, description="Filter by project ID"),
        sort_by: Optional[str] = Query(None, description="Sort by 'priority' or 'due_date'"),
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    """List tasks with filtering, sorting, and pagination."""
    # Base query for tasks in projects owned by the current user
    query = db.query(models.Task).join(models.Project).filter(models.Project.owner_id == current_user.id)

    # Apply filters
    if status:
        query = query.filter(models.Task.status == status)
    if priority:
        query = query.filter(models.Task.priority == priority)
    if due_date:
        query = query.filter(models.Task.due_date <= due_date)
    if project_id:
        query = query.filter(models.Task.project_id == project_id)

    # Apply sorting
    if sort_by:
        if sort_by.lower() == "priority":
            query = query.order_by(models.Task.priority)
        elif sort_by.lower() == "due_date":
            query = query.order_by(models.Task.due_date)

    tasks = query.offset(skip).limit(limit).all()
    return tasks


@router.get("/{task_id}", response_model=schemas.Task)
def get_task(task_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """Get a specific task by ID."""
    task = db.query(models.Task).join(models.Project).filter(
        models.Task.id == task_id, models.Project.owner_id == current_user.id
    ).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}", response_model=schemas.Task)
def update_task(task_id: int, task_in: schemas.TaskUpdate, db: Session = Depends(get_db),
                current_user: models.User = Depends(get_current_user)):
    """Update a task's details."""
    task = db.query(models.Task).join(models.Project).filter(
        models.Task.id == task_id, models.Project.owner_id == current_user.id
    ).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    original_status = task.status
    update_data = task_in.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(task, key, value)

    db.add(task)
    db.commit()
    db.refresh(task)

    # Send notification if status changed or task was assigned to a user
    if task.assigned_user_id:
        if "status" in update_data and update_data["status"] != original_status:
            send_task_notification_email.delay(task.id, "status_changed")
        elif "assigned_user_id" in update_data:
            send_task_notification_email.delay(task.id, "assigned")

    return task


@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """Delete a task."""
    task = db.query(models.Task).join(models.Project).filter(
        models.Task.id == task_id, models.Project.owner_id == current_user.id
    ).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()
    return