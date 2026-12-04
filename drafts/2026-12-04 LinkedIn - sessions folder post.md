# LinkedIn post: a sessions folder for Claude Code

Sources: .claude/hooks/save-chat.py, .claude/settings.json, sessions/START-HERE.md (all read in full).
Emmet's own draft 2026-12-04, edited lightly. No Kartel or job-engine content (IP hold).
Humanizer pass run 2026-12-04. Every sentence checked for endings.
To check: spelling of Fillip Isgro; tag the profile.

---

Building a sessions folder 10x'd my building speed when I was starting out. It feels stupid to even post this, but I'd rather share it in case it helps someone who doesn't do this yet.

When I started, I used the same chat for every task, and I kept getting frustrated that:
1. my output got worse as the conversation got longer
2. I was spending tokens like crazy
3. when a conversation compacted, I'd start a new chat, re-explain everything, and still lose my place or the nuances of what I was building

Then I pasted in this prompt. It saves every chat to a file in your project, and Claude reads the latest one at the start of every new chat. You don't have to worry about compacting or catching up a new window, and you can clear a chat as soon as a task is done without losing your progress.

Now my chats are faster, I use fewer tokens, and I get more done because the context stays light.

Paste this into Claude Code:

Set up a sessions/ folder in this repo that saves every Claude Code chat and gives every session the same standing rules.

1. Create sessions/START-HERE.md, a plain-text file of standing rules. First line: "Printed into every prompt by a hook in .claude/settings.json." Add two rules: "Chats are saved to sessions/chats/ after every turn." and "At the start of every new chat, read the newest file in sessions/chats/ before doing anything else."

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
