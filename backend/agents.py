"""
FDE Copilot: 6-Agent System
Each agent is responsible for one stage of the solution engineering pipeline
"""

import json
import time
import uuid
import os
from datetime import datetime
from typing import Dict, Any, List
from vertexai.generative_models import GenerativeModel
from dotenv import load_dotenv
from database import (
    SessionLocal, AgentExecution, BusinessNeeds, Requirements, RequirementsReview,
    SolutionPlan, RiskAssessment, Roadmap, Project, ProjectStatus, AgentExecutionStatus
)

load_dotenv()


class BaseAgent:
    """Base class for all agents"""

    def __init__(self, name: str, agent_type: str):
        self.name = name
        self.agent_type = agent_type
        self._model = None
        self.execution_id = str(uuid.uuid4())

    @property
    def model(self):
        if self._model is None:
            import vertexai
            vertexai.init(
                project=os.getenv('GOOGLE_CLOUD_PROJECT'),
                location=os.getenv('GOOGLE_CLOUD_LOCATION')
            )
            self._model = GenerativeModel("gemini-2.5-flash")
        return self._model

    def execute(self, project_id: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute agent and track execution in database
        """
        start_time = time.time()
        db = SessionLocal()

        try:
            # Create execution record
            execution = AgentExecution(
                id=self.execution_id,
                project_id=project_id,
                agent_name=self.name,
                agent_type=self.agent_type,
                status=AgentExecutionStatus.RUNNING.value,
                input_data=input_data
            )
            db.add(execution)
            db.commit()

            # Run agent logic
            output_data = self._run(project_id, input_data, db)

            # Update execution record
            execution.status = AgentExecutionStatus.SUCCESS.value
            execution.output_data = output_data
            execution.execution_time_ms = int((time.time() - start_time) * 1000)
            db.commit()

            return output_data

        except Exception as e:
            execution.status = AgentExecutionStatus.FAILED.value
            execution.error_message = str(e)
            execution.execution_time_ms = int((time.time() - start_time) * 1000)
            db.commit()
            raise e
        finally:
            db.close()

    def _run(self, project_id: str, input_data: Dict[str, Any], db: Any) -> Dict[str, Any]:
        """Override in subclass"""
        raise NotImplementedError

    def _parse_json(self, response_or_text) -> Dict[str, Any]:
        """Parse JSON from response (handles both text and Vertex AI response objects)"""
        # Handle Vertex AI response object with multiple parts
        if hasattr(response_or_text, 'candidates'):
            # Extract text from all parts of the response
            text_parts = []
            for candidate in response_or_text.candidates:
                for part in candidate.content.parts:
                    if hasattr(part, 'text'):
                        text_parts.append(part.text)
            text = ''.join(text_parts)
        else:
            # Handle plain text string
            text = response_or_text

        text = text.strip()
        if text.startswith("```json"):
            text = text[7:-3].strip()
        elif text.startswith("```"):
            text = text[3:-3].strip()
        return json.loads(text)


# ============================================================================
# AGENT 1: DISCOVERY AGENT
# ============================================================================

class DiscoveryAgent(BaseAgent):
    """Extract business needs from raw transcript"""

    def __init__(self):
        super().__init__("Discovery Agent", "DISCOVERY")

    def _run(self, project_id: str, input_data: Dict[str, Any], db: Any) -> Dict[str, Any]:
        print(f"\n[AGENT 1] Discovery Agent - Starting...")
        print(f"          Extracting business needs from transcript...")

        transcript = input_data.get("transcript", "")

        prompt = f"""
        Analyze this client transcript and extract business needs in JSON format.
        Return ONLY valid JSON with no additional text.

        Format:
        {{
            "business_goal": "high-level objective",
            "current_problem": "specific pain point or bottleneck",
            "expected_outcome": "measurable result or success metric",
            "stakeholders_involved": ["list of roles mentioned"],
            "urgency_level": "high/medium/low",
            "metric_baseline": {{"metric_name": "value"}},
            "metric_target": {{"metric_name": "target_value"}}
        }}

        Transcript:
        {transcript}
        """

        try:
            response = self.model.generate_content(prompt)
            result = self._parse_json(response)
            print(f"[AGENT 1] Calling Vertex AI... OK")

            # Save to database
            business_needs = BusinessNeeds(
                id=str(uuid.uuid4()),
                project_id=project_id,
                business_goal=result.get("business_goal"),
                current_problem=result.get("current_problem"),
                expected_outcome=result.get("expected_outcome"),
                stakeholders_involved=result.get("stakeholders_involved", []),
                urgency_level=result.get("urgency_level"),
                metric_baseline=result.get("metric_baseline", {}),
                metric_target=result.get("metric_target", {})
            )
            db.add(business_needs)

            # Update project status
            project = db.query(Project).filter(Project.id == project_id).first()
            project.status = ProjectStatus.DISCOVERY_COMPLETE.value
            db.commit()

            print(f"[AGENT 1] Saved to database... OK")
            print(f"[AGENT 1] Discovery Agent - COMPLETED \n")

            return result
        except Exception as e:
            print(f"[AGENT 1] ERROR: {type(e).__name__}: {str(e)[:100]}")
            print(f"[AGENT 1] Discovery Agent - FAILED \n")
            raise


# ============================================================================
# AGENT 2: REQUIREMENTS AGENT
# ============================================================================

class RequirementsAgent(BaseAgent):
    """Generate technical requirements from business needs"""

    def __init__(self):
        super().__init__("Requirements Agent", "REQUIREMENTS")

    def _run(self, project_id: str, input_data: Dict[str, Any], db: Any) -> Dict[str, Any]:
        print(f"\n[AGENT 2] Requirements Agent - Starting...")
        print(f"          Generating technical specifications...")

        business_needs_json = json.dumps(input_data.get("business_needs", {}))

        prompt = f"""
        You are a Technical Product Manager. Convert these business needs into
        concrete engineering requirements. Return ONLY valid JSON.

        Format:
        {{
            "functional_requirements": ["requirement 1", "requirement 2", ...],
            "non_functional_requirements": ["SLA 1", "security requirement 1", ...],
            "identified_risks": ["risk 1", "risk 2", ...],
            "assumptions": ["assumption 1", "assumption 2", ...],
            "estimated_complexity": "low/medium/high",
            "estimated_effort_weeks": 4.5
        }}

        Business Needs:
        {business_needs_json}
        """

        try:
            response = self.model.generate_content(prompt)
            result = self._parse_json(response)
            print(f"[AGENT 2] Calling Vertex AI... OK")

            # Save to database
            requirements = Requirements(
                id=str(uuid.uuid4()),
                project_id=project_id,
                functional_requirements=result.get("functional_requirements", []),
                non_functional_requirements=result.get("non_functional_requirements", []),
                identified_risks=result.get("identified_risks", []),
                assumptions=result.get("assumptions", []),
                estimated_complexity=result.get("estimated_complexity", "medium"),
                estimated_effort_weeks=result.get("estimated_effort_weeks", 4.0)
            )
            db.add(requirements)

            project = db.query(Project).filter(Project.id == project_id).first()
            project.status = ProjectStatus.REQUIREMENTS_COMPLETE.value
            db.commit()

            print(f"[AGENT 2] Saved to database... OK")
            print(f"[AGENT 2] Requirements Agent - COMPLETED [OK]\n")

            return result
        except Exception as e:
            print(f"[AGENT 2] ERROR: {type(e).__name__}: {str(e)[:100]}")
            print(f"[AGENT 2] Requirements Agent - FAILED\n")
            raise


# ============================================================================
# AGENT 3: REQUIREMENTS REVIEWER AGENT
# ============================================================================

class RequirementsReviewerAgent(BaseAgent):
    """QA/validate requirements for completeness and clarity"""

    def __init__(self):
        super().__init__("Requirements Reviewer", "REQUIREMENTS_REVIEWER")

    def _run(self, project_id: str, input_data: Dict[str, Any], db: Any) -> Dict[str, Any]:
        print(f"\n[AGENT 3] Requirements Reviewer - Starting...")
        print(f"          Validating requirements quality...")

        business_needs = json.dumps(input_data.get("business_needs", {}))
        requirements = json.dumps(input_data.get("requirements", {}))

        prompt = f"""
        Review these requirements for completeness, clarity, and alignment with business needs.
        Return ONLY valid JSON.

        Format:
        {{
            "review_status": "approved/needs_revision/rejected",
            "feedback": ["comment 1", "comment 2", ...],
            "missing_requirements": ["what's missing", ...],
            "scope_issues": ["concern 1", "concern 2", ...],
            "approved_requirements": {{"functional": [...], "non_functional": [...]}}
        }}

        Business Needs:
        {business_needs}

        Requirements:
        {requirements}
        """

        try:
            response = self.model.generate_content(prompt)
            result = self._parse_json(response)
            print(f"[AGENT 3] Calling Vertex AI... OK")

            # Save to database
            review = RequirementsReview(
                id=str(uuid.uuid4()),
                project_id=project_id,
                review_status=result.get("review_status"),
                feedback=result.get("feedback", []),
                missing_requirements=result.get("missing_requirements", []),
                scope_issues=result.get("scope_issues", []),
                approved_requirements=result.get("approved_requirements", {})
            )
            db.add(review)

            project = db.query(Project).filter(Project.id == project_id).first()
            project.status = ProjectStatus.REQUIREMENTS_COMPLETE.value
            db.commit()

            print(f"[AGENT 3] Saved to database... OK")
            print(f"[AGENT 3] Requirements Reviewer - COMPLETED [OK]\n")

            return result
        except Exception as e:
            print(f"[AGENT 3] ERROR: {type(e).__name__}: {str(e)[:100]}")
            print(f"[AGENT 3] Requirements Reviewer - FAILED\n")
            raise


# ============================================================================
# AGENT 4: SOLUTION ARCHITECT AGENT
# ============================================================================

class ArchitectAgent(BaseAgent):
    """Design technology stack and architecture"""

    def __init__(self):
        super().__init__("Solution Architect", "ARCHITECT")

    def _run(self, project_id: str, input_data: Dict[str, Any], db: Any) -> Dict[str, Any]:
        print(f"\n[AGENT 4] Solution Architect - Starting...")
        print(f"          Designing system architecture...")

        requirements = json.dumps(input_data.get("requirements", {}))

        prompt = f"""
        You are a Solutions Architect. Design a complete technical solution.
        Return ONLY valid JSON.

        Format:
        {{
            "technology_stack": {{
                "frontend": "specific choices with reasoning",
                "backend": "specific choices with reasoning",
                "database": "specific choices with reasoning",
                "ai_ml": "specific choices with reasoning",
                "infrastructure": "deployment platform and setup",
                "tools_and_services": ["list of tools"]
            }},
            "architecture_decisions": ["decision 1 with rationale", "decision 2", ...],
            "architecture_diagram": "ASCII diagram of system",
            "integration_points": ["system 1", "system 2", ...],
            "scalability_notes": "how to scale this system"
        }}

        Requirements:
        {requirements}
        """

        try:
            response = self.model.generate_content(prompt)
            result = self._parse_json(response)
            print(f"[AGENT 4] Calling Vertex AI... OK")

            # Save to database
            solution = SolutionPlan(
                id=str(uuid.uuid4()),
                project_id=project_id,
                technology_stack=result.get("technology_stack", {}),
                architecture_decisions=result.get("architecture_decisions", []),
                architecture_diagram=result.get("architecture_diagram", ""),
                integration_points=result.get("integration_points", []),
                scalability_notes=result.get("scalability_notes", "")
            )
            db.add(solution)

            project = db.query(Project).filter(Project.id == project_id).first()
            project.status = ProjectStatus.SOLUTION_COMPLETE.value
            db.commit()

            print(f"[AGENT 4] Saved to database... OK")
            print(f"[AGENT 4] Solution Architect - COMPLETED [OK]\n")

            return result
        except Exception as e:
            print(f"[AGENT 4] ERROR: {type(e).__name__}: {str(e)[:100]}")
            print(f"[AGENT 4] Solution Architect - FAILED\n")
            raise


# ============================================================================
# AGENT 5: RISK ASSESSMENT AGENT
# ============================================================================

class RiskAssessmentAgent(BaseAgent):
    """Deep risk analysis and mitigation planning"""

    def __init__(self):
        super().__init__("Risk Manager", "RISK_MANAGER")

    def _run(self, project_id: str, input_data: Dict[str, Any], db: Any) -> Dict[str, Any]:
        print(f"\n[AGENT 5] Risk Manager - Starting...")
        print(f"          Analyzing risks and mitigation strategies...")

        requirements = json.dumps(input_data.get("requirements", {}))
        solution = json.dumps(input_data.get("solution", {}))

        prompt = f"""
        Perform a comprehensive risk assessment for this solution.
        Return ONLY valid JSON.

        Format:
        {{
            "identified_risks": [
                {{"risk": "description", "severity": "high/medium/low", "probability": "high/medium/low"}}
            ],
            "mitigation_strategies": [
                {{"risk": "risk description", "mitigation": "how to handle"}}
            ],
            "critical_path_items": ["item 1", "item 2", ...],
            "dependency_warnings": ["dependency 1", "dependency 2", ...],
            "contingency_plans": [
                {{"scenario": "if this happens", "action": "do this"}}
            ]
        }}

        Requirements:
        {requirements}

        Solution:
        {solution}
        """

        try:
            response = self.model.generate_content(prompt)
            result = self._parse_json(response)
            print(f"[AGENT 5] Calling Vertex AI... OK")

            # Save to database
            risk = RiskAssessment(
                id=str(uuid.uuid4()),
                project_id=project_id,
                identified_risks=result.get("identified_risks", []),
                mitigation_strategies=result.get("mitigation_strategies", []),
                critical_path_items=result.get("critical_path_items", []),
                dependency_warnings=result.get("dependency_warnings", []),
                contingency_plans=result.get("contingency_plans", [])
        )
            db.add(risk)

            project = db.query(Project).filter(Project.id == project_id).first()
            project.status = ProjectStatus.RISK_ASSESSMENT_COMPLETE.value
            db.commit()

            print(f"[AGENT 5] Saved to database... OK")
            print(f"[AGENT 5] Risk Manager - COMPLETED [OK]\n")

            return result
        except Exception as e:
            print(f"[AGENT 5] ERROR: {type(e).__name__}: {str(e)[:100]}")
            print(f"[AGENT 5] Risk Manager - FAILED\n")
            raise


# ============================================================================
# AGENT 6: ROADMAP ENGINEER AGENT
# ============================================================================

class RoadmapAgent(BaseAgent):
    """Generate 4-week execution roadmap and timeline"""

    def __init__(self):
        super().__init__("Roadmap Engineer", "ROADMAP")

    def _run(self, project_id: str, input_data: Dict[str, Any], db: Any) -> Dict[str, Any]:
        print(f"\n[AGENT 6] Roadmap Engineer - Starting...")
        print(f"          Creating 4-week implementation timeline...")

        requirements = json.dumps(input_data.get("requirements", {}))
        solution = json.dumps(input_data.get("solution", {}))
        risks = json.dumps(input_data.get("risks", {}))

        prompt = f"""
        Create a detailed 4-week execution roadmap.
        Return ONLY valid JSON.

        Format:
        {{
            "weekly_plan": [
                {{
                    "week": 1,
                    "theme": "Foundation & Setup",
                    "deliverables": ["item 1", "item 2", ...],
                    "team_focus": "backend/frontend/devops",
                    "milestones": ["milestone 1"]
                }},
                {{"week": 2, ...}},
                {{"week": 3, ...}},
                {{"week": 4, ...}}
            ],
            "team_composition": {{
                "frontend_engineers": 2,
                "backend_engineers": 2,
                "ml_engineers": 1,
                "devops_engineers": 1
            }},
            "resource_requirements": {{
                "cloud_budget": "$5000/month",
                "licenses": ["tool 1", "tool 2"],
                "infrastructure": ["3x n2-standard-4 instances"]
            }},
            "success_metrics": [
                {{"metric": "user signup completion rate", "target": "90%"}}
            ],
            "go_live_checklist": ["item 1", "item 2", ...]
        }}

        Requirements:
        {requirements}

        Solution:
        {solution}

        Risks:
        {risks}
        """

        try:
            response = self.model.generate_content(prompt)
            result = self._parse_json(response)
            print(f"[AGENT 6] Calling Vertex AI... OK")

            # Save to database
            roadmap = Roadmap(
                id=str(uuid.uuid4()),
                project_id=project_id,
                weekly_plan=result.get("weekly_plan", []),
                team_composition=result.get("team_composition", {}),
                resource_requirements=result.get("resource_requirements", {}),
                success_metrics=result.get("success_metrics", []),
                go_live_checklist=result.get("go_live_checklist", [])
            )
            db.add(roadmap)

            project = db.query(Project).filter(Project.id == project_id).first()
            project.status = ProjectStatus.COMPLETE.value
            db.commit()

            print(f"[AGENT 6] Saved to database... OK")
            print(f"[AGENT 6] Roadmap Engineer - COMPLETED [OK]\n")

            return result
        except Exception as e:
            print(f"[AGENT 6] ERROR: {type(e).__name__}: {str(e)[:100]}")
            print(f"[AGENT 6] Roadmap Engineer - FAILED\n")
            raise


# ============================================================================
# ORCHESTRATOR
# ============================================================================

class AgentOrchestrator:
    """Orchestrate the 6-agent pipeline"""

    def __init__(self):
        self.discovery = DiscoveryAgent()
        self.requirements = RequirementsAgent()
        self.reviewer = RequirementsReviewerAgent()
        self.architect = ArchitectAgent()
        self.risk = RiskAssessmentAgent()
        self.roadmap = RoadmapAgent()

    def execute_full_pipeline(self, project_id: str, transcript: str, job_id: str = None, db = None) -> Dict[str, Any]:
        """
        Execute all 9 agents sequentially with optional job tracking:
        1. Discovery  Extract business needs
        2. Requirements  Generate tech specs
        3. Reviewer  QA requirements
        4. Architect  Design solution
        5. Risk Manager  Identify risks
        6. Roadmap  Generate timeline
        """

        print(f"\n[PIPELINE] Starting full pipeline for project: {project_id}\n")

        # Helper function to update job progress
        def update_job_progress(stage_num: int, agent_name: str, output: Dict = None, execution_time_ms: int = 0):
            if job_id and db:
                try:
                    from database_enterprise import AsyncJob
                    job = db.query(AsyncJob).filter(AsyncJob.id == job_id).first()
                    if job:
                        # Update progress
                        progress = int((stage_num / 9) * 100)
                        job.progress_percent = progress
                        job.current_step = f"Completed Agent {stage_num}: {agent_name}"

                        # Add to pipeline array
                        import json
                        if job.pipeline_data:
                            try:
                                pipeline = json.loads(job.pipeline_data) if isinstance(job.pipeline_data, str) else job.pipeline_data
                            except:
                                pipeline = []
                        else:
                            pipeline = []

                        pipeline.append({
                            "stage": stage_num,
                            "agent": agent_name,
                            "status": "completed",
                            "execution_time_ms": execution_time_ms,
                            "output": output or {}
                        })

                        job.pipeline_data = json.dumps(pipeline)
                        job.last_updated_at = datetime.utcnow()
                        db.commit()
                except Exception as e:
                    print(f"[JOB TRACKING] Error updating progress: {e}")

        # STAGE 1: DISCOVERY
        print("[STAGE] STAGE 1: Discovery Agent - Extracting business needs...")
        import time as time_module
        start_time = time_module.time()
        business_needs_output = self.discovery.execute(
            project_id,
            {"transcript": transcript}
        )
        execution_time = int((time_module.time() - start_time) * 1000)
        print(f"[OK] Business needs extracted\n")
        update_job_progress(1, "Discovery Agent", business_needs_output, execution_time)

        # STAGE 2: REQUIREMENTS
        print("[STAGE] STAGE 2: Requirements Agent - Generating technical specs...")
        start_time = time_module.time()
        requirements_output = self.requirements.execute(
            project_id,
            {"business_needs": business_needs_output}
        )
        execution_time = int((time_module.time() - start_time) * 1000)
        print(f"[OK] Requirements generated\n")
        update_job_progress(2, "Requirements Agent", requirements_output, execution_time)

        # STAGE 3: REQUIREMENTS REVIEWER
        print("[STAGE] STAGE 3: Requirements Reviewer - QA validation...")
        start_time = time_module.time()
        review_output = self.reviewer.execute(
            project_id,
            {
                "business_needs": business_needs_output,
                "requirements": requirements_output
            }
        )
        execution_time = int((time_module.time() - start_time) * 1000)
        print(f"[OK] Requirements reviewed\n")
        update_job_progress(3, "Requirements Reviewer", review_output, execution_time)

        # STAGE 4: ARCHITECT
        print("[STAGE] STAGE 4: Solution Architect - Designing architecture...")
        start_time = time_module.time()
        architect_output = self.architect.execute(
            project_id,
            {"requirements": requirements_output}
        )
        execution_time = int((time_module.time() - start_time) * 1000)
        print(f"[OK] Architecture designed\n")
        update_job_progress(4, "Solution Architect", architect_output, execution_time)

        # STAGE 5: RISK ASSESSMENT
        print("[STAGE] STAGE 5: Risk Manager - Risk assessment and mitigation...")
        start_time = time_module.time()
        risk_output = self.risk.execute(
            project_id,
            {
                "requirements": requirements_output,
                "solution": architect_output
            }
        )
        execution_time = int((time_module.time() - start_time) * 1000)
        print(f"[OK] Risk assessment complete\n")
        update_job_progress(5, "Risk Manager", risk_output, execution_time)

        # STAGE 6: ROADMAP
        print("[STAGE] STAGE 6: Roadmap Engineer - 4-week execution plan...")
        start_time = time_module.time()
        roadmap_output = self.roadmap.execute(
            project_id,
            {
                "requirements": requirements_output,
                "solution": architect_output,
                "risks": risk_output
            }
        )
        execution_time = int((time_module.time() - start_time) * 1000)
        print(f"[OK] Roadmap generated\n")
        update_job_progress(6, "Roadmap Engineer", roadmap_output, execution_time)

        # STAGE 7-9: ENTERPRISE AGENTS
        print("[STAGE] EXECUTING ENTERPRISE AGENTS (7-9)...\n")
        feasibility_output = {}
        cost_output = {}
        security_output = {}

        try:
            from agents_enterprise import EnterpriseOrchestrator
            enterprise_orch = EnterpriseOrchestrator()

            # Track enterprise agent execution
            start_time = time_module.time()
            enterprise_outputs = enterprise_orch.execute_agents_7_to_9(
                project_id,
                {
                    "agent_1": business_needs_output,
                    "agent_2": requirements_output,
                    "agent_4": architect_output,
                    "agent_6": roadmap_output
                }
            )

            feasibility_output = enterprise_outputs.get("agent_7", {})
            cost_output = enterprise_outputs.get("agent_8", {})
            security_output = enterprise_outputs.get("agent_9", {})

            # Update progress for enterprise agents
            execution_time = int((time_module.time() - start_time) * 1000)
            update_job_progress(7, "Feasibility Analyzer", feasibility_output, execution_time // 3)
            update_job_progress(8, "Cost Optimizer", cost_output, execution_time // 3)
            update_job_progress(9, "Security Auditor", security_output, execution_time // 3)

        except Exception as e:
            print(f"[ERROR] Enterprise agents failed: {str(e)[:100]}")

        return {
            "project_id": project_id,
            "status": "complete",
            "pipeline": [
                {"stage": 1, "agent": "Discovery", "output": business_needs_output},
                {"stage": 2, "agent": "Requirements", "output": requirements_output},
                {"stage": 3, "agent": "Reviewer", "output": review_output},
                {"stage": 4, "agent": "Architect", "output": architect_output},
                {"stage": 5, "agent": "Risk Manager", "output": risk_output},
                {"stage": 6, "agent": "Roadmap", "output": roadmap_output},
                {"stage": 7, "agent": "Feasibility Analyzer", "output": feasibility_output},
                {"stage": 8, "agent": "Cost Optimizer", "output": cost_output},
                {"stage": 9, "agent": "Security Auditor", "output": security_output},
            ]
        }

    def _parse_json(self, text: str) -> Dict[str, Any]:
        """Parse JSON from LLM response"""
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:-3].strip()
        elif text.startswith("```"):
            text = text[3:-3].strip()
        return json.loads(text)
