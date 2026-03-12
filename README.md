# claude-export-compressor

Compress your Claude.ai conversation export into a lightweight Markdown file you can use as context in any AI chat.

**78 MB → ~200 KB. 99%+ size reduction. No data sent anywhere.**

---

## Why this exists

Claude.ai lets you [export all your conversations](https://support.anthropic.com/en/articles/8475975-how-do-i-export-my-claude-ai-data). The export is a `conversations.json` file that can easily reach 50–100 MB — too large to paste into any AI chat window.

This tool compresses that file into a clean Markdown file small enough to use directly as context. You can then upload it to Claude, ChatGPT, Gemini, or any other AI and ask questions like:

- _"What topics have I asked about most?"_
- _"Find all conversations related to my Python project."_
- _"Summarize what I was working on in October 2025."_
- _"What unresolved questions came up in my finance conversations?"_

The script runs entirely on your machine. Nothing is uploaded or shared.

---

## How it works

For each conversation, the script keeps:
- The first **3 message exchanges** (user + Claude response) — to understand what the conversation was about
- The **last user message** — to know where it ended or what was pending
- Metadata: title, date, project, message count

Everything is truncated to 500 characters per message by default. The result is a structured Markdown file with one section per conversation.

---

## Requirements

- Python 3.8 or higher
- No external dependencies — uses only the Python standard library

Check your Python version:
```bash
python3 --version
```

---

## Step-by-step guide

### Step 1 — Export your Claude.ai data

1. Go to [claude.ai](https://claude.ai)
2. Click your avatar (bottom left) → **Settings**
3. Go to **Privacy** → **Export Data**
4. Click **Export Data** and wait for the email from Anthropic
5. Download the ZIP file and extract it
6. Locate `conversations.json` inside the extracted folder

> The export includes all your conversations across all projects. Depending on how much you use Claude, the file can range from a few MB to 100+ MB.

### Step 2 — Download the script

**Option A — Clone the repo:**
```bash
git clone https://github.com/juancruzobaid/claude-export-compressor.git
cd claude-export-compressor
```

**Option B — Download just the script:**
```bash
curl -O https://raw.githubusercontent.com/juancruzobaid/claude-export-compressor/main/compress_claude_export.py
```

### Step 3 — Run the script

Basic usage — processes all conversations:
```bash
python3 compress_claude_export.py conversations.json
```

This creates `claude_compressed.md` in the current directory.

### Step 4 — Use the output

Upload `claude_compressed.md` to any AI chat and start asking questions about your conversation history.

**Example prompts to try:**
- _"What are the main topics I've discussed? Group them by category."_
- _"Find all conversations where I was working on something unfinished."_
- _"What tools, libraries, or technologies have I asked about most?"_
- _"Summarize my conversations from January 2025."_
- _"What questions came up repeatedly that I never fully resolved?"_

---

## Options

```
usage: compress_claude_export.py [-h] [--output OUTPUT] [--messages N]
                                  [--chars N] [--since YYYY-MM-DD]
                                  [--project NAME]
                                  input
```

| Option | Default | Description |
|---|---|---|
| `input` | _(required)_ | Path to `conversations.json` |
| `--output`, `-o` | `claude_compressed.md` | Output file name |
| `--messages`, `-m` | `3` | Message exchanges to keep per conversation |
| `--chars`, `-c` | `500` | Max characters per message excerpt |
| `--since` | _(all)_ | Only include conversations after this date (`YYYY-MM-DD`) |
| `--project` | _(all)_ | Only include conversations from a specific project (partial match) |

### Examples

Keep only conversations from 2025 onward:
```bash
python3 compress_claude_export.py conversations.json --since 2025-01-01
```

Keep only conversations from a specific project:
```bash
python3 compress_claude_export.py conversations.json --project "My Project"
```

Keep more context per conversation (5 exchanges, 800 chars each):
```bash
python3 compress_claude_export.py conversations.json --messages 5 --chars 800
```

Save to a custom file name:
```bash
python3 compress_claude_export.py conversations.json --output my_history.md
```

Combine filters:
```bash
python3 compress_claude_export.py conversations.json --since 2025-06-01 --project "Work" --output work_2025.md
```

---

## Output format

The output is a Markdown file structured like this:

```markdown
# Claude Conversations — Compressed Export
_Generated: 2026-03-12 · Tool: compress_claude_export.py_

**Conversations included:** 357 · **Skipped:** 0 · **Period:** 2024-07-01 → 2026-03-11

## How do I set up a Cloudflare Worker?
**Date:** 2025-08-14 · **Messages:** 12

**User 1:** I want to deploy a simple API using Cloudflare Workers. Where do I start?
**Claude 1:** Cloudflare Workers are serverless functions that run at the edge. To get started…
**User 2:** What about environment variables?
**Claude 2:** You can define them in your wrangler.toml file under [vars]…
**User (last):** Thanks, I'll try the KV binding approach.

---

## Debugging a Python import error
...
```

---

## Output size reference

These are approximate sizes based on a real export of 357 conversations (78 MB original):

| Settings | Output size | Fits in Claude context? |
|---|---|---|
| Default (3 exchanges, 500 chars) | ~200 KB | ✅ Yes |
| 5 exchanges, 800 chars | ~400 KB | ✅ Yes |
| 10 exchanges, 1000 chars | ~900 KB | ⚠️ Borderline |

> Claude.ai's context window is approximately 200K tokens (~800 KB of text). GPT-4 and Gemini have similar limits. Stick to default settings unless you have a specific reason to increase them.

---

## Privacy

- The script runs entirely on your local machine
- No data is uploaded anywhere
- The output file contains excerpts of your conversations — treat it as you would any personal data
- If you share the output with an AI service, you are subject to that service's privacy policy

---

## Limitations

- Only supports Claude.ai export format (`conversations.json`)
- Does not preserve file attachments or images — text only
- Message truncation means some detail is lost; this is intentional to keep the output small

---

## Contributing

Contributions are welcome. Some ideas for future improvements:

- Support for ChatGPT export format
- JSON output option (in addition to Markdown)
- Keyword search and filtering
- Conversation deduplication
- Per-project separate output files

Open an issue or submit a pull request on [GitHub](https://github.com/juancruzobaid/claude-export-compressor).

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

_Built by [Juan Cruz](https://juancruz.com.ar)_
