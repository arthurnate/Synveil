from langchain_core.tools import tool
from pydantic import BaseModel

from app.core.llm import get_llm


MODEL = "qwen/qwen3.8-27b"


class TestResponse(BaseModel):
    answer: str
    confidence: int


@tool
def get_test_value() -> str:
    """Retrieve the secret test value."""
    return "SYNVEIL-42"


llm = get_llm(model=MODEL)

print("\n1. BASIC INVOCATION")

response = llm.invoke("Reply with OK.")
print(response.content)


print("\n2. TOOL CALLING")

tool_llm = llm.bind_tools([get_test_value])

response = tool_llm.invoke(
    "Use the get_test_value tool to retrieve the secret value."
)

print(response.tool_calls)

assert any(
    call["name"] == "get_test_value"
    for call in response.tool_calls
)


print("\n3. STRUCTURED OUTPUT")

structured_llm = llm.with_structured_output(
    TestResponse,
    method="json_schema"
)

response = structured_llm.invoke(
    "Return answer as OK and confidence as 100."
)

print(response)

assert isinstance(response, TestResponse)
assert response.answer == "OK"
assert response.confidence == 100

print("\nALL COMPATIBILITY CHECKS PASSED")