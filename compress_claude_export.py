#!/usr/bin/env python3
"""
compress_claude_export.py
─────────────────────────
Compresses a Claude.ai conversation export (conversations.json) into a
lightweight Markdown file you can feed into any AI chat as context.

Original export:  ~50–100 MB
Compressed output: ~150–400 KB  (99%+ reduction)

Usage:
    python compress_claude_export.py conversations.json
    python compress_claude_export.py conversations.json --output my_chats.md
    python compress_claude_export.py conversations.json --messages 5
    python compress_claude_export.py conversations.json --since 2025-01-01
    python compress_claude_export.py conversations.json --project "My Project"

Output:
    claude_compressed.md  (default)

MIT License — github.com/juancruzobaid/claude-export-compressor
"""

import json
import argparse
import os
import sys
from datetime import datetime


# ── Helpers ──────────────────────────────────────────────────────────────────

def extract_text(content) -> str:
    """Extract plain text from a message content field (string or list of blocks)."""
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict):
                # text block
                if block.get("type") == "text":
                    parts.append(block.get("text", "").strip())
                # tool result / other blocks — skip
        return " ".join(p for p in parts if p)
    return ""


def truncate(text: str, max_chars: int) -> str:
    """Truncate text and add ellipsis if needed."""
    text = text.strip().replace("\n", " ")
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rstrip() + "…"


def format_date(iso_str: str) -> str:
    """Format ISO date string to YYYY-MM-DD."""
    try:
        return iso_str[:10]
    except Exception:
        return iso_str


# ── Core ─────────────────────────────────────────────────────────────────────

def load_conversations(path: str) -> list:
    """Load and return the list of conversations from the export file."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        # Some export versions wrap the list in a key
        for key in ("conversations", "chats", "data"):
            if key in data and isinstance(data[key], list):
                return data[key]
    raise ValueError("Unexpected format: could not find a list of conversations.")


def get_messages(conversation: dict) -> list:
    """Return the list of messages from a conversation, normalizing field names."""
    for key in ("chat_messages", "messages", "turns"):
        if key in conversation and isinstance(conversation[key], list):
            return conversation[key]
    return []


def get_project(conversation: dict) -> str:
    """Return project name if available."""
    project = conversation.get("project") or {}
    if isinstance(project, dict):
        return project.get("name", "")
    if isinstance(project, str):
        return project
    return ""


def compress(
    conversations: list,
    messages_per_conv: int = 3,
    max_chars: int = 500,
    since: datetime = None,
    project_filter: str = None,
) -> str:
    """
    Compress conversations into a Markdown string.

    For each conversation, keeps:
      - First N user+assistant message pairs  (default: 3)
      - Last user message
    """
    lines = []
    lines.append("# Claude Conversations — Compressed Export")
    lines.append(f"_Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')} · "
                 f"Tool: compress_claude_export.py_\n")

    included = 0
    skipped = 0

    # Sort chronologically
    def sort_key(c):
        return c.get("created_at", c.get("created", c.get("updated_at", "")))

    conversations = sorted(conversations, key=sort_key)

    for conv in conversations:
        title = conv.get("name") or conv.get("title") or "Untitled"
        raw_date = conv.get("created_at") or conv.get("created") or conv.get("updated_at") or ""
        date = format_date(raw_date)
        project = get_project(conv)

        # ── Filters ──────────────────────────────────────────────────────────
        if since and date and date < since.strftime("%Y-%m-%d"):
            skipped += 1
            continue

        if project_filter and project_filter.lower() not in project.lower():
            skipped += 1
            continue

        messages = get_messages(conv)
        if not messages:
            skipped += 1
            continue

        # ── Extract messages ──────────────────────────────────────────────────
        # Separate by role
        user_msgs = []
        assistant_msgs = []
        all_msgs_ordered = []

        for m in messages:
            role = m.get("sender") or m.get("role") or ""
            content = extract_text(m.get("content") or m.get("text") or "")
            if not content:
                continue
            entry = (role.lower(), content)
            all_msgs_ordered.append(entry)
            if role.lower() in ("human", "user"):
                user_msgs.append(content)
            elif role.lower() in ("assistant", "claude"):
                assistant_msgs.append(content)

        if not user_msgs:
            skipped += 1
            continue

        # Build the excerpt: first N exchanges + last user message
        excerpt_pairs = []
        pair_count = 0
        i = 0
        while i < len(all_msgs_ordered) and pair_count < messages_per_conv:
            role, content = all_msgs_ordered[i]
            if role in ("human", "user"):
                u_text = truncate(content, max_chars)
                a_text = ""
                if i + 1 < len(all_msgs_ordered):
                    next_role, next_content = all_msgs_ordered[i + 1]
                    if next_role in ("assistant", "claude"):
                        a_text = truncate(next_content, max_chars)
                        i += 1
                excerpt_pairs.append((u_text, a_text))
                pair_count += 1
            i += 1

        last_user = truncate(user_msgs[-1], max_chars) if len(user_msgs) > 1 else ""

        # ── Format ───────────────────────────────────────────────────────────
        meta = f"**Date:** {date}"
        if project:
            meta += f" · **Project:** {project}"
        meta += f" · **Messages:** {len(messages)}"

        lines.append(f"## {title}")
        lines.append(meta)
        lines.append("")

        for idx, (u, a) in enumerate(excerpt_pairs, 1):
            lines.append(f"**User {idx}:** {u}")
            if a:
                lines.append(f"**Claude {idx}:** {a}")

        if last_user and last_user != excerpt_pairs[-1][0]:
            lines.append(f"**User (last):** {last_user}")

        lines.append("")
        lines.append("---")
        lines.append("")
        included += 1

    # ── Summary header ────────────────────────────────────────────────────────
    summary = (
        f"**Conversations included:** {included} · "
        f"**Skipped:** {skipped} · "
        f"**Period:** {conversations[0].get('created_at', '')[:10] if conversations else '?'} "
        f"→ {conversations[-1].get('created_at', '')[:10] if conversations else '?'}"
    )
    lines.insert(2, summary)
    lines.insert(3, "")

    return "\n".join(lines)


# ── CLI ───────────────────────────────────────────────────────────────────────

def parse_args():
    parser = argparse.ArgumentParser(
        description="Compress a Claude.ai export into a lightweight Markdown file."
    )
    parser.add_argument(
        "input",
        help="Path to conversations.json from your Claude.ai export",
    )
    parser.add_argument(
        "--output", "-o",
        default="claude_compressed.md",
        help="Output file path (default: claude_compressed.md)",
    )
    parser.add_argument(
        "--messages", "-m",
        type=int,
        default=3,
        help="Number of message exchanges to keep per conversation (default: 3)",
    )
    parser.add_argument(
        "--chars", "-c",
        type=int,
        default=500,
        help="Max characters per message excerpt (default: 500)",
    )
    parser.add_argument(
        "--since",
        help="Only include conversations after this date (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--project",
        help="Only include conversations from a specific project (partial match)",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    # Validate input
    if not os.path.exists(args.input):
        print(f"Error: file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    since_dt = None
    if args.since:
        try:
            since_dt = datetime.strptime(args.since, "%Y-%m-%d")
        except ValueError:
            print("Error: --since must be in YYYY-MM-DD format", file=sys.stderr)
            sys.exit(1)

    print(f"Loading {args.input}…")
    conversations = load_conversations(args.input)
    print(f"Found {len(conversations)} conversations.")

    print("Compressing…")
    output = compress(
        conversations,
        messages_per_conv=args.messages,
        max_chars=args.chars,
        since=since_dt,
        project_filter=args.project,
    )

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(output)

    size_kb = os.path.getsize(args.output) / 1024
    print(f"Done → {args.output} ({size_kb:.0f} KB)")


if __name__ == "__main__":
    main()
