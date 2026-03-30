import sys
import msvcrt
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


def _draw_menu(games: list[str], selected: int, first_draw: bool) -> None:
    lines = len(games) + 2  # header + games + hint
    if not first_draw:
        sys.stdout.write(f"\033[{lines}A")  # move cursor up

    sys.stdout.write("\033[2K  Select a game:\n")
    for i, g in enumerate(games):
        prefix = " ► " if i == selected else "   "
        sys.stdout.write(f"\033[2K{prefix}{g}\n")
    sys.stdout.write("\033[2K  ↑↓ to move, Enter to confirm\n")
    sys.stdout.flush()


def select_game() -> str | None:
    games = list_games()

    print("\n=== Board Games Rules Assistant ===\n")

    if not games:
        print("No games indexed yet. Add rulebooks first.")
        return None

    selected = 0
    _draw_menu(games, selected, first_draw=True)

    while True:
        key = msvcrt.getch()

        if key == b'\xe0':  # arrow key prefix
            key2 = msvcrt.getch()
            if key2 == b'H':  # up
                selected = (selected - 1) % len(games)
            elif key2 == b'P':  # down
                selected = (selected + 1) % len(games)
            _draw_menu(games, selected, first_draw=False)

        elif key == b'\r':  # Enter
            print()
            return games[selected]

        elif key in (b'q', b'\x03'):  # q or Ctrl+C
            print("\nBye!")
            sys.exit(0)


def chat(game: str) -> None:
    print(f"--- {game} ---")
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
            print()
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
