from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.db import get_db
from app.deps import get_current_user
from app.models import models
from app.schemas import schemas

router = APIRouter()


@router.post("/", response_model=schemas.Project, status_code=201)
def create_project(project: schemas.ProjectCreate, db: Session = Depends(get_db),
                   current_user: models.User = Depends(get_current_user)):
    """Create a new project for the current user."""
    db_proj = models.Project(**project.model_dump(), owner_id=current_user.id)
    db.add(db_proj)
    db.commit()
    db.refresh(db_proj)
    return db_proj


@router.get("/", response_model=List[schemas.Project])
def list_projects(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """List all projects owned by the current user."""
    return db.query(models.Project).filter(models.Project.owner_id == current_user.id).all()


@router.get("/{project_id}", response_model=schemas.ProjectDetails)
def get_project(project_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """Get a specific project by ID, including its tasks."""
    proj = db.query(models.Project).filter(models.Project.id == project_id,
                                           models.Project.owner_id == current_user.id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    return proj


@router.patch("/{project_id}", response_model=schemas.Project)
def update_project(project_id: int, project_in: schemas.ProjectUpdate, db: Session = Depends(get_db),
                   current_user: models.User = Depends(get_current_user)):
    """Update a project's details."""
    proj = db.query(models.Project).filter(models.Project.id == project_id,
                                           models.Project.owner_id == current_user.id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")

    update_data = project_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(proj, key, value)

    db.add(proj)
    db.commit()
    db.refresh(proj)
    return proj


@router.delete("/{project_id}", status_code=204)
def delete_project(project_id: int, db: Session = Depends(get_db),
                   current_user: models.User = Depends(get_current_user)):
    """Delete a project and all its associated tasks."""
    proj = db.query(models.Project).filter(models.Project.id == project_id,
                                           models.Project.owner_id == current_user.id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    db.delete(proj)
    db.commit()
    return