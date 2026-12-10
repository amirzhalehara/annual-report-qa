import anthropic
from dotenv import load_dotenv
from search import search                       # reuse YOUR search function from Stage 6

load_dotenv()                                   # load your API key from .env
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"

SYSTEM_PROMPT = """You answer questions about SAP's Integrated Report 2025.

Rules:
- Use ONLY the excerpts provided. Never use outside knowledge.
- After every fact, cite its page in square brackets, e.g. [p. 211].
- Table figures are usually in € millions; the column years are in the excerpt's header (e.g. 2025 2024 2023).
- Ignore excerpts that are not relevant to the question.
- If the excerpts don't contain the answer, say: "The report excerpts I found don't answer this." Never guess.
- Keep it short: 3-6 sentences, or a small table for numbers."""


def answer(question, k=12, model=MODEL):
    """RAG in one function: retrieve the best chunks, then let Claude answer from them."""
    hits = search(question, k=k)                                       # step 5: Retrieve
    context = "\n\n".join(
        f"<excerpt page='{h['page']}'>\n{h['text']}\n</excerpt>" for h in hits
    )
    response = client.messages.create(                                 # step 6: Generate
        model=model,
        max_tokens=2000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user",
                   "content": f"Excerpts from the report:\n\n{context}\n\nQuestion: {question}"}],
    )
    text = "".join(b.text for b in response.content if b.type == "text")   # keep only the text blocks
    return text, hits


if __name__ == "__main__":
    while True:
        question = input("\nYour question (or 'q' to quit): ")
        if question.lower() == "q":
            break
        text, hits = answer(question)
        print("\n" + text)
        print("\nPages searched:", sorted({h["page"] for h in hits}))