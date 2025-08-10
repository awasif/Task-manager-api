from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from app.models.models import TaskStatus, PriorityLevel

# --- Token Schemas ---
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    id: Optional[int] = None

# --- User Schemas ---
class UserBase(BaseModel):
    email: EmailStr

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    class Config:
        from_attributes = True

# --- Task Schemas ---
class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.todo
    priority: PriorityLevel = PriorityLevel.medium
    due_date: Optional[datetime] = None

class TaskCreate(TaskBase):
    project_id: int
    assigned_user_id: Optional[int] = None

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[PriorityLevel] = None
    due_date: Optional[datetime] = None
    assigned_user_id: Optional[int] = None

# --- Project Schemas ---
class ProjectBase(BaseModel):
    name: str
    description: Optional[str] = None

class ProjectCreate(ProjectBase):
    pass

class ProjectUpdate(ProjectBase):
    name: Optional[str] = None
    description: Optional[str] = None

# --- Schemas with Relationships for Responses ---
class Task(TaskBase):
    id: int
    project_id: int
    assigned_user_id: Optional[int] = None
    created_at: datetime
    class Config:
        from_attributes = True

class Project(ProjectBase):
    id: int
    owner_id: int
    class Config:
        from_attributes = True

class ProjectDetails(Project):
    tasks: List[Task] = []