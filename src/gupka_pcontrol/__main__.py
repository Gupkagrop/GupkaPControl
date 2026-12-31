"""Минимальный CLI для проверки конфигурации и версии GupkaPControl."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from pydantic import ValidationError

from gupka_pcontrol import __version__
from gupka_pcontrol.config import default_config, load_config


def build_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="gupka-pcontrol",
        description="Локальный голосовой ИИ-ассистент для управления Windows-ПК через MCP.",
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--version",
        action="store_true",
        help="Показать версию приложения и выйти.",
    )
    group.add_argument(
        "--print-default-config",
        action="store_true",
        help="Вывести конфигурацию по умолчанию в формате JSON.",
    )
    group.add_argument(
        "--check-config",
        metavar="PATH",
        help="Проверить валидность JSON-файла конфигурации.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Точка входа CLI со строгим разделением stdout/stderr."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.version:
        print(__version__)
        return 0

    if args.print_default_config:
        print(default_config().model_dump_json(indent=2))
        return 0

    config_path = Path(args.check_config)
    try:
        loaded = load_config(config_path)
    except (OSError, ValidationError, ValueError) as exc:
        print(f"Ошибка конфигурации ({config_path}): {exc}", file=sys.stderr)
        return 1

    profile = loaded.get_active_llm_profile()
    print(f"OK: mode={loaded.mode}, llm={profile.name} ({profile.model})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
