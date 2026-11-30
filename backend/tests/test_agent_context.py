from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage,
    ToolMessage
)

from app.agents.base import compact_messages


def initial_messages():

    return [
        SystemMessage(content="You are an audit agent."),
        HumanMessage(content="Investigate security.")
    ]


def tool_group(call_id, size=100):

    return [
        AIMessage(
            content="",
            tool_calls=[{
                "name": "read_file",
                "args": {"file_path": "test.py"},
                "id": call_id
            }]
        ),
        ToolMessage(
            content="x" * size,
            tool_call_id=call_id
        )
    ]


def test_preserve_initial_messages():

    messages = initial_messages()

    result = compact_messages(messages)

    assert result == messages


def test_preserve_history_within_budget():

    messages = (
        initial_messages()
        + tool_group("call_1")
        + tool_group("call_2")
    )

    result = compact_messages(
        messages,
        max_history_chars=8000
    )

    assert result == messages


def test_remove_old_history():

    messages = (
        initial_messages()
        + tool_group("call_1", 2000)
        + tool_group("call_2", 2000)
        + tool_group("call_3", 2000)
    )

    result = compact_messages(
        messages,
        max_history_chars=3000
    )

    assert result[:2] == messages[:2]
    assert len(result) == 4
    assert result[-1].tool_call_id == "call_3"


def test_preserve_tool_call_pairs():

    messages = (
        initial_messages()
        + tool_group("call_1", 2000)
        + tool_group("call_2", 2000)
    )

    result = compact_messages(
        messages,
        max_history_chars=3000
    )

    for index, message in enumerate(result):

        if isinstance(message, ToolMessage):

            previous = result[index - 1]

            assert isinstance(previous, AIMessage)

            assert any(
                call["id"] == message.tool_call_id
                for call in previous.tool_calls
            )


def test_preserve_latest_oversized_group():

    messages = (
        initial_messages()
        + tool_group("call_1", 10000)
    )

    result = compact_messages(
        messages,
        max_history_chars=8000
    )

    assert result == messages


def test_compaction_does_not_mutate_history():

    messages = (
        initial_messages()
        + tool_group("call_1", 2000)
        + tool_group("call_2", 2000)
    )

    original = messages.copy()

    compact_messages(
        messages,
        max_history_chars=3000
    )

    assert messages == original

def test_duplicate_tool_calls_reuse_cached_evidence():

    import json

    from unittest.mock import Mock, patch
    from app.agents.base import execute_agent

    tool = Mock()
    tool.name = "read_file"

    expected_evidence = {
        "file_path": "test.py",
        "start_line": 1,
        "end_line": 1,
        "content": "1: import os"
    }

    tool.invoke.return_value = expected_evidence

    arguments = {
        "file_path": "test.py",
        "start_line": 1,
        "end_line": 1
    }

    first_response = AIMessage(
        content="",
        tool_calls=[{
            "name": "read_file",
            "args": arguments,
            "id": "call_1"
        }]
    )

    duplicate_response = AIMessage(
        content="",
        tool_calls=[{
            "name": "read_file",
            "args": arguments,
            "id": "call_2"
        }]
    )

    final_response = AIMessage(
        content="Investigation completed."
    )

    llm = Mock()
    tool_llm = llm.bind_tools.return_value

    tool_llm.invoke.side_effect = [
        first_response,
        duplicate_response,
        final_response
    ]

    structured_llm = llm.with_structured_output.return_value
    structured_llm.invoke.return_value = Mock(findings=[])

    with patch(
        "app.agents.base.get_llm",
        return_value=llm
    ):

        result = execute_agent(
            agent_name="security",
            system_prompt="Investigate security issues.",
            task="Inspect test.py",
            tools=[tool]
        )

    assert result.status == "success"
    assert result.tool_calls == 1

    tool.invoke.assert_called_once_with(arguments)

    final_messages = tool_llm.invoke.call_args.args[0]

    cached_message = next(
        message
        for message in final_messages
        if isinstance(message, ToolMessage)
        and message.tool_call_id == "call_2"
    )

    cached_payload = json.loads(cached_message.content)

    assert cached_payload["cached"] is True
    assert cached_payload["result"] == expected_evidence

    structured_messages = (
        structured_llm.invoke.call_args.args[0]
    )

    evidence_text = structured_messages[-1].content.split(
        "Collected evidence:\n", 1
    )[1]

    evidence = json.loads(evidence_text)

    assert len(evidence) == 1
    assert evidence[0]["result"] == expected_evidence