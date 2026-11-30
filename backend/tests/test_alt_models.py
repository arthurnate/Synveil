from app.core.llm import get_llm

llm = get_llm(model="openai/gpt-oss-120b")
print(llm.invoke("Reply with OK.").content)