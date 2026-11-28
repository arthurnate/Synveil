from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, ToolMessage

from app.core.llm import get_llm


@tool
def get_repository_info(repository: str) -> dict:
    """Get metadata about a repository from the test dataset."""

    return {
        "repository": repository,
        "language": "Python",
        "total_files": 42,
        "total_lines": 3850
    }


def test_tool_calling():
    llm = get_llm()

    tools = [get_repository_info]

    llm_with_tools = llm.bind_tools(tools)

    messages = [
        HumanMessage(
            content=(
                "Use the available tool to find out "
                "how many files are in the repository "
                "example/sample-project."
            )
        )
    ]

    response = llm_with_tools.invoke(messages)

    print("\n--- TOOL CALLS ---")
    print(response.tool_calls)

    assert response.tool_calls, "Model did not call a tool"

    messages.append(response)

    available_tools = {
        tool.name: tool for tool in tools
    }

    for tool_call in response.tool_calls:

        selected_tool = available_tools[tool_call["name"]]

        tool_result = selected_tool.invoke(
            tool_call["args"]
        )

        print("\n--- TOOL RESULT ---")
        print(tool_result)

        messages.append(
            ToolMessage(
                content=str(tool_result),
                tool_call_id=tool_call["id"]
            )
        )

    final_response = llm.invoke(messages)

    print("\n--- FINAL RESPONSE ---")
    print(final_response.content)


if __name__ == "__main__":
    test_tool_calling() 