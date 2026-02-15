#!/usr/bin/env python3
"""
Pattern Matcher for Shadow Mentor
Matches content against rules in ~/.claude/rules/
"""

import os
import re
from pathlib import Path
from typing import List, Dict, Optional

# Use PyYAML if available, otherwise basic parsing
try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


class PatternMatcher:
    """Matches content against never-again rules and golden patterns."""

    def __init__(self):
        self.rules_dir = Path.home() / ".claude" / "rules"
        self.never_again_dir = self.rules_dir / "never-again"
        self.golden_patterns_dir = self.rules_dir / "golden-patterns"
        self._rules_cache = None
        self._cache_mtime = 0

    def _parse_yaml_frontmatter(self, content: str) -> tuple:
        """Parse YAML frontmatter from markdown content."""
        if not content.startswith("---"):
            return {}, content

        parts = content.split("---", 2)
        if len(parts) < 3:
            return {}, content

        frontmatter_str = parts[1].strip()
        body = parts[2].strip()

        if HAS_YAML:
            try:
                frontmatter = yaml.safe_load(frontmatter_str)
                return frontmatter or {}, body
            except yaml.YAMLError:
                pass

        # Fallback: basic key: value parsing
        frontmatter = {}
        for line in frontmatter_str.split('\n'):
            if ':' in line:
                key, _, value = line.partition(':')
                key = key.strip()
                value = value.strip().strip('"\'')
                frontmatter[key] = value

        return frontmatter, body

    def load_never_again_rules(self, force_reload: bool = False) -> List[Dict]:
        """Load all never-again rules with caching."""
        if not self.never_again_dir.exists():
            return []

        # Check if cache is still valid
        current_mtime = max(
            (f.stat().st_mtime for f in self.never_again_dir.glob("*.md")),
            default=0
        )

        if not force_reload and self._rules_cache is not None and current_mtime <= self._cache_mtime:
            return self._rules_cache

        rules = []
        for rule_file in self.never_again_dir.glob("*.md"):
            rule = self._parse_rule_file(rule_file)
            if rule:
                rules.append(rule)

        self._rules_cache = rules
        self._cache_mtime = current_mtime
        return rules

    def _parse_rule_file(self, file_path: Path) -> Optional[Dict]:
        """Parse a rule file with YAML frontmatter."""
        try:
            content = file_path.read_text(encoding='utf-8')
        except (IOError, UnicodeDecodeError):
            return None

        frontmatter, body = self._parse_yaml_frontmatter(content)

        if not frontmatter:
            return None

        return {
            "name": frontmatter.get("name", file_path.stem),
            "category": frontmatter.get("category", "never-again"),
            "severity": frontmatter.get("severity", "medium"),
            "error_pattern": frontmatter.get("error_pattern", ""),
            "applies_to": frontmatter.get("applies_to", []),
            "created_from_session": frontmatter.get("created_from_session", ""),
            "occurrence_count": int(frontmatter.get("occurrence_count", 0)),
            "body": body,
            "file_path": str(file_path),
        }

    def check_content(self, content: str, file_path: str = "") -> List[Dict]:
        """Check content against all never-again rules."""
        violations = []
        rules = self.load_never_again_rules()

        for rule in rules:
            # Check file type filter
            applies_to = rule.get("applies_to", [])
            if applies_to and file_path:
                file_ext = Path(file_path).suffix
                if not any(file_path.endswith(ext.lstrip("*")) for ext in applies_to):
                    continue

            pattern = rule.get("error_pattern", "")
            if not pattern:
                continue

            try:
                if re.search(pattern, content, re.IGNORECASE | re.MULTILINE):
                    violations.append({
                        "rule_name": rule["name"],
                        "severity": rule["severity"],
                        "message": self._extract_message(rule["body"]),
                        "source_session": rule.get("created_from_session", ""),
                        "pattern": pattern,
                        "occurrence_count": rule.get("occurrence_count", 0),
                        "rule_file": rule.get("file_path", ""),
                    })
            except re.error:
                # Invalid regex pattern, skip
                continue

        return violations

    def _extract_message(self, body: str) -> str:
        """Extract the main message from rule body."""
        lines = body.strip().split("\n")

        # Look for "The Mistake" section or first non-heading content
        in_mistake_section = False
        for line in lines:
            line_stripped = line.strip()

            if line_stripped.lower().startswith("## the mistake"):
                in_mistake_section = True
                continue

            if in_mistake_section and line_stripped and not line_stripped.startswith("#"):
                return line_stripped[:200]

            if not in_mistake_section and line_stripped and not line_stripped.startswith("#"):
                return line_stripped[:200]

        return "Pattern violation detected - check the rule file for details"

    def find_violations_in_transcript(self, transcript: str) -> List[Dict]:
        """Find pattern violations mentioned in a transcript."""
        return self.check_content(transcript)

    def matches_pattern(self, pattern: str, text: str) -> bool:
        """Check if a pattern matches the text."""
        try:
            return bool(re.search(pattern, text, re.IGNORECASE | re.MULTILINE))
        except re.error:
            return False

    def get_applicable_golden_patterns(self, file_path: str) -> List[Dict]:
        """Get golden patterns that apply to a given file type."""
        if not self.golden_patterns_dir.exists():
            return []

        patterns = []
        file_ext = Path(file_path).suffix if file_path else ""

        for pattern_file in self.golden_patterns_dir.glob("*.md"):
            pattern = self._parse_rule_file(pattern_file)
            if pattern:
                applies_to = pattern.get("applies_to", [])
                if not applies_to or any(file_path.endswith(ext.lstrip("*")) for ext in applies_to):
                    patterns.append(pattern)

        return patterns


if __name__ == "__main__":
    # Quick test
    matcher = PatternMatcher()

    # Test pattern matching
    test_content = """
    items.forEach(async (item) => {
        await processItem(item);
    });
    """

    violations = matcher.check_content(test_content, "test.ts")
    print(f"Found {len(violations)} violations")
    for v in violations:
        print(f"  - {v['rule_name']}: {v['message']}")
