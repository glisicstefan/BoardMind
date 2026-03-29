import sys
from pathlib import Path

# Add project root to path so 'src' is importable as a package
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.ingestion.indexer import load_index


def retrieve(query: str, game_name: str = None, top_k: int = 8) -> list[dict]:
    """
    Search ChromaDB for the most relevant chunks matching the query.

    Args:
        query:     The user's question (any language).
        game_name: If provided, filter results to this game only.
        top_k:     Number of chunks to return.

    Returns:
        List of dicts with 'text' and 'metadata' keys.
    """
    index = load_index()
    retriever = index.as_retriever(similarity_top_k=top_k)

    nodes = retriever.retrieve(query)

    results = []
    for node in nodes:
        metadata = node.metadata
        if game_name and metadata.get("game_name") != game_name:
            continue
        results.append({
            "text": node.get_content(),
            "metadata": metadata,
            "score": node.score,
        })

    return results


if __name__ == "__main__":
    query = sys.argv[1] if len(sys.argv) > 1 else "How do I build a city?"
    game = sys.argv[2] if len(sys.argv) > 2 else "Catan"

    results = retrieve(query, game_name=game)

    print(f"Query: {query}")
    print(f"Top {len(results)} chunks:\n")
    for i, r in enumerate(results, 1):
        print(f"--- Chunk {i} (score: {r['score']:.4f}) ---")
        section = r["metadata"].get("section", f"chunk {r['metadata']['chunk_index']}")
        print(f"Section: {section}")
        print(r["text"][:300])
        print()
