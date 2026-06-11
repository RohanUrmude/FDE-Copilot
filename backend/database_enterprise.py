"""
FDE Copilot Enterprise Database Layer
Enhanced with async jobs, webhooks, costs, security, and code generation
"""

import json
from datetime import datetime
from sqlalchemy import (
    create_engine, Column, String, Text, DateTime, Integer, Float,
    Enum, JSON, ForeignKey, Index, Boolean, LargeBinary, DECIMAL
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
import enum

DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/fde_copilot_enterprise"

engine = create_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=40,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ============================================================================
# ENUMS
# ============================================================================

class ProjectStatus(str, enum.Enum):
    CREATED = "created"
    DISCOVERY_COMPLETE = "discovery_complete"
    REQUIREMENTS_COMPLETE = "requirements_complete"
    FEASIBILITY_COMPLETE = "feasibility_complete"
    COST_ANALYSIS_COMPLETE = "cost_analysis_complete"
    SECURITY_AUDIT_COMPLETE = "security_audit_complete"
    REPORT_GENERATED = "report_generated"
    CODE_GENERATED = "code_generated"
    COMPLETE = "complete"


class AgentExecutionStatus(str, enum.Enum):
    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    RETRYING = "retrying"


class JobStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class WebhookStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    FAILED = "failed"


class SecurityLevel(str, enum.Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


# ============================================================================
# ORIGINAL TABLES (Enhanced)
# ============================================================================

class Project(Base):
    """Master project record - ENHANCED"""
    __tablename__ = "projects"

    id = Column(String, primary_key=True, index=True)
    client_name = Column(String, nullable=False)
    project_name = Column(String, nullable=False)
    raw_transcript = Column(Text, nullable=False)
    status = Column(String, default=ProjectStatus.CREATED.value)

    # NEW: File storage
    transcript_file_path = Column(String, nullable=True)  # Path to uploaded PDF/doc
    transcript_file_type = Column(String, nullable=True)  # pdf, docx, txt

    # NEW: Metadata
    industry = Column(String, nullable=True)
    company_size = Column(String, nullable=True)
    budget_range = Column(String, nullable=True)
    timeline_weeks = Column(Integer, nullable=True)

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
    feasibility = relationship("Feasibility", back_populates="project", uselist=False, cascade="all, delete-orphan")
    cost_analysis = relationship("CostAnalysis", back_populates="project", uselist=False, cascade="all, delete-orphan")
    security_audit = relationship("SecurityAudit", back_populates="project", uselist=False, cascade="all, delete-orphan")
    generated_report = relationship("GeneratedReport", back_populates="project", uselist=False, cascade="all, delete-orphan")
    generated_code = relationship("GeneratedCode", back_populates="project", uselist=False, cascade="all, delete-orphan")
    async_jobs = relationship("AsyncJob", back_populates="project", cascade="all, delete-orphan")
    webhooks = relationship("Webhook", back_populates="project", cascade="all, delete-orphan")


class AgentExecution(Base):
    """Track every agent execution - ENHANCED"""
    __tablename__ = "agent_executions"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), index=True, nullable=False)
    agent_name = Column(String, index=True)
    agent_type = Column(String)
    status = Column(String, default=AgentExecutionStatus.PENDING.value)
    input_data = Column(JSON)
    output_data = Column(JSON)
    error_message = Column(Text)
    execution_time_ms = Column(Integer)
    tokens_used = Column(Integer)
    cost_estimate_usd = Column(DECIMAL(10, 4), default=0)  # NEW: Cost tracking
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    completed_at = Column(DateTime)

    project = relationship("Project", back_populates="executions")

    __table_args__ = (
        Index('ix_agent_executions_project_agent', 'project_id', 'agent_name'),
    )


class BusinessNeeds(Base):
    """Agent 1: Discovery"""
    __tablename__ = "business_needs"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), unique=True, nullable=False)
    business_goal = Column(Text)
    current_problem = Column(Text)
    expected_outcome = Column(Text)
    stakeholders_involved = Column(JSON)
    urgency_level = Column(String)
    metric_baseline = Column(JSON)
    metric_target = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="business_needs")


class Requirements(Base):
    """Agent 2: Requirements"""
    __tablename__ = "requirements"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), unique=True, nullable=False)
    functional_requirements = Column(JSON)
    non_functional_requirements = Column(JSON)
    identified_risks = Column(JSON)
    assumptions = Column(JSON)
    estimated_complexity = Column(String)
    estimated_effort_weeks = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="requirements")


class RequirementsReview(Base):
    """Agent 3: Requirements Reviewer"""
    __tablename__ = "requirements_review"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), unique=True, nullable=False)
    review_status = Column(String)
    feedback = Column(JSON)
    missing_requirements = Column(JSON)
    scope_issues = Column(JSON)
    approved_requirements = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="requirements_review")


class SolutionPlan(Base):
    """Agent 4: Solution Architect"""
    __tablename__ = "solution_plan"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), unique=True, nullable=False)
    technology_stack = Column(JSON)
    architecture_decisions = Column(JSON)
    architecture_diagram = Column(Text)
    integration_points = Column(JSON)
    scalability_notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="solution_plan")


class RiskAssessment(Base):
    """Agent 5: Risk Manager"""
    __tablename__ = "risk_assessment"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), unique=True, nullable=False)
    identified_risks = Column(JSON)
    mitigation_strategies = Column(JSON)
    critical_path_items = Column(JSON)
    dependency_warnings = Column(JSON)
    contingency_plans = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="risk_assessment")


class Roadmap(Base):
    """Agent 6: Roadmap Engineer"""
    __tablename__ = "roadmap"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), unique=True, nullable=False)
    weekly_plan = Column(JSON)
    team_composition = Column(JSON)
    resource_requirements = Column(JSON)
    success_metrics = Column(JSON)
    go_live_checklist = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="roadmap")


# ============================================================================
# NEW ENTERPRISE TABLES
# ============================================================================

class Feasibility(Base):
    """Agent 7: Feasibility Analyzer - NEW"""
    __tablename__ = "feasibility"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), unique=True, nullable=False)

    # Feasibility assessment
    can_build = Column(Boolean)  # Is it technically possible?
    feasibility_score = Column(Float)  # 0-100

    # Constraints & blockers
    technical_blockers = Column(JSON)  # What can't be done
    missing_expertise = Column(JSON)  # Skills needed
    external_dependencies = Column(JSON)  # Third-party requirements

    # Timeline reality check
    realistic_timeline_weeks = Column(Float)
    timeline_risk_factors = Column(JSON)

    # Resource requirements
    required_team_size = Column(Integer)
    infrastructure_constraints = Column(JSON)

    # Recommendation
    recommendation = Column(String)  # build, redesign, reconsider
    reasoning = Column(Text)

    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="feasibility")


class CostAnalysis(Base):
    """Agent 8: Cost Optimizer - NEW"""
    __tablename__ = "cost_analysis"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), unique=True, nullable=False)

    # Development costs
    development_cost_usd = Column(DECIMAL(12, 2))  # Total dev cost
    cost_breakdown = Column(JSON)  # {frontend: $X, backend: $Y, devops: $Z}
    team_cost_monthly = Column(DECIMAL(12, 2))

    # Infrastructure costs (first year)
    infrastructure_cost_yearly = Column(DECIMAL(12, 2))
    infrastructure_breakdown = Column(JSON)  # {compute: $X, storage: $Y, db: $Z}

    # Optimization opportunities
    cost_reduction_opportunities = Column(JSON)  # Ways to save money
    estimated_savings = Column(DECIMAL(12, 2))

    # Pricing tiers
    aws_estimate = Column(JSON)  # AWS cost estimate
    gcp_estimate = Column(JSON)  # GCP cost estimate
    azure_estimate = Column(JSON)  # Azure cost estimate

    # ROI calculation
    estimated_roi_months = Column(Float)  # Break-even timeline
    roi_calculation = Column(Text)

    total_tco_usd = Column(DECIMAL(12, 2))  # Total cost of ownership

    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="cost_analysis")


class SecurityAudit(Base):
    """Agent 9: Security Auditor - NEW"""
    __tablename__ = "security_audit"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), unique=True, nullable=False)

    # OWASP top 10 assessment
    owasp_findings = Column(JSON)  # {issue: severity, remediation: ...}

    # Security threats
    identified_threats = Column(JSON)  # List of security threats
    threat_severity = Column(JSON)  # Severity levels (critical/high/medium/low)

    # Compliance requirements
    compliance_requirements = Column(JSON)  # GDPR, HIPAA, PCI-DSS, etc
    compliance_gaps = Column(JSON)  # What's missing

    # Encryption & data protection
    encryption_recommendations = Column(JSON)
    data_protection_measures = Column(JSON)

    # Authentication & authorization
    auth_recommendations = Column(JSON)
    rbac_design = Column(JSON)

    # Security score (0-100)
    overall_security_score = Column(Float)
    current_vulnerability_score = Column(Float)

    # Remediation plan
    remediation_steps = Column(JSON)  # Priority ordered
    remediation_effort_days = Column(Float)

    # Third-party risks
    third_party_risks = Column(JSON)
    vendor_assessment = Column(JSON)

    security_level = Column(String)  # critical, high, medium, low, info

    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="security_audit")


class GeneratedReport(Base):
    """Generated PDF/document reports - NEW"""
    __tablename__ = "generated_report"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), unique=True, nullable=False)

    # Report metadata
    report_type = Column(String)  # proposal, technical, executive, full
    file_path = Column(String)  # Path to generated PDF
    file_size_bytes = Column(Integer)

    # Report content sections
    executive_summary = Column(Text)
    technical_summary = Column(Text)
    cost_summary = Column(Text)
    timeline_summary = Column(Text)
    security_summary = Column(Text)

    # Full report content (could be large)
    report_content_json = Column(JSON)

    generated_at = Column(DateTime, default=datetime.utcnow)


    project = relationship("Project", back_populates="generated_report")


class GeneratedCode(Base):
    """Generated starter code/boilerplate - NEW"""
    __tablename__ = "generated_code"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), unique=True, nullable=False)

    # Code generation metadata
    frameworks_used = Column(JSON)  # [React, FastAPI, PostgreSQL, etc]

    # Generated code repositories
    frontend_repo_url = Column(String, nullable=True)
    backend_repo_url = Column(String, nullable=True)
    devops_repo_url = Column(String, nullable=True)

    # Generated files
    generated_files = Column(JSON)  # List of files generated
    file_paths = Column(JSON)  # {type: path, ...}

    # Installation instructions
    setup_instructions = Column(Text)
    environment_config = Column(JSON)

    # Quality metrics
    code_quality_score = Column(Float)  # 0-100
    test_coverage = Column(Float)  # 0-100
    documentation_coverage = Column(Float)  # 0-100

    generated_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="generated_code")


class AsyncJob(Base):
    """Track async job processing - NEW"""
    __tablename__ = "async_jobs"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), index=True, nullable=False)

    job_type = Column(String)  # pdf_generation, code_generation, report_generation, pipeline_execution
    job_name = Column(String)
    status = Column(String, default=JobStatus.PENDING.value)

    # Celery task info
    task_id = Column(String, nullable=True)

    # Progress tracking
    progress_percent = Column(Integer, default=0)
    current_step = Column(String, nullable=True)

    # Pipeline execution tracking (for agent pipeline jobs)
    pipeline_data = Column(JSON, nullable=True)  # Array of completed agent records with outputs
    last_updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Result
    result_data = Column(JSON, nullable=True)
    result_file_path = Column(String, nullable=True)

    error_message = Column(Text, nullable=True)

    # Timing
    queued_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    project = relationship("Project", back_populates="async_jobs")


class Webhook(Base):
    """Webhook subscriptions for real-time notifications - NEW"""
    __tablename__ = "webhooks"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), index=True, nullable=False)

    # Webhook configuration
    url = Column(String)
    event_type = Column(String)  # agent_complete, job_complete, project_complete

    # Status
    status = Column(String, default=WebhookStatus.ACTIVE.value)
    is_active = Column(Boolean, default=True)

    # Delivery attempts
    last_delivered_at = Column(DateTime, nullable=True)
    delivery_attempts = Column(Integer, default=0)
    last_error = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="webhooks")


# ============================================================================
# INITIALIZATION
# ============================================================================

def init_db():
    """Initialize all database tables"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """FastAPI dependency to get DB session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
