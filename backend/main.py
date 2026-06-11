"""
FDE Copilot: FastAPI Backend
Production-grade REST API for the 6-agent orchestration system
"""

import json
import uuid
from datetime import datetime
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import (
    init_db, get_db, Project, ProjectStatus, AgentExecution,
    BusinessNeeds, Requirements, RequirementsReview, SolutionPlan,
    RiskAssessment, Roadmap
)
from agents import AgentOrchestrator

# Initialize FastAPI
app = FastAPI(
    title="FDE Copilot",
    description="Forward Deployed Engineer Copilot - Multi-Agent Solution Engineering",
    version="1.0.0"
)

# Initialize database
init_db()

# Initialize orchestrator
orchestrator = AgentOrchestrator()


# ============================================================================
# PYDANTIC MODELS (Request/Response)
# ============================================================================

class ProjectCreate(BaseModel):
    """Create new project request"""
    client_name: str
    project_name: str
    raw_transcript: str


class ProjectResponse(BaseModel):
    """Project response"""
    id: str
    client_name: str
    project_name: str
    status: str
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class ExecutionResponse(BaseModel):
    """Agent execution response"""
    id: str
    agent_name: str
    agent_type: str
    status: str
    execution_time_ms: int
    created_at: str

    class Config:
        from_attributes = True


class CompleteResponse(BaseModel):
    """Complete project response with all data"""
    project: ProjectResponse
    business_needs: Optional[dict] = None
    requirements: Optional[dict] = None
    requirements_review: Optional[dict] = None
    solution_plan: Optional[dict] = None
    risk_assessment: Optional[dict] = None
    roadmap: Optional[dict] = None
    executions: List[ExecutionResponse] = []


# ============================================================================
# REST API ENDPOINTS
# ============================================================================

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "ok",
        "service": "FDE Copilot",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.post("/projects")
async def create_project(
    project_req: ProjectCreate,
    db: Session = Depends(get_db)
) -> ProjectResponse:
    """
    Create a new FDE Copilot project
    """
    project_id = f"proj_{uuid.uuid4().hex[:12]}"

    project = Project(
        id=project_id,
        client_name=project_req.client_name,
        project_name=project_req.project_name,
        raw_transcript=project_req.raw_transcript,
        status=ProjectStatus.CREATED.value
    )

    db.add(project)
    db.commit()
    db.refresh(project)

    return ProjectResponse.from_orm(project)


@app.get("/projects/{project_id}")
async def get_project(
    project_id: str,
    db: Session = Depends(get_db)
) -> ProjectResponse:
    """
    Get project by ID
    """
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    return ProjectResponse.from_orm(project)


@app.post("/projects/{project_id}/execute")
async def execute_pipeline(
    project_id: str,
    db: Session = Depends(get_db)
) -> dict:
    """
    Execute the full 6-agent pipeline for a project
    Chains: Discovery → Requirements → Reviewer → Architect → Risk → Roadmap
    """
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    if project.status != ProjectStatus.CREATED.value:
        raise HTTPException(
            status_code=400,
            detail=f"Project already executed. Current status: {project.status}"
        )

    try:
        # Execute full pipeline
        result = orchestrator.execute_full_pipeline(
            project_id,
            project.raw_transcript
        )

        return {
            "success": True,
            "project_id": project_id,
            "status": "complete",
            "pipeline_stages": len(result["pipeline"]),
            "message": "All 6 agents executed successfully"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/projects/{project_id}/complete")
async def get_complete_project(
    project_id: str,
    db: Session = Depends(get_db)
) -> CompleteResponse:
    """
    Get complete project data with all agent outputs
    """
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Fetch all related data
    business_needs = db.query(BusinessNeeds).filter(
        BusinessNeeds.project_id == project_id
    ).first()

    requirements = db.query(Requirements).filter(
        Requirements.project_id == project_id
    ).first()

    requirements_review = db.query(RequirementsReview).filter(
        RequirementsReview.project_id == project_id
    ).first()

    solution_plan = db.query(SolutionPlan).filter(
        SolutionPlan.project_id == project_id
    ).first()

    risk_assessment = db.query(RiskAssessment).filter(
        RiskAssessment.project_id == project_id
    ).first()

    roadmap = db.query(Roadmap).filter(
        Roadmap.project_id == project_id
    ).first()

    executions = db.query(AgentExecution).filter(
        AgentExecution.project_id == project_id
    ).all()

    # Build response
    return CompleteResponse(
        project=ProjectResponse.from_orm(project),
        business_needs={
            "business_goal": business_needs.business_goal,
            "current_problem": business_needs.current_problem,
            "expected_outcome": business_needs.expected_outcome,
            "stakeholders_involved": business_needs.stakeholders_involved,
            "urgency_level": business_needs.urgency_level,
            "metric_baseline": business_needs.metric_baseline,
            "metric_target": business_needs.metric_target
        } if business_needs else None,
        requirements={
            "functional_requirements": requirements.functional_requirements,
            "non_functional_requirements": requirements.non_functional_requirements,
            "identified_risks": requirements.identified_risks,
            "assumptions": requirements.assumptions,
            "estimated_complexity": requirements.estimated_complexity,
            "estimated_effort_weeks": requirements.estimated_effort_weeks
        } if requirements else None,
        requirements_review={
            "review_status": requirements_review.review_status,
            "feedback": requirements_review.feedback,
            "missing_requirements": requirements_review.missing_requirements,
            "scope_issues": requirements_review.scope_issues
        } if requirements_review else None,
        solution_plan={
            "technology_stack": solution_plan.technology_stack,
            "architecture_decisions": solution_plan.architecture_decisions,
            "architecture_diagram": solution_plan.architecture_diagram,
            "integration_points": solution_plan.integration_points,
            "scalability_notes": solution_plan.scalability_notes
        } if solution_plan else None,
        risk_assessment={
            "identified_risks": risk_assessment.identified_risks,
            "mitigation_strategies": risk_assessment.mitigation_strategies,
            "critical_path_items": risk_assessment.critical_path_items,
            "dependency_warnings": risk_assessment.dependency_warnings,
            "contingency_plans": risk_assessment.contingency_plans
        } if risk_assessment else None,
        roadmap={
            "weekly_plan": roadmap.weekly_plan,
            "team_composition": roadmap.team_composition,
            "resource_requirements": roadmap.resource_requirements,
            "success_metrics": roadmap.success_metrics,
            "go_live_checklist": roadmap.go_live_checklist
        } if roadmap else None,
        executions=[ExecutionResponse.from_orm(e) for e in executions]
    )


@app.get("/projects")
async def list_projects(
    db: Session = Depends(get_db),
    limit: int = 50,
    offset: int = 0
) -> dict:
    """
    List all projects with pagination
    """
    projects = db.query(Project).order_by(
        Project.created_at.desc()
    ).offset(offset).limit(limit).all()

    total = db.query(Project).count()

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "projects": [ProjectResponse.from_orm(p) for p in projects]
    }


@app.get("/projects/{project_id}/executions")
async def get_executions(
    project_id: str,
    db: Session = Depends(get_db)
) -> dict:
    """
    Get all agent executions for a project
    """
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    executions = db.query(AgentExecution).filter(
        AgentExecution.project_id == project_id
    ).order_by(AgentExecution.created_at.asc()).all()

    return {
        "project_id": project_id,
        "total_executions": len(executions),
        "executions": [
            {
                "id": e.id,
                "agent_name": e.agent_name,
                "agent_type": e.agent_type,
                "status": e.status,
                "execution_time_ms": e.execution_time_ms,
                "created_at": e.created_at.isoformat() if e.created_at else None,
                "completed_at": e.completed_at.isoformat() if e.completed_at else None
            }
            for e in executions
        ]
    }


@app.post("/projects/{project_id}/upload-transcript")
async def upload_transcript(
    project_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
) -> dict:
    """
    Upload transcript file for a project
    Supports .txt, .pdf (basic text extraction)
    """
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Read file content
    content = await file.read()

    try:
        if file.filename.endswith(".txt"):
            transcript = content.decode("utf-8")
        elif file.filename.endswith(".pdf"):
            # Basic PDF text extraction (would use PyPDF2 in production)
            transcript = content.decode("utf-8", errors="ignore")
        else:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file type. Use .txt or .pdf"
            )

        # Update project
        project.raw_transcript = transcript
        db.commit()

        return {
            "success": True,
            "project_id": project_id,
            "filename": file.filename,
            "transcript_length": len(transcript),
            "message": "Transcript uploaded successfully"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# STATUS & STATS ENDPOINTS
# ============================================================================

@app.get("/stats")
async def get_stats(db: Session = Depends(get_db)) -> dict:
    """
    Get system statistics
    """
    total_projects = db.query(Project).count()
    completed_projects = db.query(Project).filter(
        Project.status == ProjectStatus.COMPLETE.value
    ).count()

    total_executions = db.query(AgentExecution).count()
    successful_executions = db.query(AgentExecution).filter(
        AgentExecution.status == "success"
    ).count()

    failed_executions = db.query(AgentExecution).filter(
        AgentExecution.status == "failed"
    ).count()

    return {
        "projects": {
            "total": total_projects,
            "completed": completed_projects,
            "completion_rate": f"{(completed_projects / total_projects * 100):.1f}%" if total_projects > 0 else "0%"
        },
        "executions": {
            "total": total_executions,
            "successful": successful_executions,
            "failed": failed_executions,
            "success_rate": f"{(successful_executions / total_executions * 100):.1f}%" if total_executions > 0 else "0%"
        }
    }


@app.get("/agents")
async def list_agents() -> dict:
    """
    List all available agents
    """
    return {
        "total_agents": 6,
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
            }
        ]
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )
