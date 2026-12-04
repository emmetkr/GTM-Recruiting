#!/usr/bin/env python3
"""Stop hook: write the current chat to sessions/chats/ as markdown after every turn.
Reads the hook JSON on stdin (transcript_path, session_id). Keeps what was said: my prompts,
Claude's replies and a one-line note per tool call. Tool output and thinking are left out."""
import json, os, re, sys
from datetime import datetime

def main():
    if os.environ.get("CLAUDE_CODE_REMOTE") == "true":   # cloud scheduled task: nothing to save locally
        return
    try:
        hook = json.load(sys.stdin)
    except Exception:
        hook = {}
    path = hook.get("transcript_path") or (sys.argv[1] if len(sys.argv) > 1 else "")
    if not path or not os.path.isfile(path):
        return
    root = os.environ.get("CLAUDE_PROJECT_DIR") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sid = hook.get("session_id") or os.path.splitext(os.path.basename(path))[0]
    title, first, out = "", None, []

    def clean(t):
        t = re.sub(r"<(system-reminder|browser_instruction|local-command-caveat)>.*?</\1>", "", t, flags=re.S)
        return t.strip()

    def stamp(o):
        try:
            return datetime.fromisoformat(o["timestamp"].replace("Z", "+00:00")).astimezone()
        except Exception:
            return None

    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                o = json.loads(line)
            except Exception:
                continue
            t = o.get("type")
            if t == "ai-title":
                title = o.get("aiTitle") or title
                continue
            if t == "attachment":
                a = o.get("attachment") or {}
                if a.get("type") == "queued_command" and (a.get("origin") or {}).get("kind") == "human":
                    pr = a.get("prompt")
                    pr = [{"type": "text", "text": pr}] if isinstance(pr, str) else (pr or [])
                    text = clean("\n\n".join(b.get("text", "") for b in pr if b.get("type") == "text"))
                    if text:
                        ts = stamp(a) or stamp(o)
                        out.append(f"## Emmet {ts.strftime('%H:%M') if ts else ''} (sent while Claude was working)\n\n{text}\n")
                continue
            if t not in ("user", "assistant") or o.get("isSidechain") or o.get("isMeta"):
                continue
            ts = stamp(o)
            first = first or ts
            content = (o.get("message") or {}).get("content")
            blocks = [{"type": "text", "text": content}] if isinstance(content, str) else (content or [])
            for b in blocks:
                bt = b.get("type")
                if bt == "text":
                    text = clean(b.get("text", ""))
                    if not text or text.startswith(("<command-name>", "<local-command-stdout>")):
                        continue
                    who = "Emmet" if t == "user" else "Claude"
                    when = ts.strftime("%H:%M") if ts else ""
                    out.append(f"## {who} {when}\n\n{text}\n")
                elif bt == "document" and t == "user":
                    out.append("_(attached a document)_\n")
                elif bt == "tool_use":
                    inp = b.get("input") or {}
                    note = inp.get("description") or inp.get("file_path") or inp.get("url") or inp.get("skill") or ""
                    out.append(f"- _{b.get('name', 'tool')}: {str(note)[:140]}_\n")
    if not out:
        return
    day = (first or datetime.now()).strftime("%Y-%m-%d")
    d = os.path.join(root, "sessions", "chats")
    os.makedirs(d, exist_ok=True)
    dest = os.path.join(d, f"{day} {sid[:8]}.md")
    head = f"# {title or 'Chat'}\n\nSession {sid}, started {day}. Saved automatically after each turn.\n\n"
    tmp = dest + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(head + "\n".join(out))
    os.replace(tmp, dest)

try:
    main()
except Exception:
    pass
