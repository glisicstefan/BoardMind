# AI Board Games Assistant

A RAG-based AI assistant that answers questions about board game rules. Ask questions in any language and get answers in that same language, even though the source rulebooks are in English.

## How It Works

```
PDF/TXT rulebooks → parse → chunk → embed → ChromaDB
                                                ↓
User question → embed → similarity search → relevant chunks → LLM → answer
```

1. Rulebooks are parsed, split into chunks, and stored as vector embeddings in a local ChromaDB database
2. When a question is asked, the most relevant chunks are retrieved using similarity search
3. The chunks are sent to an LLM as context, which formulates an answer

## Tech Stack

- **LLM:** Groq API (llama-3.3-70b)
- **RAG Framework:** LlamaIndex
- **Vector Store:** ChromaDB (local)
- **Embeddings:** BAAI/bge-small-en (HuggingFace, runs locally)
- **PDF Parsing:** pdfplumber

## Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```
GROQ_API_KEY=your_groq_api_key
HF_TOKEN=your_huggingface_token
```

## Adding a Game

Place the rulebook (PDF or TXT) in `data/` and run:

```bash
python -m src.ingestion.indexer "data/my-game-rules.pdf" "My Game"
```

The game will automatically appear in the selection menu.

## Running

```bash
python main.py
```

Use arrow keys to select a game, then ask questions about its rules. Type `back` to return to game selection or `quit` to exit.

## Known Limitations

- **Image-heavy rulebooks:** Many board games rely on diagrams and card illustrations to explain mechanics. Since this project only processes text, rules that depend on visual context may not be retrieved accurately.
- **Complex card games:** Games where card abilities are the core mechanic (e.g. Unstable Unicorns) are harder to represent in text chunks than games with straightforward rules (e.g. Catan).
- **Language of rulebooks:** Only English rulebooks are supported as source documents. Questions can be asked in any language.
