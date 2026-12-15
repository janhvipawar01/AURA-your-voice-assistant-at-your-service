"""Start AURA.

    python main.py          # voice mode (microphone + speakers)
    python main.py --text   # keyboard mode (no audio hardware needed)
"""
import argparse

from aura.assistant import Assistant
from aura.io import TextIO, VoiceIO


def main():
    parser = argparse.ArgumentParser(description="AURA - Your Virtual Assistant")
    parser.add_argument("--text", action="store_true",
                        help="type commands instead of speaking them")
    args = parser.parse_args()

    if args.text:
        io = TextIO()
    else:
        try:
            io = VoiceIO()
        except ImportError as exc:
            raise SystemExit(
                f"Missing audio dependency ({exc}). Install the requirements, "
                "or run `python main.py --text` to use the keyboard."
            )
    try:
        Assistant(io).run()
    except KeyboardInterrupt:
        print("\nAURA stopped.")


if __name__ == "__main__":
    main()
