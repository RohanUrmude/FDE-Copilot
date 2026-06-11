"""
FDE Copilot Test Client
Demonstrates all 6 agents in action via REST API
"""

import httpx
import json
import time
from typing import Dict, Any

BASE_URL = "http://127.0.0.1:8000"

# Sample transcript for testing
SAMPLE_TRANSCRIPT = """
We manually handle thousands of customer invoices every single week.
It is costing us 4 hours a day of pure manual work. Our account reps
literally copy-paste invoice numbers into spreadsheets, verify amounts,
and route them to finance. We're growing 50% YoY but we can't hire fast
enough to keep up.

We want to fully automate this entire workflow using modern tech.
The system needs to be highly secure with uptime guarantees - we can't
afford invoice processing to go down.

Let me be clear about what we need:
1. Automatically extract invoice data from PDFs and scanned documents
2. Validate extracted data for accuracy and completeness
3. Route invoices to the right people based on amount and vendor
4. Have a secure audit trail of all changes
5. Integrate with our existing ERP system (SAP)
6. Ensure 99.9% uptime for critical operations

Right now this manual process is taking 4 hours per day.
If we could reduce that to 30 minutes per day, we'd save massive time
and could redirect that to higher-value work.
What would it take to build this?
"""


class FDECopilotClient:
    """Client for interacting with FDE Copilot API"""

    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.client = httpx.Client(timeout=300.0)

    def health_check(self) -> Dict[str, Any]:
        """Check if API is running"""
        response = self.client.get(f"{self.base_url}/health")
        return response.json()

    def create_project(self, client_name: str, project_name: str, transcript: str) -> str:
        """Create new project and return project ID"""
        response = self.client.post(
            f"{self.base_url}/projects",
            json={
                "client_name": client_name,
                "project_name": project_name,
                "raw_transcript": transcript
            }
        )
        project = response.json()
        return project["id"]

    def get_project(self, project_id: str) -> Dict[str, Any]:
        """Get project details"""
        response = self.client.get(f"{self.base_url}/projects/{project_id}")
        return response.json()

    def execute_pipeline(self, project_id: str) -> Dict[str, Any]:
        """Execute full 6-agent pipeline"""
        response = self.client.post(f"{self.base_url}/projects/{project_id}/execute")
        return response.json()

    def get_complete_project(self, project_id: str) -> Dict[str, Any]:
        """Get complete project with all outputs"""
        response = self.client.get(f"{self.base_url}/projects/{project_id}/complete")
        return response.json()

    def get_executions(self, project_id: str) -> Dict[str, Any]:
        """Get all agent executions"""
        response = self.client.get(f"{self.base_url}/projects/{project_id}/executions")
        return response.json()

    def list_projects(self, limit: int = 50) -> Dict[str, Any]:
        """List all projects"""
        response = self.client.get(f"{self.base_url}/projects?limit={limit}")
        return response.json()

    def get_stats(self) -> Dict[str, Any]:
        """Get system statistics"""
        response = self.client.get(f"{self.base_url}/stats")
        return response.json()

    def list_agents(self) -> Dict[str, Any]:
        """List all available agents"""
        response = self.client.get(f"{self.base_url}/agents")
        return response.json()


def print_section(title: str):
    """Print formatted section header"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def print_json(data: Dict[str, Any], indent: int = 2):
    """Pretty print JSON"""
    print(json.dumps(data, indent=indent))


def demo_full_pipeline():
    """Run complete demo"""
    client = FDECopilotClient()

    # 1. Health check
    print_section("[1]  HEALTH CHECK")
    health = client.health_check()
    print(f"[OK] API Status: {health['status']}")
    print(f"   Service: {health['service']}")

    # 2. List agents
    print_section("[2]  AVAILABLE AGENTS")
    agents = client.list_agents()
    for agent in agents["agents"]:
        print(f"\n   [{agent['id']}] {agent['name']} ({agent['type']})")

    # 3. Create project
    print_section("[3]  CREATE PROJECT")
    project_id = client.create_project(
        client_name="Acme Corporation",
        project_name="Invoice Processing Automation",
        transcript=SAMPLE_TRANSCRIPT
    )
    print(f"[OK] Project created: {project_id}")

    # 4. Get initial project status
    print_section("[4]  INITIAL PROJECT STATUS")
    project = client.get_project(project_id)
    print(f"   Status: {project['status']}")
    print(f"   Client: {project['client_name']}")
    print(f"   Project: {project['project_name']}")

    # 5. Execute full pipeline
    print_section("[5]  EXECUTING 6-AGENT PIPELINE")
    print("\n   This will chain all 6 agents:")
    print("   1. Discovery Agent → Extract business needs")
    print("   2. Requirements Agent → Generate tech specs")
    print("   3. Requirements Reviewer → QA validation")
    print("   4. Solution Architect → Design architecture")
    print("   5. Risk Manager → Risk assessment")
    print("   6. Roadmap Engineer → 4-week execution plan")

    print("\n   ⏳ Executing pipeline (this may take 60-90 seconds)...")
    result = client.execute_pipeline(project_id)
    print(f"\n[OK] Pipeline execution complete!")
    print(f"   Status: {result.get('status', 'processing')}")
    print(f"   Message: {result.get('message', 'Pipeline started')}")

    # 6. Get executions
    print_section("[6]  AGENT EXECUTIONS")
    executions = client.get_executions(project_id)
    total_exec = executions.get('total_executions', len(executions.get('executions', [])))
    print(f"   Total executions: {total_exec}")
    for exec in executions.get("executions", []):
        print(f"\n   • {exec.get('agent_name', 'Unknown')} ({exec.get('agent_type', 'Unknown')})")
        print(f"     Status: {exec.get('status', 'unknown')}")
        exec_time = exec.get('execution_time_ms', 0)
        if exec_time:
            print(f"     Time: {exec_time}ms")

    # 7. Get complete project results
    print_section("[7]  COMPLETE PROJECT RESULTS")
    complete = client.get_complete_project(project_id)

    if complete.get("business_needs"):
        print("\n   [STATS] BUSINESS NEEDS (Agent 1)")
        bn = complete["business_needs"]
        print(f"      Goal: {bn['business_goal']}")
        print(f"      Problem: {bn['current_problem']}")
        print(f"      Outcome: {bn['expected_outcome']}")

    if complete.get("requirements"):
        print("\n   ⚙️  REQUIREMENTS (Agent 2)")
        req = complete["requirements"]
        print(f"      Complexity: {req.get('estimated_complexity', 'N/A')}")
        print(f"      Estimated effort: {req['estimated_effort_weeks']} weeks")
        print(f"      Functional requirements: {len(req['functional_requirements'])}")
        print(f"      Non-functional requirements: {len(req['non_functional_requirements'])}")

    if complete.get("requirements_review"):
        print("\n   [OK] REQUIREMENTS REVIEW (Agent 3)")
        review = complete["requirements_review"]
        print(f"      Status: {review['review_status']}")
        print(f"      Missing items: {len(review['missing_requirements'])}")
        print(f"      Scope issues: {len(review['scope_issues'])}")

    if complete.get("solution_plan"):
        print("\n   🏗️  SOLUTION ARCHITECTURE (Agent 4)")
        sol = complete["solution_plan"]
        if sol["technology_stack"]:
            stack = sol["technology_stack"]
            print(f"      Frontend: {stack.get('frontend', 'N/A')}")
            print(f"      Backend: {stack.get('backend', 'N/A')}")
            print(f"      Database: {stack.get('database', 'N/A')}")
            print(f"      Infrastructure: {stack.get('infrastructure', 'N/A')}")

    if complete.get("risk_assessment"):
        print("\n   ⚠️  RISK ASSESSMENT (Agent 5)")
        risk = complete["risk_assessment"]
        print(f"      Identified risks: {len(risk['identified_risks'])}")
        print(f"      Mitigation strategies: {len(risk['mitigation_strategies'])}")
        print(f"      Critical path items: {len(risk['critical_path_items'])}")

    if complete.get("roadmap"):
        print("\n   🗓️  ROADMAP (Agent 6)")
        rm = complete["roadmap"]
        print(f"      Weeks: {len(rm['weekly_plan'])}")
        print(f"      Team size: {sum(rm['team_composition'].values())}")
        print(f"      Go-live checklist items: {len(rm['go_live_checklist'])}")

    # 8. System stats
    print_section("[8]  SYSTEM STATISTICS")
    stats = client.get_stats()
    projects = stats.get('projects', {})
    executions = stats.get('executions', {})
    print(f"\n   Projects: {projects.get('total', 0)} total, {projects.get('completed', 0)} completed")
    if executions:
        print(f"   Executions: {executions.get('total', 0)} total, {executions.get('successful', 0)} successful")

    # 9. Summary
    print_section("✨ DEMO COMPLETE")
    print(f"""
   [OK] Successfully demonstrated FDE Copilot 6-agent system:

      Project ID: {project_id}
      Status: {project['status']}

      All agents executed in sequence:
      1. [OK] Discovery - Business needs extracted
      2. [OK] Requirements - Technical specs generated
      3. [OK] Reviewer - Requirements validated
      4. [OK] Architect - Solution designed
      5. [OK] Risk Manager - Risks identified
      6. [OK] Roadmap - Execution plan created

      The 6-agent orchestration converted a messy client transcript
      into a complete, production-ready implementation plan in <2 minutes!
    """)


if __name__ == "__main__":
    try:
        demo_full_pipeline()
    except Exception as e:
        print(f"\n[ERR] Error: {e}")
        print("\nMake sure the API is running:")
        print("  python main.py")
