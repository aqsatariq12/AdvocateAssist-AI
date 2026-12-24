"""Split the summary agent's markdown into sections (no database, no AI)."""
import re

SECTION_NAMES = [
    "Case Title", "Legal Category", "Problem Description", "Original Incident", "Key Facts",
    "Parties Involved", "Date and Location", "Evidence Available", "Actions Taken So Far",
    "User's Concerns", "Legal Assistance Requested", "Missing Information",
    "Questions the Lawyer Should Clarify",
]
_NAMES = {n.lower().replace("’", "'"): n for n in SECTION_NAMES}
_NAMES.update({"evidence": "Evidence Available", "actions taken": "Actions Taken So Far",
               "users concerns": "User's Concerns"})
_HEAD = re.compile(r"^\s*(?:#{1,6}\s*)?(?:\*\*)?\s*(\d{1,2})[.)]\s*(.+?)\s*(?:\*\*)?\s*:?\s*$")


def parse_summary(markdown: str) -> dict[str, str]:
    """Split the agent's markdown into {section name: text}. Never raises."""
    sections, current, buf = {}, None, []
    for line in (markdown or "").splitlines():
        m = _HEAD.match(line)
        if m:
            key = m.group(2).replace("*", "").replace("’", "'").strip().rstrip(":").lower()
            if key in _NAMES:
                if current:
                    sections[current] = "\n".join(buf).strip()
                current, buf = _NAMES[key], []
                continue
        if current:
            buf.append(line)
    if current:
        sections[current] = "\n".join(buf).strip()
    return {k: v for k, v in sections.items() if v}
