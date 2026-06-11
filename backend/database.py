"""
FDE Copilot Database Layer
SQLAlchemy models for persistent state management
"""

import json
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Text, DateTime, Integer, Float, Enum, JSON, ForeignKey, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
import enum

# Database URL (PostgreSQL)
DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/fde_copilot_enterprise"

engine = create_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=40,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class ProjectStatus(str, enum.Enum):
    """Project lifecycle status"""
    CREATED = "created"
    DISCOVERY_IN_PROGRESS = "discovery_in_progress"
    DISCOVERY_COMPLETE = "discovery_complete"
    REQUIREMENTS_IN_PROGRESS = "requirements_in_progress"
    REQUIREMENTS_COMPLETE = "requirements_complete"
    REQUIREMENTS_REVIEW_IN_PROGRESS = "requirements_review_in_progress"
    SOLUTION_IN_PROGRESS = "solution_in_progress"
    SOLUTION_COMPLETE = "solution_complete"
    RISK_ASSESSMENT_COMPLETE = "risk_assessment_complete"
    ROADMAP_COMPLETE = "roadmap_complete"
    COMPLETE = "complete"


class AgentExecutionStatus(str, enum.Enum):
    """Agent execution status"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    RETRYING = "retrying"


# ============================================================================
# DATABASE MODELS
# ============================================================================

class Project(Base):
    """Master project record"""
    __tablename__ = "projects"

    id = Column(String, primary_key=True, index=True)
    client_name = Column(String, nullable=False)
    project_name = Column(String, nullable=False)
    raw_transcript = Column(Text, nullable=False)
    status = Column(String, default=ProjectStatus.CREATED.value)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    executions = relationship("AgentExecution", back_populates="project", cascade="all, delete-orphan")
    business_needs = relationship("BusinessNeeds", back_populates="project", uselist=False, cascade="all, delete-orphan")
    requirements = relationship("Requirements", back_populates="project", uselist=False, cascade="all, delete-orphan")
    requirements_review = relationship("RequirementsReview", back_populates="project", uselist=False, cascade="all, delete-orphan")
    solution_plan = relationship("SolutionPlan", back_populates="project", uselist=False, cascade="all, delete-orphan")
    risk_assessment = relationship("RiskAssessment", back_populates="project", uselist=False, cascade="all, delete-orphan")
    roadmap = relationship("Roadmap", back_populates="project", uselist=False, cascade="all, delete-orphan")

    __table_args__ = (
        Index('ix_projects_status_created', 'status', 'created_at'),
    )


class AgentExecution(Base):
    """Track every agent execution"""
    __tablename__ = "agent_executions"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), index=True, nullable=False)
    agent_name = Column(String, index=True)
    agent_type = Column(String)  # DISCOVERY, REQUIREMENTS, ARCHITECT, etc
    status = Column(String, default=AgentExecutionStatus.PENDING.value)
    input_data = Column(JSON)
    output_data = Column(JSON)
    error_message = Column(Text)
    execution_time_ms = Column(Integer)
    tokens_used = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    completed_at = Column(DateTime)

    # Relationship
    project = relationship("Project", back_populates="executions")

    __table_args__ = (
        Index('ix_agent_executions_project_agent', 'project_id', 'agent_name'),
    )


class BusinessNeeds(Base):
    """Agent 1: Discovery - Business needs extraction"""
    __tablename__ = "business_needs"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), unique=True, nullable=False)
    business_goal = Column(Text)
    current_problem = Column(Text)
    expected_outcome = Column(Text)
    stakeholders_involved = Column(JSON)  # List of roles/teams
    urgency_level = Column(String)  # high/medium/low
    metric_baseline = Column(JSON)  # Current metrics
    metric_target = Column(JSON)  # Target metrics
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="business_needs")


class Requirements(Base):
    """Agent 2: Requirements - Technical specs generation"""
    __tablename__ = "requirements"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), unique=True, nullable=False)
    functional_requirements = Column(JSON)  # List of features
    non_functional_requirements = Column(JSON)  # SLAs, security, etc
    identified_risks = Column(JSON)  # Risk list
    assumptions = Column(JSON)  # Constraints
    estimated_complexity = Column(String)  # low/medium/high
    estimated_effort_weeks = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="requirements")


class RequirementsReview(Base):
    """Agent 3: Requirements Reviewer - QA/validation of specs"""
    __tablename__ = "requirements_review"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), unique=True, nullable=False)
    review_status = Column(String)  # approved/needs_revision/rejected
    feedback = Column(JSON)  # Structured feedback
    missing_requirements = Column(JSON)  # What was missed
    scope_issues = Column(JSON)  # Scope creep warnings
    approved_requirements = Column(JSON)  # Final approved specs
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="requirements_review")


class SolutionPlan(Base):
    """Agent 4: Architect - Tech stack + architecture design"""
    __tablename__ = "solution_plan"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), unique=True, nullable=False)
    technology_stack = Column(JSON)  # Frontend, backend, DB, infra
    architecture_decisions = Column(JSON)  # Why each choice
    architecture_diagram = Column(Text)  # ASCII/text diagram
    integration_points = Column(JSON)  # External systems
    scalability_notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="solution_plan")


class RiskAssessment(Base):
    """Agent 5: Risk Manager - Deep risk analysis"""
    __tablename__ = "risk_assessment"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), unique=True, nullable=False)
    identified_risks = Column(JSON)  # Risk list with severity
    mitigation_strategies = Column(JSON)  # How to handle each risk
    critical_path_items = Column(JSON)  # Must-do items
    dependency_warnings = Column(JSON)  # External dependencies
    contingency_plans = Column(JSON)  # If risk occurs
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="risk_assessment")


class Roadmap(Base):
    """Agent 6: Roadmap Engineer - 4-week execution plan"""
    __tablename__ = "roadmap"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), unique=True, nullable=False)
    weekly_plan = Column(JSON)  # Week 1-4 breakdown
    team_composition = Column(JSON)  # Roles + count
    resource_requirements = Column(JSON)  # Infrastructure, licenses
    success_metrics = Column(JSON)  # How to measure success
    go_live_checklist = Column(JSON)  # Pre-launch tasks
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="roadmap")


# Create all tables
def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Dependency for FastAPI to get DB session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
