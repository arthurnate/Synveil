from app.agents.base import execute_agent
from app.agents.prompts import SECURITY_PROMPT


def run_security_agent(task: str, tools: list):

    allowed_tools = {
        "list_files",
        "read_file",
        "search_code",
        "get_repository_summary",
        "run_security_scan"
    }

    return execute_agent(
        agent_name="security",
        system_prompt=SECURITY_PROMPT,
        task=task,
        tools=[
            tool for tool in tools
            if tool.name in allowed_tools
        ]
    )