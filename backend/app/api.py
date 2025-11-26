"""FastAPI Routes and Endpoints"""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from app.database import get_session
from app.models import ScanTask, ScanStatus, User
from app.schemas import (
    ScanInitRequest,
    ScanInitResponse,
    ScanTriggerRequest,
    ScanTriggerResponse,
    ScanStatusResponse,
    HealthResponse,
)
from worker.celery_app import celery_app
from worker.tasks import process_scan

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        service="AI Oral Twin API",
        timestamp=datetime.utcnow(),
    )


@router.post("/scan/init", response_model=ScanInitResponse, status_code=status.HTTP_201_CREATED)
async def initialize_scan(
    request: ScanInitRequest,
    session: Session = Depends(get_session),
):
    """
    Initialize a new scan and return a presigned upload URL.
    In production, this would generate a real S3 presigned URL.
    """
    # Verify user exists
    user = session.get(User, request.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {request.user_id} not found",
        )

    # Create scan task record
    scan_task = ScanTask(
        user_id=request.user_id,
        t0_model_id=request.t0_model_id,
        status=ScanStatus.PENDING,
    )
    session.add(scan_task)
    session.commit()
    session.refresh(scan_task)

    # Mock presigned URL (in production, generate real S3 presigned URL)
    presigned_url = f"https://mock-s3-bucket.s3.amazonaws.com/uploads/{scan_task.id}/video.mp4?signature=mock"

    # Update scan task with presigned URL
    scan_task.presigned_upload_url = presigned_url
    session.add(scan_task)
    session.commit()

    return ScanInitResponse(
        scan_id=scan_task.id,
        presigned_upload_url=presigned_url,
        expires_in=3600,
    )


@router.post("/scan/trigger", response_model=ScanTriggerResponse, status_code=status.HTTP_202_ACCEPTED)
async def trigger_scan_processing(
    request: ScanTriggerRequest,
    session: Session = Depends(get_session),
):
    """
    Trigger background processing for an uploaded scan.
    Returns 202 Accepted with task ID.
    """
    # Fetch scan task
    scan_task = session.get(ScanTask, request.scan_id)
    if not scan_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scan with id {request.scan_id} not found",
        )

    # Check if already processing or completed
    if scan_task.status in [ScanStatus.PROCESSING, ScanStatus.COMPLETED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Scan is already {scan_task.status.value}",
        )

    # Use provided video URL or the presigned URL
    video_url = request.video_url or scan_task.presigned_upload_url
    if not video_url:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No video URL available for processing",
        )

    # Update video URL if provided
    if request.video_url:
        scan_task.video_url = request.video_url
        session.add(scan_task)
        session.commit()

    # Trigger Celery task
    task = process_scan.delay(scan_id=request.scan_id, video_url=video_url)

    # Update scan task with Celery task ID
    scan_task.celery_task_id = task.id
    scan_task.status = ScanStatus.PENDING
    session.add(scan_task)
    session.commit()

    return ScanTriggerResponse(
        scan_id=scan_task.id,
        celery_task_id=task.id,
        status=scan_task.status,
    )


@router.get("/scan/{scan_id}", response_model=ScanStatusResponse)
async def get_scan_status(
    scan_id: int,
    session: Session = Depends(get_session),
):
    """
    Get the current status and result of a scan.
    """
    scan_task = session.get(ScanTask, scan_id)
    if not scan_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scan with id {scan_id} not found",
        )

    return ScanStatusResponse(
        scan_id=scan_task.id,
        user_id=scan_task.user_id,
        status=scan_task.status,
        result=scan_task.result,
        error_message=scan_task.error_message,
        created_at=scan_task.created_at,
        started_at=scan_task.started_at,
        completed_at=scan_task.completed_at,
    )
