"""Pydantic Schemas for Request/Response"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr
from app.models import ScanStatus


# User Schemas
class UserCreate(BaseModel):
    """Schema for creating a user"""
    email: EmailStr
    full_name: str


class UserResponse(BaseModel):
    """Schema for user response"""
    id: int
    email: str
    full_name: str
    is_active: bool
    created_at: datetime


# Scan Schemas
class ScanInitRequest(BaseModel):
    """Request to initialize a scan"""
    user_id: int
    t0_model_id: Optional[int] = None


class ScanInitResponse(BaseModel):
    """Response for scan initialization"""
    scan_id: int
    presigned_upload_url: str
    expires_in: int = 3600  # URL expiration in seconds


class ScanTriggerRequest(BaseModel):
    """Request to trigger scan processing"""
    scan_id: int
    video_url: Optional[str] = None  # If client uploaded elsewhere


class ScanTriggerResponse(BaseModel):
    """Response for scan trigger"""
    scan_id: int
    celery_task_id: str
    status: ScanStatus
    message: str = "Scan processing initiated"


class ScanStatusResponse(BaseModel):
    """Response for scan status check"""
    scan_id: int
    user_id: int
    status: ScanStatus
    result: Optional[dict] = None
    error_message: Optional[str] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    service: str
    timestamp: datetime
