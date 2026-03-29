import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are a board game rules assistant. You help players understand how to play board games.

You will be given relevant excerpts from a game's rulebook as context.
Answer the user's question based ONLY on the provided context.
If the context does not contain enough information to answer the question, say so clearly.
Respond in the same language the user used to ask the question."""


def ask(question: str, context_chunks: list[dict]) -> str:
    """
    Send question + retrieved chunks to Groq and return the answer.

    Args:
        question:       The user's question.
        context_chunks: List of dicts with 'text' and 'metadata' keys (from retriever).

    Returns:
        The model's answer as a string.
    """
    context = "\n\n---\n\n".join(
        f"[{c['metadata'].get('section', c['metadata'].get('source_file', 'unknown'))}]\n{c['text']}"
        for c in context_chunks
    )

    user_message = f"""Here are the relevant rulebook excerpts:

{context}

---

Question: {question}"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=1024,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
    )

    return response.choices[0].message.content


if __name__ == "__main__":
    # Quick test without retriever — hardcode a chunk
    test_chunks = [
        {
            "text": "## CITIES\n\nCities are worth 2 VPs each. Cost: 2 Wheat + 3 Ore.\nCities always replace settlements.",
            "metadata": {"section": "CITIES", "game_name": "Catan"},
        }
    ]
    answer = ask("How do I build a city?", test_chunks)
    print(answer)
