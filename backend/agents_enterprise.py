"""

FDE Copilot: Enterprise Extension - 3 New Agents
Agent 7: Feasibility Analyzer
Agent 8: Cost Optimizer
Agent 9: Security Auditor
"""

import json
import uuid
import os
from typing import Dict, Any
from dotenv import load_dotenv
from vertexai.generative_models import GenerativeModel
from database_enterprise import SessionLocal, Feasibility, CostAnalysis, SecurityAudit

load_dotenv()


class FeasibilityAnalyzerAgent:
    """Agent 7: Analyze feasibility, blockers, and realistic timelines"""

    def __init__(self):
        self.name = "Feasibility Analyzer"
        self.agent_type = "FEASIBILITY"
        self._model = None

    @property
    def model(self):
        if self._model is None:
            # Initialize only when needed
            import vertexai
            from dotenv import load_dotenv
            load_dotenv()
            vertexai.init(
                project=os.getenv('GOOGLE_CLOUD_PROJECT'),
                location=os.getenv('GOOGLE_CLOUD_LOCATION')
            )
            self._model = GenerativeModel("gemini-2.5-flash")
        return self._model

    def execute(self, project_id: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze feasibility of solution"""
        print(f"\n▶️  AGENT 7: Feasibility Analyzer")
        print("   Analyzing technical feasibility, blockers, realistic timeline...")

        db = SessionLocal()
        requirements = json.dumps(input_data.get("requirements", {}))
        solution = json.dumps(input_data.get("solution", {}))
        business_needs = json.dumps(input_data.get("business_needs", {}))

        prompt = f"""
        You are a feasibility analyst. Analyze if this solution is actually buildable.
        Be REALISTIC - not everything is possible. Return ONLY valid JSON.

        Format:
        {{
            "can_build": true/false,
            "feasibility_score": 0-100,
            "technical_blockers": ["blocker 1 with reason", "blocker 2", ...],
            "missing_expertise": ["skill 1", "skill 2", ...],
            "external_dependencies": ["service 1 we depend on", "API 2", ...],
            "realistic_timeline_weeks": 8.5,
            "timeline_risk_factors": ["factor 1", "factor 2"],
            "required_team_size": 6,
            "infrastructure_constraints": ["constraint 1", "constraint 2"],
            "recommendation": "build/redesign/reconsider",
            "reasoning": "detailed explanation of recommendation"
        }}

        Business Needs: {business_needs}
        Requirements: {requirements}
        Solution: {solution}
        """

        response = self.model.generate_content(prompt)
        result = self._parse_json(response)

        # Save to database
        feasibility = Feasibility(
            id=str(uuid.uuid4()),
            project_id=project_id,
            can_build=result.get("can_build", True),
            feasibility_score=result.get("feasibility_score", 75),
            technical_blockers=result.get("technical_blockers", []),
            missing_expertise=result.get("missing_expertise", []),
            external_dependencies=result.get("external_dependencies", []),
            realistic_timeline_weeks=result.get("realistic_timeline_weeks", 8),
            timeline_risk_factors=result.get("timeline_risk_factors", []),
            required_team_size=result.get("required_team_size", 5),
            infrastructure_constraints=result.get("infrastructure_constraints", []),
            recommendation=result.get("recommendation", "build"),
            reasoning=result.get("reasoning", "")
        )
        db.add(feasibility)
        db.commit()
        db.close()

        print(f"   ✅ Feasibility Score: {result.get('feasibility_score')}%")
        print(f"   ✅ Recommendation: {result.get('recommendation').upper()}")

        return result

    @staticmethod
    def _parse_json(response_or_text) -> Dict[str, Any]:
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


class CostOptimizerAgent:
    """Agent 8: Calculate costs, cloud pricing, ROI analysis"""

    def __init__(self):
        self.name = "Cost Optimizer"
        self.agent_type = "COST_OPTIMIZER"
        self._model = None

    @property
    def model(self):
        if self._model is None:
            import vertexai
            from dotenv import load_dotenv
            load_dotenv()
            vertexai.init(
                project=os.getenv('GOOGLE_CLOUD_PROJECT'),
                location=os.getenv('GOOGLE_CLOUD_LOCATION')
            )
            self._model = GenerativeModel("gemini-2.5-flash")
        return self._model

    def execute(self, project_id: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze costs and ROI"""
        print(f"\n▶️  AGENT 8: Cost Optimizer")
        print("   Calculating development costs, cloud pricing, ROI...")

        db = SessionLocal()
        requirements = json.dumps(input_data.get("requirements", {}))
        solution = json.dumps(input_data.get("solution", {}))
        roadmap = json.dumps(input_data.get("roadmap", {}))
        feasibility = json.dumps(input_data.get("feasibility", {}))

        prompt = f"""
        You are a cost analyst. Calculate realistic costs for this project.
        Use REAL 2024/2025 pricing. Be specific. Return ONLY valid JSON.

        Format:
        {{
            "development_cost_usd": 450000,
            "cost_breakdown": {{
                "frontend_development": 120000,
                "backend_development": 150000,
                "devops_infrastructure": 80000,
                "testing_qa": 60000,
                "project_management": 40000
            }},
            "team_cost_monthly": 45000,
            "infrastructure_cost_yearly": 180000,
            "infrastructure_breakdown": {{
                "compute_instances": 80000,
                "database": 45000,
                "storage": 25000,
                "networking": 15000,
                "monitoring": 15000
            }},
            "cost_reduction_opportunities": [
                "Use reserved instances to save 30%",
                "Implement caching to reduce DB queries",
                "Use serverless for spiky workloads"
            ],
            "estimated_savings": 50000,
            "aws_estimate": {{
                "first_month": 5500,
                "monthly_recurring": 4800,
                "yearly": 62000
            }},
            "gcp_estimate": {{
                "first_month": 5200,
                "monthly_recurring": 4600,
                "yearly": 58000
            }},
            "azure_estimate": {{
                "first_month": 5400,
                "monthly_recurring": 4700,
                "yearly": 60000
            }},
            "estimated_roi_months": 18,
            "roi_calculation": "Development cost $450k + yearly ops $180k = $630k over 2 years. Revenue impact: $50k/month savings = $600k/year = 95% ROI",
            "total_tco_usd": 1080000
        }}

        Requirements: {requirements}
        Solution: {solution}
        Roadmap: {roadmap}
        Feasibility: {feasibility}
        """

        response = self.model.generate_content(prompt)
        result = self._parse_json(response)

        # Save to database
        cost = CostAnalysis(
            id=str(uuid.uuid4()),
            project_id=project_id,
            development_cost_usd=float(result.get("development_cost_usd", 450000)),
            cost_breakdown=result.get("cost_breakdown", {}),
            team_cost_monthly=float(result.get("team_cost_monthly", 45000)),
            infrastructure_cost_yearly=float(result.get("infrastructure_cost_yearly", 180000)),
            infrastructure_breakdown=result.get("infrastructure_breakdown", {}),
            cost_reduction_opportunities=result.get("cost_reduction_opportunities", []),
            estimated_savings=float(result.get("estimated_savings", 50000)),
            aws_estimate=result.get("aws_estimate", {}),
            gcp_estimate=result.get("gcp_estimate", {}),
            azure_estimate=result.get("azure_estimate", {}),
            estimated_roi_months=float(result.get("estimated_roi_months", 18)),
            roi_calculation=result.get("roi_calculation", ""),
            total_tco_usd=float(result.get("total_tco_usd", 1080000))
        )
        db.add(cost)
        db.commit()
        db.close()

        dev_cost = result.get("development_cost_usd", 450000)
        roi_months = result.get("estimated_roi_months", 18)
        print(f"   ✅ Development Cost: ${dev_cost:,.0f}")
        print(f"   ✅ ROI Timeline: {roi_months} months")
        print(f"   ✅ Total 2-year Cost: ${result.get('total_tco_usd', 1080000):,.0f}")

        return result

    @staticmethod
    def _parse_json(response_or_text) -> Dict[str, Any]:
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


class SecurityAuditorAgent:
    """Agent 9: Security analysis, OWASP, compliance, threat modeling"""

    def __init__(self):
        self.name = "Security Auditor"
        self.agent_type = "SECURITY_AUDITOR"
        self._model = None

    @property
    def model(self):
        if self._model is None:
            import vertexai
            from dotenv import load_dotenv
            load_dotenv()
            vertexai.init(
                project=os.getenv('GOOGLE_CLOUD_PROJECT'),
                location=os.getenv('GOOGLE_CLOUD_LOCATION')
            )
            self._model = GenerativeModel("gemini-2.5-flash")
        return self._model

    def execute(self, project_id: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Perform security audit"""
        print(f"\n▶️  AGENT 9: Security Auditor")
        print("   Performing OWASP analysis, threat modeling, compliance check...")

        db = SessionLocal()
        requirements = json.dumps(input_data.get("requirements", {}))
        solution = json.dumps(input_data.get("solution", {}))
        business_needs = json.dumps(input_data.get("business_needs", {}))

        prompt = f"""
        You are a security expert. Perform a comprehensive security audit.
        Be THOROUGH - identify real vulnerabilities. Return ONLY valid JSON.

        Format:
        {{
            "owasp_findings": {{
                "A01_Injection": {{"severity": "high", "remediation": "Use parameterized queries"}},
                "A02_Broken_Auth": {{"severity": "critical", "remediation": "Implement OAuth 2.0"}}
            }},
            "identified_threats": ["threat 1", "threat 2", ...],
            "threat_severity": {{"threat_1": "critical", "threat_2": "high"}},
            "compliance_requirements": ["GDPR", "HIPAA", "PCI-DSS"],
            "compliance_gaps": ["No data encryption at rest", "No audit logging"],
            "encryption_recommendations": ["TLS 1.3 for transport", "AES-256 for storage", "TDE for database"],
            "data_protection_measures": ["PII encryption", "Data masking", "Tokenization"],
            "auth_recommendations": ["MFA required", "OAuth 2.0 / OpenID Connect", "Session timeout 30 min"],
            "rbac_design": {{"admin": ["all"], "user": ["read", "write_own"], "guest": ["read_public"]}},
            "overall_security_score": 72,
            "current_vulnerability_score": 6.5,
            "remediation_steps": [
                {{"priority": 1, "item": "Implement encryption at rest", "effort_days": 5}},
                {{"priority": 2, "item": "Add MFA", "effort_days": 3}}
            ],
            "remediation_effort_days": 30,
            "third_party_risks": ["Stripe payment dependency", "AWS infrastructure"],
            "vendor_assessment": {{"Stripe": "SOC2 compliant", "AWS": "FedRAMP certified"}},
            "security_level": "high"
        }}

        Business Needs: {business_needs}
        Requirements: {requirements}
        Solution: {solution}
        """

        response = self.model.generate_content(prompt)
        result = self._parse_json(response)

        # Determine security level
        score = result.get("overall_security_score", 50)
        if score >= 85:
            security_level = "high"
        elif score >= 70:
            security_level = "medium"
        elif score >= 50:
            security_level = "low"
        else:
            security_level = "critical"

        # Save to database
        security = SecurityAudit(
            id=str(uuid.uuid4()),
            project_id=project_id,
            owasp_findings=result.get("owasp_findings", {}),
            identified_threats=result.get("identified_threats", []),
            threat_severity=result.get("threat_severity", {}),
            compliance_requirements=result.get("compliance_requirements", []),
            compliance_gaps=result.get("compliance_gaps", []),
            encryption_recommendations=result.get("encryption_recommendations", []),
            data_protection_measures=result.get("data_protection_measures", []),
            auth_recommendations=result.get("auth_recommendations", []),
            rbac_design=result.get("rbac_design", {}),
            overall_security_score=float(result.get("overall_security_score", 70)),
            current_vulnerability_score=float(result.get("current_vulnerability_score", 5.0)),
            remediation_steps=result.get("remediation_steps", []),
            remediation_effort_days=float(result.get("remediation_effort_days", 30)),
            third_party_risks=result.get("third_party_risks", []),
            vendor_assessment=result.get("vendor_assessment", {}),
            security_level=security_level
        )
        db.add(security)
        db.commit()
        db.close()

        score = result.get("overall_security_score", 70)
        print(f"   ✅ Security Score: {score}/100")
        print(f"   ✅ Compliance: {', '.join(result.get('compliance_requirements', []))}")
        print(f"   ✅ Remediation Effort: {result.get('remediation_effort_days', 30)} days")

        return result

    @staticmethod
    def _parse_json(response_or_text) -> Dict[str, Any]:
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


# Extended Orchestrator
class EnterpriseOrchestrator:
    """Orchestrate all 9 agents (6 original + 3 new)"""

    def __init__(self):
        self.feasibility = FeasibilityAnalyzerAgent()
        self.cost = CostOptimizerAgent()
        self.security = SecurityAuditorAgent()

    def execute_agents_7_to_9(self, project_id: str, pipeline_outputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the 3 new agents (7, 8, 9)
        Requires outputs from agents 1-6
        """

        print("\n" + "=" * 80)
        print("🚀 ENTERPRISE EXTENSION: Agents 7-9")
        print("=" * 80)

        # Prepare inputs for new agents
        business_needs_output = pipeline_outputs.get("agent_1", {})
        requirements_output = pipeline_outputs.get("agent_2", {})
        solution_output = pipeline_outputs.get("agent_4", {})
        roadmap_output = pipeline_outputs.get("agent_6", {})

        # AGENT 7: Feasibility
        print("\n" + "=" * 80)
        print("STAGE 7: Feasibility Analyzer")
        print("=" * 80)
        feasibility_output = self.feasibility.execute(
            project_id,
            {
                "business_needs": business_needs_output,
                "requirements": requirements_output,
                "solution": solution_output
            }
        )

        # AGENT 8: Cost Optimizer
        print("\n" + "=" * 80)
        print("STAGE 8: Cost Optimizer")
        print("=" * 80)
        cost_output = self.cost.execute(
            project_id,
            {
                "requirements": requirements_output,
                "solution": solution_output,
                "roadmap": roadmap_output,
                "feasibility": feasibility_output
            }
        )

        # AGENT 9: Security Auditor
        print("\n" + "=" * 80)
        print("STAGE 9: Security Auditor")
        print("=" * 80)
        security_output = self.security.execute(
            project_id,
            {
                "business_needs": business_needs_output,
                "requirements": requirements_output,
                "solution": solution_output
            }
        )

        print("\n" + "=" * 80)
        print("✅ ALL 9 AGENTS COMPLETE!")
        print("=" * 80)

        return {
            "agent_7": feasibility_output,
            "agent_8": cost_output,
            "agent_9": security_output
        }
