import pdfplumber
from pathlib import Path


def extract_text_from_pdf(pdf_path: str) -> list[dict]:
    """
    Extract text from a PDF and return a list of page dicts.
    Each dict has: page_number, text.
    """
    pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            text = page.extract_text()
            if text and text.strip():
                pages.append({
                    "page_number": i,
                    "text": text.strip(),
                })
    return pages


def extract_text_from_txt(txt_path: str) -> list[dict]:
    """
    Load a plain-text file and return a list of page dicts.
    The whole file is treated as page_number=1.
    """
    text = Path(txt_path).read_text(encoding="utf-8").strip()
    return [{"page_number": 1, "text": text}]


def chunk_pages(pages: list[dict], game_name: str, source_file: str,
                chunk_size: int = 500, overlap: int = 50) -> list[dict]:
    """
    Split page texts into chunks of ~chunk_size words with overlap.
    Each chunk has metadata: game_name, source_file, page_number, chunk_index.
    """
    chunks = []
    chunk_index = 0

    for page in pages:
        words = page["text"].split()
        start = 0
        while start < len(words):
            end = start + chunk_size
            chunk_text = " ".join(words[start:end])
            chunks.append({
                "text": chunk_text,
                "metadata": {
                    "game_name": game_name,
                    "source_file": source_file,
                    "page_number": page["page_number"],
                    "chunk_index": chunk_index,
                },
            })
            chunk_index += 1
            start += chunk_size - overlap

    return chunks


def load_pdf(pdf_path: str, game_name: str) -> list[dict]:
    """PDF -> chunks."""
    source_file = Path(pdf_path).name
    pages = extract_text_from_pdf(pdf_path)
    return chunk_pages(pages, game_name, source_file)


def load_txt(txt_path: str, game_name: str) -> list[dict]:
    """Plain-text file -> chunks."""
    source_file = Path(txt_path).name
    pages = extract_text_from_txt(txt_path)
    return chunk_pages(pages, game_name, source_file)


if __name__ == "__main__":
    import sys

    path = sys.argv[1] if len(sys.argv) > 1 else "data/processed/catan-rules.txt"
    game_name = sys.argv[2] if len(sys.argv) > 2 else "Catan"

    ext = Path(path).suffix.lower()
    chunks = load_txt(path, game_name) if ext == ".txt" else load_pdf(path, game_name)

    print(f"Total chunks: {len(chunks)}")
    print(f"\n--- Chunk 0 preview ---")
    print(chunks[0]["text"][:300])
    print(f"\nMetadata: {chunks[0]['metadata']}")
