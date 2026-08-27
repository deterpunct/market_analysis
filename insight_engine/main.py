"""Insight Engine CLI 入口。"""

from __future__ import annotations

import argparse

from core.pipeline import analyze


def main() -> None:
    parser = argparse.ArgumentParser(description="跨境市场洞察 analyze(topic)")
    parser.add_argument("topic", help="研究专题")
    parser.add_argument(
        "--category",
        default="laptop",
        choices=["laptop", "tablet", "phone"],
        help="品类",
    )
    args = parser.parse_args()

    result = analyze(args.topic, category_hint=args.category)
    print(result.playbook_markdown)


if __name__ == "__main__":
    main()
