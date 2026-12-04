# LinkedIn post: a sessions folder for Claude Code

Sources: .claude/hooks/save-chat.py, .claude/settings.json, sessions/START-HERE.md (all read in full).
Emmet's second draft 2026-12-04, tightened. No Kartel or job-engine content (IP hold).
Humanizer pass run 2026-12-04. Every sentence checked for endings.
To check: spelling of Fillip Isgro; tag the profile.

---

How to build faster, save tokens, and keep Claude's output quality high as your projects get bigger:

Paste the prompt below into Claude Code. It saves each conversation as a file in a sessions folder in your project, updated after every reply.

When a chat gets long, type /clear to start a fresh one, then tell Claude "pick up where we left off." It reads the last saved chat and keeps going, so you don't have to explain everything again.

I felt dumb sharing this because it seems so simple, but it made a huge difference when I started building with AI. Shoutout Fillip Isgro for teaching me this in passing.

Prompt:

Set up a sessions/ folder in this repo that saves every Claude Code chat and gives every session the same standing rules.

1. Create sessions/START-HERE.md, a plain-text file of standing rules. First line: "Printed into every prompt by a hook in .claude/settings.json." Add two rules: "Chats are saved to sessions/chats/ after every turn." and "When I say 'pick up where we left off', read the newest file in sessions/chats/ before doing anything else."

2. In .claude/settings.json, add a UserPromptSubmit hook that runs: cat "$CLAUDE_PROJECT_DIR"/sessions/START-HERE.md. Merge with any hooks already there.

3. Write .claude/hooks/save-chat.py and run it as a Stop hook (python3, timeout 30). It reads the hook JSON on stdin (transcript_path, session_id), parses the JSONL transcript, and rewrites sessions/chats/<YYYY-MM-DD> <first 8 characters of session id>.md after every turn with:
- a title from the transcript's ai-title entry, or "Chat"
- "## Me HH:MM" or "## Claude HH:MM" before each message, in local time
- one italic line per tool call: the tool name and its description, file path or URL, cut to 140 characters
- no tool output, no thinking, no subagent messages, no <system-reminder> blocks
- prompts I send while Claude is working (queued_command attachments) marked "(sent while Claude was working)"
Write to a temp file and rename it into place. Wrap everything in try/except so a failure never blocks a turn.

4. If this repo is public, add sessions/chats/ to .gitignore. Chats can hold anything I paste.

5. Add a line about sessions/ to CLAUDE.md, and create CLAUDE.md if the repo has none.

6. Test it: run the script on this session's transcript and show me the file it wrote.
