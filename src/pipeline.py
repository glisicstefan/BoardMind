import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.retrieval.retriever import retrieve
from src.llm.groq_client import ask


def answer(question: str, game_name: str, top_k: int = 8) -> str:
    """
    Full RAG pipeline: question -> retrieve chunks -> LLM -> answer.

    Args:
        question:  The user's question (any language).
        game_name: The game to search rules for.
        top_k:     Number of chunks to retrieve.

    Returns:
        The model's answer as a string.
    """
    chunks = retrieve(question, game_name=game_name, top_k=top_k)

    if not chunks:
        return f"No rules found for '{game_name}'. Make sure the game is indexed."

    return ask(question, chunks)


if __name__ == "__main__":
    question = sys.argv[1] if len(sys.argv) > 1 else "How do I build a city?"
    game = sys.argv[2] if len(sys.argv) > 2 else "Catan"

    print(f"Game: {game}")
    print(f"Question: {question}\n")
    print(answer(question, game))
