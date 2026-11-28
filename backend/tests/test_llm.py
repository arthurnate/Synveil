from app.core.llm import get_llm


def test_basic_inference():
    llm = get_llm()

    response = llm.invoke(
        "Explain what retrieval-augmented generation is "
        "in two concise sentences."
    )

    print("\n--- LLM RESPONSE ---")
    print(response.content)

    print("\n--- TOKEN USAGE ---")
    print(response.usage_metadata)

    print("\n--- RESPONSE METADATA ---")
    print(response.response_metadata)


if __name__ == "__main__":
    test_basic_inference()