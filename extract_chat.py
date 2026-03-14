import sys, json, re

msgs = []

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    try:
        obj = json.loads(line)
    except:
        continue

    msg_type = obj.get('type', '')

    if msg_type == 'user':
        message = obj.get('message', {})
        content = message.get('content', '')

        raw = ''
        if isinstance(content, str):
            raw = content
        elif isinstance(content, list):
            parts = []
            for block in content:
                if isinstance(block, dict) and block.get('type') == 'text':
                    parts.append(block.get('text', ''))
                elif isinstance(block, dict) and block.get('type') == 'image':
                    parts.append('[screenshot attached]')
            raw = '\n'.join(parts)

        # Strip ALL xml-style tags and their contents
        raw = re.sub(r'<[a-zA-Z_-]+[\s>].*?</[a-zA-Z_-]+>', '', raw, flags=re.DOTALL).strip()
        raw = re.sub(r'<[^>]+/?>', '', raw).strip()
        # Strip the huge skill/doc loading blocks
        raw = re.sub(r'# Building LLM-Powered.*', '', raw, flags=re.DOTALL).strip()
        # Strip "Tool loaded." lines
        raw = re.sub(r'^Tool loaded\.\s*$', '', raw, flags=re.MULTILINE).strip()

        if raw and len(raw) > 2:
            msgs.append(('user', raw))

    elif msg_type == 'assistant':
        message = obj.get('message', {})
        content = message.get('content', '')

        texts = []
        if isinstance(content, str) and content.strip():
            texts.append(content.strip())
        elif isinstance(content, list):
            for block in content:
                if isinstance(block, dict) and block.get('type') == 'text':
                    t = block.get('text', '').strip()
                    if t:
                        texts.append(t)

        combined = '\n\n'.join(texts)
        if not combined or len(combined) < 10:
            continue

        # Skip short tool-narration messages
        narration_patterns = [
            r'^Let me ',
            r'^Now (let me|I\'ll|I need)',
            r'^(Good|OK),? ',
            r'^I\'ll ',
            r'^The `',
            r'^Build succeeds\.',
            r'^We\'re spawning',
            r'^Looks good but',
            r'^Still some junk',
            r'^User messages aren',
            r'^It\'s `user`',
            r'^671 lines',
        ]

        is_short_narration = len(combined) < 150
        for pat in narration_patterns:
            if re.match(pat, combined, re.IGNORECASE):
                is_short_narration = True
                break

        # Keep if it has substantive content
        has_substance = (
            len(combined) > 250 or
            '##' in combined or
            '```' in combined or
            combined.count('\n-') > 2 or
            combined.count('\n1.') > 0 or
            '|' in combined and combined.count('|') > 4
        )

        if has_substance or not is_short_narration:
            msgs.append(('claude', combined))

# Print with consecutive claude messages merged
i = 0
while i < len(msgs):
    role, text = msgs[i]
    if role == 'user':
        print()
        print('---')
        print()
        print('> **You:**', text)
    else:
        # Collect consecutive claude messages
        merged = [text]
        j = i + 1
        while j < len(msgs) and msgs[j][0] == 'claude':
            merged.append(msgs[j][1])
            j += 1
        i = j - 1  # will be incremented below
        print()
        print('**Claude:**', '\n\n'.join(merged))
    i += 1
