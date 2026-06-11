"""
FDE Copilot Enterprise: Async Pipeline Execution
Handles background execution of the 9-agent pipeline with real-time progress tracking
"""

import threading
import time
from datetime import datetime
from typing import Dict, Any, Callable, Optional
import sys

from database_enterprise import SessionLocal, AsyncJob, Project, ProjectStatus, JobStatus
from agents import AgentOrchestrator


def execute_pipeline_async(
    project_id: str,
    transcript: str,
    job_id: str,
    progress_callback: Optional[Callable[[Dict[str, Any]], None]] = None
) -> None:
    """
    Execute the 9-agent pipeline asynchronously in background.
    Updates job progress as each agent completes.

    Args:
        project_id: Project ID to execute
        transcript: Raw transcript for analysis
        job_id: AsyncJob ID for progress tracking
        progress_callback: Optional callback for progress updates
    """
    db = SessionLocal()

    try:
        print(f"\n{'='*80}")
        print(f"[ASYNC] Starting pipeline execution for project: {project_id}")
        print(f"[ASYNC] Job ID: {job_id}")
        print(f"{'='*80}\n")
        sys.stdout.flush()

        # Update job status to processing
        job = db.query(AsyncJob).filter(AsyncJob.id == job_id).first()
        if job:
            job.status = JobStatus.PROCESSING.value
            job.started_at = datetime.utcnow()
            db.commit()

        # Create orchestrator
        orchestrator = AgentOrchestrator()

        # Execute pipeline with job tracking
        results = orchestrator.execute_full_pipeline(
            project_id,
            transcript,
            job_id=job_id,
            db=db
        )

        # Update job with completion
        job = db.query(AsyncJob).filter(AsyncJob.id == job_id).first()
        if job:
            job.status = JobStatus.COMPLETED.value
            job.completed_at = datetime.utcnow()
            job.progress_percent = 100
            job.current_step = "All agents completed successfully"
            db.commit()

        # Update project status to complete
        project = db.query(Project).filter(Project.id == project_id).first()
        if project:
            project.status = ProjectStatus.COMPLETE.value
            db.commit()

        print(f"\n{'='*80}")
        print(f"[ASYNC] Pipeline execution completed for project: {project_id}")
        print(f"[ASYNC] Job ID: {job_id}")
        print(f"{'='*80}\n")
        sys.stdout.flush()

        if progress_callback:
            progress_callback({
                "job_id": job_id,
                "status": "completed",
                "progress_percent": 100,
                "message": "All agents completed"
            })

    except Exception as e:
        print(f"\n[ASYNC ERROR] Pipeline execution failed for project: {project_id}")
        print(f"[ASYNC ERROR] Job ID: {job_id}")
        print(f"[ASYNC ERROR] Error: {type(e).__name__}: {str(e)}")
        sys.stdout.flush()

        # Update job with error
        job = db.query(AsyncJob).filter(AsyncJob.id == job_id).first()
        if job:
            job.status = JobStatus.FAILED.value
            job.completed_at = datetime.utcnow()
            job.error_message = f"{type(e).__name__}: {str(e)}"
            db.commit()

        if progress_callback:
            progress_callback({
                "job_id": job_id,
                "status": "failed",
                "error": str(e)
            })

    finally:
        db.close()


def start_async_pipeline(
    project_id: str,
    transcript: str,
    job_id: str
) -> None:
    """
    Start async pipeline execution in a background thread.

    Args:
        project_id: Project ID
        transcript: Raw transcript
        job_id: AsyncJob ID for tracking
    """
    # Run in daemon thread so it doesn't block main process
    thread = threading.Thread(
        target=execute_pipeline_async,
        args=(project_id, transcript, job_id),
        daemon=False
    )
    thread.start()
    print(f"[THREAD] Started background thread for project {project_id} (job: {job_id})")


def get_job_progress(job_id: str) -> Dict[str, Any]:
    """
    Get current job progress including agent execution details.

    Args:
        job_id: AsyncJob ID

    Returns:
        Dictionary with job progress and agent details
    """
    db = SessionLocal()

    try:
        job = db.query(AsyncJob).filter(AsyncJob.id == job_id).first()

        if not job:
            return {"error": "Job not found"}

        # Parse pipeline data if stored
        agents_completed = []
        agents_pending = []

        if job.pipeline_data:
            import json
            try:
                pipeline = json.loads(job.pipeline_data) if isinstance(job.pipeline_data, str) else job.pipeline_data
                agents_completed = pipeline if isinstance(pipeline, list) else []
            except:
                agents_completed = []

        # Calculate pending agents
        agent_names = [
            "Discovery Agent",
            "Requirements Agent",
            "Requirements Reviewer",
            "Solution Architect",
            "Risk Manager",
            "Roadmap Engineer",
            "Feasibility Analyzer",
            "Cost Optimizer",
            "Security Auditor",
        ]

        completed_count = len(agents_completed)
        for i, name in enumerate(agent_names):
            if i >= completed_count:
                agents_pending.append({
                    "agent_number": i + 1,
                    "agent_name": name
                })

        response = {
            "job_id": job_id,
            "project_id": job.project_id,
            "status": job.status,
            "progress_percent": job.progress_percent or 0,
            "current_step": job.current_step or "Initializing...",
            "agents_completed": agents_completed,
            "agents_pending": agents_pending,
            "agents_total": 9,
            "error_message": job.error_message,
            "started_at": job.started_at.isoformat() if job.started_at else None,
            "completed_at": job.completed_at.isoformat() if job.completed_at else None,
        }

        return response

    finally:
        db.close()
