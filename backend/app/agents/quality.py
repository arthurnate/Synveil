from app.agents.base import execute_agent
from app.agents.prompts import QUALITY_PROMPT


def run_quality_agent(task: str, tools: list):

    allowed_tools = {
        "list_files",
        "read_file",
        "search_code",
        "get_repository_summary",
        "run_quality_scan"
    }

    return execute_agent(
        agent_name="code_quality",
        system_prompt=QUALITY_PROMPT,
        task=task,
        tools=[
            tool for tool in tools
            if tool.name in allowed_tools
        ]
    )