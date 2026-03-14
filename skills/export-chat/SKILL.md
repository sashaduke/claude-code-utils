---
name: export-chat
description: Export the current chat session as a clean readable transcript
disable-model-invocation: true
allowed-tools: Bash, Write, Read
argument-hint: [output-path]
---

Export the current conversation to a readable text file.

Session ID: ${CLAUDE_SESSION_ID}

Steps:
1. Find the session JSONL file. It will be at `~/.claude/projects/<project-dir>/${CLAUDE_SESSION_ID}.jsonl`. Use `find ~/.claude/projects -name "${CLAUDE_SESSION_ID}.jsonl"` to locate it.
2. Run `python3 ~/utils/extract_chat.py < <session-file>` to extract the clean transcript.
3. Write the output to the path given in `$ARGUMENTS`. If no path given, default to `/tmp/chat-export-${CLAUDE_SESSION_ID}.txt`.
4. Report the output path and line count to the user.
