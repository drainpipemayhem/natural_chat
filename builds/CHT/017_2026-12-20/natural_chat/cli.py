"""Entry point: arguments and the terminal chat loop."""

import argparse
import sys
from pathlib import Path

from natural_chat.chat import HELP, Chat
from natural_chat.config import ConfigError, load_config
from natural_chat.openrouter import OpenRouterClient, OpenRouterError


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="natural-chat", description="Chat with a made-up person.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--new",
        nargs="?",
        const="",
        metavar="DESCRIPTION",
        help='make a new persona, optionally like the description, e.g. --new "retired sailor"',
    )
    group.add_argument("--persona", type=Path, help="load a saved persona file")
    parser.add_argument(
        "--lang", default="English", metavar="LANGUAGE", help="language for new personas"
    )
    parser.add_argument("--gui", action="store_true", help="chat in a WhatsApp-style browser page")
    return parser.parse_args(argv)


class TerminalShow:
    """Prints what the Chat reports. "typing" is ignored in the terminal."""

    def __init__(self) -> None:
        self.chat: Chat | None = None

    def __call__(self, kind: str, text: str) -> None:
        if kind == "them":
            print(f"{self.chat.name.lower()}> {text}")
        elif kind != "typing":
            print(text)


def loop(chat: Chat) -> None:
    print(HELP)
    while True:
        try:
            text = input("you> ")
        except (EOFError, KeyboardInterrupt):
            print()
            chat.save()
            return
        if not chat.handle(text):
            return


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    try:
        config = load_config()
    except ConfigError as error:
        sys.exit(f"error: {error}")
    client = OpenRouterClient(config.api_key, config.model)
    if args.gui:
        from natural_chat import gui

        gui.run(config, client, args.new, args.persona, args.lang)
        return
    show = TerminalShow()
    try:
        chat = Chat(config, client, show, language=args.lang)
        show.chat = chat
        chat.start(args.new, args.persona)
        loop(chat)
    except (OpenRouterError, RuntimeError) as error:
        sys.exit(f"error: {error}")


if __name__ == "__main__":
    main()
