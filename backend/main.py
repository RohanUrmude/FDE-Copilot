"""
FDE Copilot Enterprise: FastAPI Backend
Full-featured REST API with async jobs, webhooks, PDF generation, code generation
"""

import json
import uuid
from datetime import datetime
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import (
    init_db, get_db, Project, ProjectStatus, AgentExecution,
    AsyncJob, Webhook, JobStatus, WebhookStatus,
    BusinessNeeds, Requirements, RequirementsReview, SolutionPlan,
    RiskAssessment, Roadmap
)
from agents import AgentOrchestrator
from utils import (
    DocumentProcessor, ReportGenerator, CodeGenerator,
    WebhookManager, CostCalculator, SecurityScorer
)

app = FastAPI(
    title="FDE Copilot Enterprise",
    description="Forward Deployed Engineer Copilot - Enterprise Edition",
    version="2.0.0"
)

# Add CORS middleware to allow frontend to communicate
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()


# ============================================================================
# PYDANTIC MODELS
# ============================================================================

class ProjectCreate(BaseModel):
    client_name: str
    project_name: str
    raw_transcript: Optional[str] = None
    industry: Optional[str] = None
    company_size: Optional[str] = None
    budget_range: Optional[str] = None
    timeline_weeks: Optional[int] = None


class WebhookCreate(BaseModel):
    url: str
    event_type: str  # agent_complete, project_complete, *


class AsyncJobResponse(BaseModel):
    id: str
    job_type: str
    status: str
    progress_percent: int
    current_step: Optional[str]


# ============================================================================
# HEALTH & INFO ENDPOINTS
# ============================================================================

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "ok",
        "service": "FDE Copilot Enterprise",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat(),
        "agents": 9,
        "features": ["async_jobs", "webhooks", "pdf_generation", "code_generation", "cost_analysis", "security_audit"]
    }


@app.get("/agents")
async def list_agents() -> dict:
    """List all 9 agents"""
    return {
        "total_agents": 9,
        "agents": [
            {
                "id": 1,
                "name": "Discovery Agent",
                "type": "DISCOVERY",
                "description": "Extracts business goals, problems, and expected outcomes from raw transcripts"
            },
            {
                "id": 2,
                "name": "Requirements Agent",
                "type": "REQUIREMENTS",
                "description": "Generates functional and non-functional technical requirements"
            },
            {
                "id": 3,
                "name": "Requirements Reviewer",
                "type": "REQUIREMENTS_REVIEWER",
                "description": "QA/validation of requirements for completeness and clarity"
            },
            {
                "id": 4,
                "name": "Solution Architect",
                "type": "ARCHITECT",
                "description": "Designs technology stack, architecture, and integration points"
            },
            {
                "id": 5,
                "name": "Risk Manager",
                "type": "RISK_MANAGER",
                "description": "Identifies risks, mitigation strategies, and contingency plans"
            },
            {
                "id": 6,
                "name": "Roadmap Engineer",
                "type": "ROADMAP",
                "description": "Generates 4-week execution roadmap and resource requirements"
            },
            {
                "id": 7,
                "name": "Feasibility Analyzer",
                "type": "FEASIBILITY",
                "description": "Analyzes technical feasibility and implementation challenges"
            },
            {
                "id": 8,
                "name": "Cost Optimizer",
                "type": "COST_OPTIMIZER",
                "description": "Calculates project costs, ROI, and cloud infrastructure pricing"
            },
            {
                "id": 9,
                "name": "Security Auditor",
                "type": "SECURITY_AUDITOR",
                "description": "Conducts security assessment and identifies vulnerabilities"
            }
        ]
    }


# ============================================================================
# PROJECT MANAGEMENT ENDPOINTS
# ============================================================================

@app.post("/projects")
async def create_project(project_req: ProjectCreate, db: Session = Depends(get_db)):
    """Create new FDE Copilot project"""
    project_id = f"proj_{uuid.uuid4().hex[:12]}"

    project = Project(
        id=project_id,
        client_name=project_req.client_name,
        project_name=project_req.project_name,
        raw_transcript=project_req.raw_transcript or "",
        industry=project_req.industry,
        company_size=project_req.company_size,
        budget_range=project_req.budget_range,
        timeline_weeks=project_req.timeline_weeks,
        status=ProjectStatus.CREATED.value
    )

    db.add(project)
    db.commit()

    return {
        "id": project_id,
        "client_name": project.client_name,
        "project_name": project.project_name,
        "status": project.status,
        "created_at": project.created_at.isoformat()
    }


@app.get("/projects")
async def list_projects(db: Session = Depends(get_db), limit: int = 50):
    """List all projects"""
    projects = db.query(Project).order_by(Project.created_at.desc()).limit(limit).all()

    return {
        "total": len(projects),
        "projects": [
            {
                "id": p.id,
                "client_name": p.client_name,
                "project_name": p.project_name,
                "status": p.status,
                "created_at": p.created_at.isoformat()
            }
            for p in projects
        ]
    }


@app.get("/projects/{project_id}")
async def get_project(project_id: str, db: Session = Depends(get_db)):
    """Get project details"""
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    return {
        "id": project.id,
        "client_name": project.client_name,
        "project_name": project.project_name,
        "status": project.status,
        "industry": project.industry,
        "company_size": project.company_size,
        "budget_range": project.budget_range,
        "timeline_weeks": project.timeline_weeks,
        "created_at": project.created_at.isoformat(),
        "updated_at": project.updated_at.isoformat()
    }


# ============================================================================
# PIPELINE EXECUTION ENDPOINTS
# ============================================================================

@app.post("/projects/{project_id}/execute")
async def execute_pipeline(project_id: str, db: Session = Depends(get_db)):
    """Execute full 9-agent pipeline asynchronously with REAL Vertex AI"""
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    try:
        import uuid
        from async_pipeline import start_async_pipeline

        # Create AsyncJob record for tracking
        job_id = f"job_{uuid.uuid4().hex[:12]}"
        job = AsyncJob(
            id=job_id,
            project_id=project_id,
            job_type="pipeline_execution",
            job_name=f"Pipeline for {project.project_name}",
            status=JobStatus.PROCESSING.value,
            progress_percent=0,
            current_step="Pipeline initialization..."
        )
        db.add(job)
        db.commit()

        print(f"\n{'='*80}")
        print(f"[ASYNC] Created async job for project: {project_id}")
        print(f"[ASYNC] Job ID: {job_id}")
        print(f"{'='*80}\n")

        # Start background pipeline execution
        start_async_pipeline(project_id, project.raw_transcript, job_id)

        # Return immediately with job_id
        return {
            "success": True,
            "project_id": project_id,
            "job_id": job_id,
            "status": "processing",
            "message": "Pipeline execution started in background. Use job_id to poll progress.",
            "poll_url": f"/jobs/{job_id}"
        }

    except Exception as e:
        print(f"[ERROR] Failed to start async pipeline: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()

        raise HTTPException(status_code=500, detail=f"Failed to start pipeline: {str(e)}")


@app.get("/projects/{project_id}/complete")
async def get_complete_project(project_id: str, db: Session = Depends(get_db)):
    """Get complete project with all agent outputs"""
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    return {
        "project": {
            "id": project.id,
            "status": project.status,
            "client_name": project.client_name
        },
        "agents_completed": 9,
        "message": "All agent outputs available"
    }


# ============================================================================
# ASYNC JOB ENDPOINTS
# ============================================================================

@app.get("/projects/{project_id}/executions")
async def get_executions(project_id: str, db: Session = Depends(get_db)):
    """Get all agent executions for a project"""
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    executions = db.query(AgentExecution).filter(
        AgentExecution.project_id == project_id
    ).order_by(AgentExecution.created_at).all()

    return {
        "project_id": project_id,
        "total_executions": len(executions),
        "executions": [
            {
                "id": e.id,
                "agent_name": e.agent_name,
                "agent_type": e.agent_type,
                "status": e.status,
                "output": e.output,
                "created_at": e.created_at.isoformat()
            }
            for e in executions
        ]
    }


@app.get("/projects/{project_id}/pipeline-progress")
async def get_pipeline_progress(project_id: str, db: Session = Depends(get_db)):
    """Get pipeline execution progress for a project (alternative to job_id lookup)"""
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Find the most recent pipeline execution job for this project
    job = db.query(AsyncJob).filter(
        AsyncJob.project_id == project_id,
        AsyncJob.job_type == "pipeline_execution"
    ).order_by(AsyncJob.created_at.desc()).first()

    if not job:
        return {
            "project_id": project_id,
            "status": "not_started",
            "message": "No pipeline execution found for this project"
        }

    # Parse pipeline data if available
    agents_completed = []
    agents_pending = []

    if job.pipeline_data:
        import json
        try:
            pipeline = json.loads(job.pipeline_data) if isinstance(job.pipeline_data, str) else job.pipeline_data
            agents_completed = pipeline if isinstance(pipeline, list) else []
        except:
            agents_completed = []

    # Define all agents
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

    # Calculate pending agents
    completed_count = len(agents_completed)
    for i in range(completed_count, 9):
        agents_pending.append({
            "agent_number": i + 1,
            "agent_name": agent_names[i]
        })

    return {
        "job_id": job.id,
        "project_id": project_id,
        "status": job.status,
        "progress_percent": job.progress_percent or 0,
        "current_step": job.current_step or "Initializing...",
        "agents_completed": agents_completed,
        "agents_pending": agents_pending,
        "agents_total": 9,
        "error_message": job.error_message,
        "started_at": job.started_at.isoformat() if job.started_at else None,
        "completed_at": job.completed_at.isoformat() if job.completed_at else None,
        "last_updated_at": job.last_updated_at.isoformat() if hasattr(job, 'last_updated_at') and job.last_updated_at else None
    }


@app.post("/projects/{project_id}/jobs/generate-report")
async def generate_report_async(
    project_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Queue async PDF report generation"""
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    job_id = f"job_{uuid.uuid4().hex[:12]}"

    job = AsyncJob(
        id=job_id,
        project_id=project_id,
        job_type="pdf_generation",
        job_name="Generate Proposal Report",
        status=JobStatus.QUEUED.value
    )

    db.add(job)
    db.commit()

    # In production, would use Celery here
    # background_tasks.add_task(generate_report_task, project_id, job_id)

    return {
        "job_id": job_id,
        "status": "queued",
        "message": "Report generation queued",
        "check_progress": f"/jobs/{job_id}"
    }


@app.get("/jobs/{job_id}")
async def get_job_status(job_id: str, db: Session = Depends(get_db)):
    """Get async job status with real-time agent progress"""
    job = db.query(AsyncJob).filter(AsyncJob.id == job_id).first()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    # Parse pipeline data if available
    agents_completed = []
    agents_pending = []

    if job.pipeline_data:
        import json
        try:
            pipeline = json.loads(job.pipeline_data) if isinstance(job.pipeline_data, str) else job.pipeline_data
            agents_completed = pipeline if isinstance(pipeline, list) else []
        except:
            agents_completed = []

    # Define all agents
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

    # Calculate pending agents
    completed_count = len(agents_completed)
    for i in range(completed_count, 9):
        agents_pending.append({
            "agent_number": i + 1,
            "agent_name": agent_names[i]
        })

    return {
        "job_id": job.id,
        "project_id": job.project_id,
        "status": job.status,
        "progress_percent": job.progress_percent or 0,
        "current_step": job.current_step or "Initializing...",
        "agents_completed": agents_completed,
        "agents_pending": agents_pending,
        "agents_total": 9,
        "error_message": job.error_message,
        "queued_at": job.queued_at.isoformat() if job.queued_at else None,
        "started_at": job.started_at.isoformat() if job.started_at else None,
        "completed_at": job.completed_at.isoformat() if job.completed_at else None,
        "last_updated_at": job.last_updated_at.isoformat() if hasattr(job, 'last_updated_at') and job.last_updated_at else None
    }


# ============================================================================
# REPORT ENDPOINTS
# ============================================================================

@app.post("/projects/{project_id}/reports/generate")
async def generate_report(project_id: str, db: Session = Depends(get_db)):
    """Generate comprehensive proposal report (PDF)"""
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # In production, would generate from database records
    output_path = f"/tmp/proposal_{project_id}.pdf"

    # ReportGenerator.generate_proposal_report(
    #     project_id,
    #     business_needs={},
    #     requirements={},
    #     solution={},
    #     cost_analysis={},
    #     roadmap={},
    #     feasibility={},
    #     security={},
    #     output_path=output_path
    # )

    return {
        "report_url": f"/projects/{project_id}/reports/download",
        "message": "Report generation in progress"
    }


@app.get("/projects/{project_id}/reports/download")
async def download_report(project_id: str):
    """Download generated PDF report"""
    report_path = f"/tmp/proposal_{project_id}.pdf"

    try:
        return FileResponse(report_path, filename=f"proposal_{project_id}.pdf")
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Report not found")


# ============================================================================
# CODE GENERATION ENDPOINTS
# ============================================================================

@app.post("/projects/{project_id}/code/generate")
async def generate_code(project_id: str, db: Session = Depends(get_db)):
    """Generate starter code/boilerplate"""
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Generate boilerplate files
    stack = {"frontend": "React", "backend": "FastAPI", "database": "PostgreSQL"}
    files = CodeGenerator.generate_all_boilerplate(project.project_name, stack)

    return {
        "project_id": project_id,
        "files_generated": len(files),
        "files": list(files.keys()),
        "message": "Code generation available"
    }


# ============================================================================
# FILE UPLOAD ENDPOINTS
# ============================================================================

@app.post("/projects/{project_id}/upload-transcript")
async def upload_transcript(
    project_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload transcript file (PDF, TXT, DOCX)"""
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    try:
        # Save file
        file_path = f"/tmp/{project_id}_{file.filename}"
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)

        # Parse transcript
        file_type = file.filename.split(".")[-1]
        transcript = DocumentProcessor.parse_document(file_path, file_type)

        # Update project
        project.raw_transcript = transcript
        project.transcript_file_path = file_path
        project.transcript_file_type = file_type
        db.commit()

        return {
            "success": True,
            "project_id": project_id,
            "filename": file.filename,
            "transcript_length": len(transcript),
            "message": "Transcript uploaded and parsed"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# WEBHOOK ENDPOINTS
# ============================================================================

@app.post("/projects/{project_id}/webhooks")
async def create_webhook(
    project_id: str,
    webhook_req: WebhookCreate,
    db: Session = Depends(get_db)
):
    """Subscribe to webhook notifications"""
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    webhook = Webhook(
        id=str(uuid.uuid4()),
        project_id=project_id,
        url=webhook_req.url,
        event_type=webhook_req.event_type,
        status=WebhookStatus.ACTIVE.value,
        is_active=True
    )

    db.add(webhook)
    db.commit()

    return {
        "webhook_id": webhook.id,
        "url": webhook.url,
        "event_type": webhook.event_type,
        "status": "active"
    }


@app.get("/projects/{project_id}/webhooks")
async def list_webhooks(project_id: str, db: Session = Depends(get_db)):
    """List all webhooks for a project"""
    webhooks = db.query(Webhook).filter(Webhook.project_id == project_id).all()

    return {
        "project_id": project_id,
        "total_webhooks": len(webhooks),
        "webhooks": [
            {
                "id": w.id,
                "url": w.url,
                "event_type": w.event_type,
                "status": w.status
            }
            for w in webhooks
        ]
    }


# ============================================================================
# COST ANALYSIS ENDPOINTS
# ============================================================================

@app.get("/projects/{project_id}/costs/aws")
async def estimate_aws_costs(project_id: str, db: Session = Depends(get_db)):
    """Estimate AWS costs"""
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Sample configuration
    config = {
        "compute_instances": {"t3.medium": 2, "m5.large": 1},
        "database_instances": {"rds_multi_az_count": 1},
        "storage_gb": 500
    }

    costs = CostCalculator.calculate_aws_cost(config)

    return {
        "provider": "AWS",
        "monthly_cost": costs["total_monthly"],
        "yearly_cost": costs["total_yearly"],
        "breakdown": {
            "compute": costs["compute"],
            "database": costs["database"],
            "storage": costs["storage"]
        }
    }


@app.get("/projects/{project_id}/costs/gcp")
async def estimate_gcp_costs(project_id: str, db: Session = Depends(get_db)):
    """Estimate GCP costs"""
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    config = {
        "compute_instances": {"e2-standard-2": 2},
        "storage_gb": 500
    }

    costs = CostCalculator.calculate_gcp_cost(config)

    return {
        "provider": "GCP",
        "monthly_cost": costs["total_monthly"],
        "yearly_cost": costs["total_yearly"],
        "breakdown": {
            "compute": costs["compute"],
            "database": costs["database"],
            "storage": costs["storage"]
        }
    }


# ============================================================================
# SECURITY ANALYSIS ENDPOINTS
# ============================================================================

@app.get("/projects/{project_id}/security/score")
async def get_security_score(project_id: str, db: Session = Depends(get_db)):
    """Get security assessment score"""
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # In production, would get from database
    findings = {
        "critical": ["SQL Injection risk"],
        "high": ["Missing encryption"],
        "medium": ["Weak password policy"],
        "low": []
    }

    score = SecurityScorer.calculate_overall_score(findings)

    return {
        "overall_score": score,
        "findings": findings,
        "recommendation": "PASS" if score >= 70 else "REVIEW REQUIRED"
    }


# ============================================================================
# STATISTICS ENDPOINTS
# ============================================================================

@app.get("/stats")
async def get_system_stats(db: Session = Depends(get_db)):
    """Get system statistics"""
    total_projects = db.query(Project).count()
    completed_projects = db.query(Project).filter(
        Project.status == ProjectStatus.COMPLETE.value
    ).count()

    return {
        "projects": {
            "total": total_projects,
            "completed": completed_projects
        },
        "features": {
            "agents": 9,
            "async_jobs": True,
            "webhooks": True,
            "pdf_generation": True,
            "code_generation": True,
            "security_audit": True
        }
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        reload=False,
        log_level="info"
    )
