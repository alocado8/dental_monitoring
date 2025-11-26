"""Database Models"""
from datetime import datetime
from enum import Enum
from typing import Optional
from sqlmodel import SQLModel, Field, Column, JSON
from sqlalchemy import Text


class ScanStatus(str, Enum):
    """Status of a scan task"""
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class User(SQLModel, table=True):
    """User model"""
    __tablename__ = "users"

    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True)
    full_name: str
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class T0Model(SQLModel, table=True):
    """Baseline 3D Model (T0) for a user"""
    __tablename__ = "t0_models"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    model_url: str = Field(sa_column=Column(Text))  # S3/Storage URL
    metadata: dict = Field(default={}, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = Field(default=True)  # Only one active baseline per user


class ScanTask(SQLModel, table=True):
    """Scan task tracking table"""
    __tablename__ = "scan_tasks"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    t0_model_id: Optional[int] = Field(default=None, foreign_key="t0_models.id")

    # Video information
    video_url: Optional[str] = Field(default=None, sa_column=Column(Text))
    presigned_upload_url: Optional[str] = Field(default=None, sa_column=Column(Text))

    # Task status
    status: ScanStatus = Field(default=ScanStatus.PENDING, index=True)
    celery_task_id: Optional[str] = Field(default=None, index=True)

    # Results
    result: Optional[dict] = Field(default=None, sa_column=Column(JSON))
    error_message: Optional[str] = Field(default=None, sa_column=Column(Text))

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = Field(default=None)
    completed_at: Optional[datetime] = Field(default=None)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
