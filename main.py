import sys
import chromadb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.pipeline import answer

PROJECT_ROOT = Path(__file__).parent
CHROMA_PATH = str(PROJECT_ROOT / "storage" / "chroma_db")
COLLECTION_NAME = "board_games"


def list_games() -> list[str]:
    try:
        client = chromadb.PersistentClient(path=CHROMA_PATH)
        collection = client.get_collection(COLLECTION_NAME)
        results = collection.get(include=["metadatas"])
        games = sorted({m["game_name"] for m in results["metadatas"] if "game_name" in m})
        return games
    except Exception:
        return []


def select_game() -> str | None:
    games = list_games()

    print("\n=== Board Games Rules Assistant ===\n")

    if not games:
        print("No games indexed yet. Add rulebooks first.")
        return None

    print("Select a game:\n")
    for i, g in enumerate(games, 1):
        print(f"  {i}. {g}")

    print()
    while True:
        try:
            raw = input("Enter number: ").strip()
        except (EOFError, KeyboardInterrupt):
            return None

        if raw.isdigit() and 1 <= int(raw) <= len(games):
            return games[int(raw) - 1]

        print(f"Please enter a number between 1 and {len(games)}.")


def chat(game: str) -> None:
    print(f"\n--- {game} ---")
    print('Ask anything about the rules. Type "back" to change game or "quit" to exit.\n')

    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            sys.exit(0)

        if not question:
            continue

        if question.lower() in ("quit", "exit", "q"):
            print("Bye!")
            sys.exit(0)

        if question.lower() == "back":
            return

        print()
        response = answer(question, game_name=game)
        print(f"Assistant: {response}\n")


def main():
    while True:
        game = select_game()
        if game is None:
            break
        chat(game)


if __name__ == "__main__":
    main()
