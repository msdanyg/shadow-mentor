#!/usr/bin/env python3
"""
Ledger Manager for Shadow Mentor
Manages the growth_ledger.md file for persistent learning.
"""

import os
import re
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional


class LedgerManager:
    """Manages the growth_ledger.md file."""

    def __init__(self, ledger_path: Optional[Path] = None):
        self.ledger_path = ledger_path or (Path.home() / ".claude" / "growth_ledger.md")

    def read_ledger(self) -> str:
        """Read the current ledger content."""
        try:
            return self.ledger_path.read_text(encoding='utf-8')
        except (FileNotFoundError, IOError):
            return ""

    def _update_header_stats(self, content: str, sessions_delta: int = 0, patterns_delta: int = 0) -> str:
        """Update the header statistics in the ledger."""
        today = datetime.now().strftime("%Y-%m-%d")

        # Update last updated date
        content = re.sub(
            r'> Last updated: \d{4}-\d{2}-\d{2}',
            f'> Last updated: {today}',
            content
        )

        # Update session count
        session_match = re.search(r'> Total sessions analyzed: (\d+)', content)
        if session_match and sessions_delta:
            current = int(session_match.group(1))
            content = re.sub(
                r'> Total sessions analyzed: \d+',
                f'> Total sessions analyzed: {current + sessions_delta}',
                content
            )

        # Update pattern count
        pattern_match = re.search(r'> Patterns identified: (\d+)', content)
        if pattern_match and patterns_delta:
            current = int(pattern_match.group(1))
            content = re.sub(
                r'> Patterns identified: \d+',
                f'> Patterns identified: {current + patterns_delta}',
                content
            )

        return content

    def _insert_after_section_header(self, content: str, section: str, entry: str) -> str:
        """Insert an entry after a section header."""
        # Find the section and the comment block after it
        section_pattern = rf'(## {section}\s*\n\n\*[^*]+\*\s*\n\n(?:<!--[\s\S]*?-->\s*\n)?)'

        match = re.search(section_pattern, content)
        if match:
            insert_pos = match.end()
            # Add entry with proper spacing
            return content[:insert_pos] + "\n" + entry + "\n" + content[insert_pos:]

        return content

    def add_level_up(self, title: str, insight: str,
                     confidence: str = "Medium",
                     session: Optional[str] = None,
                     related_pattern: Optional[str] = None) -> bool:
        """Add a level-up entry to the ledger."""
        content = self.read_ledger()
        if not content:
            return False

        date = datetime.now().strftime("%Y-%m-%d")

        entry_parts = [f"### {date}: {title}"]
        if session:
            entry_parts.append(f"- **Session**: {session}")
        entry_parts.append(f"- **Insight**: {insight}")
        entry_parts.append(f"- **Confidence**: {confidence}")
        if related_pattern:
            entry_parts.append(f"- **Related Pattern**: `{related_pattern}`")

        entry = "\n".join(entry_parts)

        # Insert after "## Level Ups" section
        content = self._insert_after_section_header(content, "Level Ups", entry)
        content = self._update_header_stats(content, sessions_delta=1)

        try:
            self.ledger_path.write_text(content, encoding='utf-8')
            return True
        except IOError:
            return False

    def add_red_flag(self, title: str, pattern: str,
                     occurrences: int = 1,
                     dates: Optional[List[str]] = None,
                     status: str = "Monitoring",
                     trigger_rule: Optional[str] = None) -> bool:
        """Add a red flag entry to the ledger."""
        content = self.read_ledger()
        if not content:
            return False

        dates_str = f" ({', '.join(dates)})" if dates else ""

        entry_parts = [
            f"### Recurring: {title}",
            f"- **Occurrences**: {occurrences}{dates_str}",
            f"- **Pattern**: {pattern}",
            f"- **Status**: {status}",
        ]
        if trigger_rule:
            entry_parts.append(f"- **Trigger Rule**: `{trigger_rule}`")

        entry = "\n".join(entry_parts)

        # Insert after "## Red Flags" section
        content = self._insert_after_section_header(content, "Red Flags", entry)
        content = self._update_header_stats(content, patterns_delta=1)

        try:
            self.ledger_path.write_text(content, encoding='utf-8')
            return True
        except IOError:
            return False

    def add_error_log(self, error_type: str, severity: str,
                      context: Dict, pattern_cluster: str,
                      was_prevented: bool,
                      action_taken: str = "Logged for review") -> bool:
        """Add an error log entry in JSON format."""
        content = self.read_ledger()
        if not content:
            return False

        timestamp = datetime.now().isoformat() + "Z"

        log_entry = {
            "timestamp": timestamp,
            "error_type": error_type,
            "severity": severity,
            "context": context,
            "pattern_cluster": pattern_cluster,
            "was_prevented": was_prevented,
            "action_taken": action_taken
        }

        entry = f"""### {timestamp}
```json
{json.dumps(log_entry, indent=2)}
```"""

        # Insert after "## Error Log" section
        content = self._insert_after_section_header(content, "Error Log", entry)

        try:
            self.ledger_path.write_text(content, encoding='utf-8')
            return True
        except IOError:
            return False

    def add_weekly_summary(self, accomplishments: List[str],
                           patterns_strengthened: List[Dict],
                           areas_for_growth: List[str]) -> bool:
        """Add a weekly summary entry."""
        content = self.read_ledger()
        if not content:
            return False

        # Get the Monday of the current week
        from datetime import timedelta
        today = datetime.now()
        monday = today - timedelta(days=today.weekday())
        week_date = monday.strftime("%Y-%m-%d")

        entry_parts = [f"### Week of {week_date}", "", "#### Accomplishments"]
        for a in accomplishments:
            entry_parts.append(f"- {a}")

        entry_parts.extend(["", "#### Patterns Strengthened"])
        for p in patterns_strengthened:
            name = p.get("name", "Unknown")
            uses = p.get("uses", 0)
            entry_parts.append(f"- {name} (+{uses} uses)")

        entry_parts.extend(["", "#### Areas for Growth"])
        for a in areas_for_growth:
            entry_parts.append(f"- {a}")

        entry = "\n".join(entry_parts)

        # Insert after "## Weekly Summary" section
        content = self._insert_after_section_header(content, "Weekly Summary", entry)

        try:
            self.ledger_path.write_text(content, encoding='utf-8')
            return True
        except IOError:
            return False

    def get_recent_red_flags(self, limit: int = 5) -> List[Dict]:
        """Get recent red flags from the ledger."""
        content = self.read_ledger()
        if not content:
            return []

        # Parse red flags section
        red_flags = []
        pattern = r'### Recurring: (.+?)\n- \*\*Occurrences\*\*: (\d+)'

        for match in re.finditer(pattern, content):
            red_flags.append({
                "title": match.group(1),
                "occurrences": int(match.group(2))
            })

        return red_flags[:limit]

    def increment_session_count(self) -> bool:
        """Increment the total sessions analyzed count."""
        content = self.read_ledger()
        if not content:
            return False

        content = self._update_header_stats(content, sessions_delta=1)

        try:
            self.ledger_path.write_text(content, encoding='utf-8')
            return True
        except IOError:
            return False


if __name__ == "__main__":
    # Quick test
    manager = LedgerManager()

    # Test adding a level up
    success = manager.add_level_up(
        title="Test Entry",
        insight="This is a test insight",
        confidence="High",
        session="test-session"
    )
    print(f"Added level up: {success}")

    # Test adding error log
    success = manager.add_error_log(
        error_type="pattern_violation",
        severity="medium",
        context={"project": "test", "file": "test.py"},
        pattern_cluster="test-pattern",
        was_prevented=True
    )
    print(f"Added error log: {success}")
