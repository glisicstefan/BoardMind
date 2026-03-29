import sys
import chromadb
from llama_index.core import VectorStoreIndex, Document, StorageContext
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.core import Settings

from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.ingestion.pdf_loader import load_pdf, load_txt

PROJECT_ROOT = Path(__file__).parent.parent.parent
CHROMA_PATH = str(PROJECT_ROOT / "storage" / "chroma_db")
COLLECTION_NAME = "board_games"


def get_embed_model():
    """
    Load a free local embedding model (no API key needed).
    First run will download ~130MB from HuggingFace.
    """
    return HuggingFaceEmbedding(model_name="BAAI/bge-small-en")


def get_chroma_collection():
    """Connect to (or create) the local ChromaDB collection."""
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    return client.get_or_create_collection(COLLECTION_NAME)


def index_game(pdf_path: str, game_name: str) -> None:
    """
    Full pipeline: PDF -> chunks -> embeddings -> ChromaDB.
    Safe to re-run: skips chunks that are already indexed.
    """
    print(f"Loading chunks for '{game_name}' from {pdf_path}...")
    ext = Path(pdf_path).suffix.lower()
    chunks = load_txt(pdf_path, game_name) if ext == ".txt" else load_pdf(pdf_path, game_name)
    print(f"  {len(chunks)} chunks loaded.")

    # Convert chunks to LlamaIndex Document objects
    documents = []
    for chunk in chunks:
        doc = Document(
            text=chunk["text"],
            metadata=chunk["metadata"],
            # Use chunk_index + source_file as a stable unique ID
            doc_id=f"{chunk['metadata']['source_file']}_chunk_{chunk['metadata']['chunk_index']}",
        )
        documents.append(doc)

    # Set up embedding model (shared across all LlamaIndex operations)
    Settings.embed_model = get_embed_model()
    Settings.llm = None  # We handle LLM separately via Claude

    # Connect to ChromaDB
    chroma_collection = get_chroma_collection()
    vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)

    # Build index — this creates embeddings and stores everything in ChromaDB
    print(f"  Creating embeddings and storing in ChromaDB...")
    VectorStoreIndex.from_documents(
        documents,
        storage_context=storage_context,
        show_progress=True,
    )
    print(f"Done. '{game_name}' is indexed and ready for queries.")


def load_index() -> VectorStoreIndex:
    """
    Load the existing ChromaDB index for querying.
    Call this in retriever.py, not here.
    """
    Settings.embed_model = get_embed_model()
    Settings.llm = None

    chroma_collection = get_chroma_collection()
    vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)

    return VectorStoreIndex.from_vector_store(
        vector_store,
        storage_context=storage_context,
    )


if __name__ == "__main__":
    import sys

    path = sys.argv[1] if len(sys.argv) > 1 else "data/processed/catan-rules.txt"
    game_name = sys.argv[2] if len(sys.argv) > 2 else "Catan"

    index_game(path, game_name)
