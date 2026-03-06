#!/usr/bin/env python3
"""Language Comparison App — uses Claude to compare programming languages."""

import argparse
import anthropic


COMPARISON_ASPECTS = [
    "syntax",
    "performance",
    "ecosystem",
    "concurrency",
    "type system",
    "learning curve",
    "use cases",
    "memory management",
]

SYSTEM_PROMPT = (
    "You are an expert programmer with deep, hands-on knowledge of many programming languages. "
    "Give accurate, practical comparisons. Use concise code snippets to illustrate differences. "
    "Be direct — highlight real trade-offs rather than diplomatic non-answers."
)


def build_prompt(languages: list[str], aspect: str | None) -> str:
    lang_list = ", ".join(languages)
    if aspect:
        return (
            f"Compare {lang_list} specifically on: **{aspect}**.\n\n"
            "Structure your answer with a section per language, then a summary table."
        )
    return (
        f"Compare these programming languages: {lang_list}\n\n"
        "Cover each of the following dimensions, with a brief code example where it helps:\n"
        "1. Syntax & readability\n"
        "2. Performance characteristics\n"
        "3. Type system\n"
        "4. Concurrency model\n"
        "5. Ecosystem & tooling\n"
        "6. Primary use cases\n"
        "7. Learning curve\n\n"
        "End with a one-line recommendation for when to pick each language."
    )


def compare(languages: list[str], aspect: str | None) -> None:
    client = anthropic.Anthropic()
    prompt = build_prompt(languages, aspect)

    header = f"Comparing: {', '.join(languages)}"
    if aspect:
        header += f"  |  Focus: {aspect}"
    print(f"\n{header}")
    print("=" * len(header))

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=4096,
        thinking={"type": "adaptive"},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)

    print("\n")


def interactive_mode() -> None:
    print("Language Comparison App  (type 'quit' to exit)\n")

    while True:
        raw = input("Languages to compare (comma-separated): ").strip()
        if raw.lower() in ("quit", "exit", "q"):
            break

        languages = [lang.strip() for lang in raw.split(",") if lang.strip()]
        if len(languages) < 2:
            print("  Enter at least two languages.\n")
            continue

        print(f"  Aspects: {', '.join(COMPARISON_ASPECTS)}, or press Enter for full comparison")
        aspect_raw = input("  Focus on (optional): ").strip() or None

        compare(languages, aspect_raw)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compare programming languages using Claude.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python app.py Python Go Rust\n"
            "  python app.py TypeScript Python --aspect 'type system'\n"
            "  python app.py  (interactive mode)"
        ),
    )
    parser.add_argument(
        "languages",
        nargs="*",
        metavar="LANGUAGE",
        help="Two or more languages to compare",
    )
    parser.add_argument(
        "--aspect",
        metavar="TOPIC",
        help="Narrow the comparison to a specific aspect",
    )

    args = parser.parse_args()

    if not args.languages:
        interactive_mode()
        return

    if len(args.languages) < 2:
        parser.error("Provide at least two languages.")

    compare(args.languages, args.aspect)


if __name__ == "__main__":
    main()
