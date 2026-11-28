from app.agents.base import execute_agent
from app.agents.prompts import ARCHITECTURE_PROMPT


def run_architecture_agent(task: str, tools: list):

    allowed_tools = {
        "list_files",
        "read_file",
        "search_code",
        "get_repository_summary"
    }

    return execute_agent(
        agent_name="architecture",
        system_prompt=ARCHITECTURE_PROMPT,
        task=task,
        tools=[
            tool for tool in tools
            if tool.name in allowed_tools
        ]
    )