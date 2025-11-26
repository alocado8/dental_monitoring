"""Celery Tasks for Video Processing"""
import time
from datetime import datetime
from sqlmodel import Session
from worker.celery_app import celery_app
from app.database import engine
from app.models import ScanTask, ScanStatus


@celery_app.task(bind=True, name="worker.tasks.process_scan")
def process_scan(self, scan_id: int, video_url: str):
    """
    Process uploaded video against baseline T0 model.

    In production, this would:
    1. Download video from S3
    2. Extract frames using OpenCV
    3. Run 3D reconstruction
    4. Compare with T0 baseline using Open3D
    5. Generate hygiene report with metrics

    For now, we mock the processing with a sleep.
    """
    with Session(engine) as session:
        # Fetch scan task
        scan_task = session.get(ScanTask, scan_id)
        if not scan_task:
            raise ValueError(f"ScanTask {scan_id} not found")

        try:
            # Update status to PROCESSING
            scan_task.status = ScanStatus.PROCESSING
            scan_task.started_at = datetime.utcnow()
            scan_task.updated_at = datetime.utcnow()
            session.add(scan_task)
            session.commit()

            print(f"[Task {self.request.id}] Processing scan {scan_id} from {video_url}")

            # Mock heavy processing (5 seconds)
            # In production: OpenCV video processing + Open3D 3D analysis
            time.sleep(5)

            # Generate mock hygiene report
            dummy_report = {
                "scan_id": scan_id,
                "video_url": video_url,
                "analysis_timestamp": datetime.utcnow().isoformat(),
                "metrics": {
                    "plaque_coverage_percentage": 23.5,
                    "gum_health_score": 8.2,
                    "areas_of_concern": [
                        {
                            "tooth_id": "18",
                            "region": "occlusal",
                            "issue": "plaque_buildup",
                            "severity": "moderate",
                        },
                        {
                            "tooth_id": "31",
                            "region": "gingival",
                            "issue": "inflammation",
                            "severity": "mild",
                        },
                    ],
                    "comparison_with_baseline": {
                        "improvement_percentage": 12.3,
                        "deterioration_areas": ["lower_right_quadrant"],
                    },
                },
                "recommendations": [
                    "Focus on lower right quadrant during brushing",
                    "Consider using interdental brushes for tooth 18",
                    "Schedule professional cleaning within 2 weeks",
                ],
                "next_scan_recommended": "2025-12-10",
            }

            # Update scan task with results
            scan_task.status = ScanStatus.COMPLETED
            scan_task.result = dummy_report
            scan_task.completed_at = datetime.utcnow()
            scan_task.updated_at = datetime.utcnow()
            session.add(scan_task)
            session.commit()

            print(f"[Task {self.request.id}] Scan {scan_id} completed successfully")

            return {
                "scan_id": scan_id,
                "status": "completed",
                "message": "Video processed successfully",
            }

        except Exception as e:
            # Handle errors
            print(f"[Task {self.request.id}] Error processing scan {scan_id}: {str(e)}")

            scan_task.status = ScanStatus.FAILED
            scan_task.error_message = str(e)
            scan_task.completed_at = datetime.utcnow()
            scan_task.updated_at = datetime.utcnow()
            session.add(scan_task)
            session.commit()

            raise
