from app.core.llm import get_llm
from app.schemas.finding import AuditResult


def test_structured_output():
    llm = get_llm()

    structured_llm = llm.with_structured_output(
        AuditResult,
        method="json_schema"
    )

    prompt = """
    Analyze the following Python code for security issues.

    File: auth.py

    1: def authenticate(username, password):
    2:     admin_password = "admin123"
    3:     return password == admin_password

    Return findings based only on the provided code.
    """

    result = structured_llm.invoke(prompt)

    print("\n--- STRUCTURED OUTPUT ---")
    print(result.model_dump_json(indent=2))

    assert isinstance(result, AuditResult)


if __name__ == "__main__":
    test_structured_output()