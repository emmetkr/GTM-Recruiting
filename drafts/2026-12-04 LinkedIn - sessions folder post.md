# LinkedIn post: a sessions folder for Claude Code

Sources: .claude/hooks/save-chat.py, .claude/settings.json, sessions/START-HERE.md (all read in full).
No Kartel or job-engine content (IP hold). The prompt is generic: no names, paths or repo details.
Humanizer pass run 2026-12-04. Every sentence checked for endings.

---

I save every Claude Code chat to my repo as a markdown file: my prompts, Claude's replies and one line per tool call, rewritten after every turn. Claude Code already keeps transcripts, but as JSON files in a hidden folder that are hard to read.

The setup is a sessions folder with two parts.

1. sessions/chats/ gets one file per chat, named by date and session id. A Stop hook writes it after each turn and leaves out tool output and thinking, so the files stay short enough to read.

2. sessions/START-HERE.md holds standing rules, and a hook prints the file into every prompt. Change a rule there and every new session follows the change.

Since the chats are plain files in the repo, Claude can search old chats. Ask what you decided last week and it reads the files to answer.

Paste this into Claude Code and it builds the whole setup in your repo:

Set up a sessions/ folder in this repo that saves every Claude Code chat and gives every session the same standing rules.

1. Create sessions/START-HERE.md, a plain-text file of standing rules. First line: "Printed into every prompt by a hook in .claude/settings.json." Add one rule: "Chats are saved to sessions/chats/ after every turn."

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
