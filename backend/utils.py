"""
FDE Copilot Enterprise Utilities
PDF generation, code generation, file processing, webhooks
"""

import json
import os
from typing import Dict, Any, List
from datetime import datetime
from io import BytesIO

try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
    from reportlab.lib import colors
except ImportError:
    print("⚠️  reportlab not installed (needed for PDF generation)")

try:
    import PyPDF2
except ImportError:
    print("⚠️  PyPDF2 not installed (needed for PDF parsing)")

import httpx


# ============================================================================
# DOCUMENT PROCESSING
# ============================================================================

class DocumentProcessor:
    """Handle file uploads and parsing"""

    @staticmethod
    def parse_pdf(file_path: str) -> str:
        """Extract text from PDF"""
        try:
            text = ""
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text += page.extract_text() + "\n"
            return text
        except Exception as e:
            raise Exception(f"Failed to parse PDF: {str(e)}")

    @staticmethod
    def parse_text_file(file_path: str) -> str:
        """Extract text from TXT"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            raise Exception(f"Failed to parse TXT: {str(e)}")

    @staticmethod
    def parse_document(file_path: str, file_type: str) -> str:
        """Universal document parser"""
        if file_type.lower() == 'pdf':
            return DocumentProcessor.parse_pdf(file_path)
        elif file_type.lower() in ['txt', 'text']:
            return DocumentProcessor.parse_text_file(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")


# ============================================================================
# PDF REPORT GENERATION
# ============================================================================

class ReportGenerator:
    """Generate professional PDF reports"""

    @staticmethod
    def generate_proposal_report(
        project_id: str,
        business_needs: Dict,
        requirements: Dict,
        solution: Dict,
        cost_analysis: Dict,
        roadmap: Dict,
        feasibility: Dict,
        security: Dict,
        output_path: str
    ) -> str:
        """Generate complete proposal PDF"""

        doc = SimpleDocTemplate(output_path, pagesize=letter)
        elements = []
        styles = getSampleStyleSheet()

        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#003366'),
            spaceAfter=30,
            alignment=1
        )

        elements.append(Paragraph(f"Implementation Proposal", title_style))
        elements.append(Paragraph(f"Project ID: {project_id}", styles['Normal']))
        elements.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
        elements.append(Spacer(1, 0.5*inch))

        # Executive Summary
        elements.append(Paragraph("Executive Summary", styles['Heading2']))
        elements.append(Paragraph(business_needs.get('business_goal', 'N/A'), styles['Normal']))
        elements.append(Paragraph(f"<b>Problem:</b> {business_needs.get('current_problem', 'N/A')}", styles['Normal']))
        elements.append(Paragraph(f"<b>Expected Outcome:</b> {business_needs.get('expected_outcome', 'N/A')}", styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))

        # Solution Overview
        elements.append(Paragraph("Solution Overview", styles['Heading2']))
        stack = solution.get('technology_stack', {})
        elements.append(Paragraph(f"<b>Frontend:</b> {stack.get('frontend', 'TBD')}", styles['Normal']))
        elements.append(Paragraph(f"<b>Backend:</b> {stack.get('backend', 'TBD')}", styles['Normal']))
        elements.append(Paragraph(f"<b>Database:</b> {stack.get('database', 'TBD')}", styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))

        # Cost Summary
        elements.append(Paragraph("Investment Summary", styles['Heading2']))
        dev_cost = cost_analysis.get('development_cost_usd', 0)
        infra_cost = cost_analysis.get('infrastructure_cost_yearly', 0)
        total = cost_analysis.get('total_tco_usd', 0)
        elements.append(Paragraph(f"<b>Development Cost:</b> ${dev_cost:,.0f}", styles['Normal']))
        elements.append(Paragraph(f"<b>Yearly Infrastructure:</b> ${infra_cost:,.0f}", styles['Normal']))
        elements.append(Paragraph(f"<b>Total 2-Year Cost:</b> ${total:,.0f}", styles['Normal']))
        roi_months = cost_analysis.get('estimated_roi_months', 0)
        elements.append(Paragraph(f"<b>ROI Timeline:</b> {roi_months} months", styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))

        # Timeline
        elements.append(Paragraph("Implementation Timeline", styles['Heading2']))
        team_size = roadmap.get('team_composition', {})
        total_team = sum(team_size.values()) if team_size else 0
        elements.append(Paragraph(f"<b>Duration:</b> 4 weeks", styles['Normal']))
        elements.append(Paragraph(f"<b>Team Size:</b> {total_team} engineers", styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))

        # Security & Compliance
        elements.append(Paragraph("Security & Compliance", styles['Heading2']))
        sec_score = security.get('overall_security_score', 0)
        compliance = security.get('compliance_requirements', [])
        elements.append(Paragraph(f"<b>Security Score:</b> {sec_score}/100", styles['Normal']))
        elements.append(Paragraph(f"<b>Compliance:</b> {', '.join(compliance)}", styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))

        # Feasibility
        elements.append(Paragraph("Feasibility Assessment", styles['Heading2']))
        feas_score = feasibility.get('feasibility_score', 0)
        recommendation = feasibility.get('recommendation', 'Build').upper()
        elements.append(Paragraph(f"<b>Feasibility Score:</b> {feas_score}%", styles['Normal']))
        elements.append(Paragraph(f"<b>Recommendation:</b> {recommendation}", styles['Normal']))

        # Build PDF
        doc.build(elements)
        return output_path


# ============================================================================
# CODE GENERATION
# ============================================================================

class CodeGenerator:
    """Generate starter code/boilerplate"""

    @staticmethod
    def generate_docker_compose(stack: Dict) -> str:
        """Generate docker-compose.yml"""
        yaml = """version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_PASSWORD: postgres
      POSTGRES_DB: fde_copilot
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    depends_on:
      - postgres
    environment:
      DATABASE_URL: postgresql://postgres:postgres@postgres:5432/fde_copilot

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend

volumes:
  postgres_data:
"""
        return yaml

    @staticmethod
    def generate_requirements_txt(stack: Dict) -> str:
        """Generate Python requirements.txt"""
        base = """fastapi==0.104.1
uvicorn==0.24.0
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
pydantic==2.5.0
python-dotenv==1.0.0
vertexai==1.43.0
"""
        return base

    @staticmethod
    def generate_package_json(stack: Dict) -> str:
        """Generate Node.js package.json"""
        return """{
  "name": "fde-copilot-frontend",
  "version": "1.0.0",
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "axios": "^1.6.0",
    "react-router-dom": "^6.19.0"
  },
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build",
    "test": "react-scripts test"
  }
}
"""

    @staticmethod
    def generate_all_boilerplate(project_name: str, stack: Dict) -> Dict[str, str]:
        """Generate all starter files"""
        return {
            "docker-compose.yml": CodeGenerator.generate_docker_compose(stack),
            "backend/requirements.txt": CodeGenerator.generate_requirements_txt(stack),
            "frontend/package.json": CodeGenerator.generate_package_json(stack),
        }


# ============================================================================
# WEBHOOK MANAGER
# ============================================================================

class WebhookManager:
    """Manage webhook delivery for real-time notifications"""

    @staticmethod
    async def send_webhook(url: str, event_type: str, data: Dict[str, Any]) -> bool:
        """Send webhook to external URL"""
        payload = {
            "event_type": event_type,
            "timestamp": datetime.now().isoformat(),
            "data": data
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    url,
                    json=payload,
                    timeout=10.0
                )
                return response.status_code == 200
        except Exception as e:
            print(f"Webhook delivery failed: {str(e)}")
            return False

    @staticmethod
    async def notify_agent_complete(project_id: str, agent_name: str, webhooks: List[Dict]):
        """Notify subscribers when agent completes"""
        for webhook in webhooks:
            if webhook.get('event_type') == 'agent_complete' or webhook.get('event_type') == '*':
                await WebhookManager.send_webhook(
                    webhook.get('url'),
                    'agent_complete',
                    {
                        "project_id": project_id,
                        "agent_name": agent_name
                    }
                )

    @staticmethod
    async def notify_project_complete(project_id: str, webhooks: List[Dict]):
        """Notify subscribers when project completes"""
        for webhook in webhooks:
            if webhook.get('event_type') == 'project_complete' or webhook.get('event_type') == '*':
                await WebhookManager.send_webhook(
                    webhook.get('url'),
                    'project_complete',
                    {
                        "project_id": project_id,
                        "completed_at": datetime.now().isoformat()
                    }
                )


# ============================================================================
# COST CALCULATOR
# ============================================================================

class CostCalculator:
    """Calculate real cloud costs"""

    # 2025 Pricing (as of latest available)
    AWS_PRICING = {
        "compute": {
            "t3.medium": 0.0416,  # per hour
            "t3.large": 0.0832,
            "m5.large": 0.096,
            "m5.xlarge": 0.192,
        },
        "database": {
            "rds_postgres_multi_az": 0.216,  # per hour for db.t3.micro
            "dynamodb_per_gb": 0.25,  # on-demand
        },
        "storage": {
            "s3_per_gb": 0.023,
            "ebs_per_gb": 0.10,  # gp3
        }
    }

    GCP_PRICING = {
        "compute": {
            "e2-medium": 0.033,  # per hour
            "e2-standard-2": 0.067,
            "n2-standard-4": 0.189,
        },
        "database": {
            "cloudsql_postgres_micro": 0.18,  # per hour
            "cloudsql_postgres_small": 0.36,
        },
        "storage": {
            "cloud_storage_per_gb": 0.020,
            "persistent_disk_per_gb": 0.17,  # per month
        }
    }

    @staticmethod
    def calculate_aws_cost(config: Dict) -> Dict[str, float]:
        """Calculate AWS monthly cost"""
        monthly_hours = 730  # 24 * 30

        # Compute
        compute_cost = 0
        for instance, count in config.get('compute_instances', {}).items():
            hourly_rate = CostCalculator.AWS_PRICING['compute'].get(instance, 0.1)
            compute_cost += hourly_rate * monthly_hours * count

        # Database
        db_cost = config.get('database_instances', {}).get('rds_multi_az_count', 1) * 0.216 * monthly_hours

        # Storage
        storage_cost = config.get('storage_gb', 100) * CostCalculator.AWS_PRICING['storage']['s3_per_gb']

        total = compute_cost + db_cost + storage_cost

        return {
            "compute": compute_cost,
            "database": db_cost,
            "storage": storage_cost,
            "total_monthly": total,
            "total_yearly": total * 12
        }

    @staticmethod
    def calculate_gcp_cost(config: Dict) -> Dict[str, float]:
        """Calculate GCP monthly cost"""
        monthly_hours = 730

        compute_cost = config.get('compute_instances', {}).get('e2-standard-2', 1) * 0.067 * monthly_hours
        db_cost = 0.36 * monthly_hours
        storage_cost = config.get('storage_gb', 100) * CostCalculator.GCP_PRICING['storage']['cloud_storage_per_gb']

        total = compute_cost + db_cost + storage_cost

        return {
            "compute": compute_cost,
            "database": db_cost,
            "storage": storage_cost,
            "total_monthly": total,
            "total_yearly": total * 12
        }


# ============================================================================
# SECURITY SCORER
# ============================================================================

class SecurityScorer:
    """Calculate security scores and CVSS"""

    @staticmethod
    def calculate_cvss_score(vulnerability: str, severity: str) -> float:
        """
        Simplified CVSS 3.1 scoring
        In production, use official CVSS calculator
        """
        base_scores = {
            "critical": 9.0,
            "high": 7.0,
            "medium": 5.0,
            "low": 3.0,
            "info": 1.0
        }
        return base_scores.get(severity.lower(), 5.0)

    @staticmethod
    def calculate_overall_score(findings: Dict) -> float:
        """Calculate overall security score (0-100)"""
        # Start with 100
        score = 100.0

        # Deduct points for severity
        critical_count = len(findings.get('critical', []))
        high_count = len(findings.get('high', []))
        medium_count = len(findings.get('medium', []))
        low_count = len(findings.get('low', []))

        score -= critical_count * 15  # Each critical = -15
        score -= high_count * 8  # Each high = -8
        score -= medium_count * 3  # Each medium = -3
        score -= low_count * 1  # Each low = -1

        return max(0, min(100, score))  # Clamp 0-100

    @staticmethod
    def generate_security_report(audit: Dict) -> Dict[str, Any]:
        """Generate comprehensive security report"""
        owasp = audit.get('owasp_findings', {})
        threats = audit.get('identified_threats', [])

        critical_count = sum(1 for t, d in owasp.items() if d.get('severity') == 'critical')
        high_count = sum(1 for t, d in owasp.items() if d.get('severity') == 'high')

        return {
            "total_findings": len(owasp),
            "critical": critical_count,
            "high": high_count,
            "overall_score": audit.get('overall_security_score', 70),
            "recommendation": "PASS" if audit.get('overall_security_score', 70) >= 70 else "REVIEW REQUIRED"
        }
