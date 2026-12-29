"""Run one critic from the command line."""

import argparse
from pathlib import Path

from dotenv import load_dotenv

from arbiter.config import load_config
from arbiter.critic import build_critic
from arbiter.models import ArbitrationInput, Dimension


def main() -> None:
    parser = argparse.ArgumentParser(prog="arbiter")
    parser.add_argument("dimension", choices=[d.value for d in Dimension])
    parser.add_argument("response_file", type=Path)
    parser.add_argument("--prompt-file", type=Path)
    parser.add_argument("--config", type=Path, default=Path("config.toml"))
    args = parser.parse_args()

    load_dotenv()
    data = ArbitrationInput(
        response=args.response_file.read_text(encoding="utf-8"),
        prompt=args.prompt_file.read_text(encoding="utf-8")
        if args.prompt_file
        else None,
    )
    critic = build_critic(Dimension(args.dimension), load_config(args.config))
    print(critic.review(data).model_dump_json(indent=2))


if __name__ == "__main__":
    main()
