#!/usr/bin/env python3
"""
Shadow Mentor Stop Hook - Session Lesson Harvesting

Analyzes session for potential lessons and prompts reflection.
Runs alongside claude-island-state.py (parallel execution).
Does NOT block session end - only suggests lesson capture.
"""

import json
import os
import re
import sys
from pathlib import Path
from datetime import datetime

# Add core module path
HOOK_ROOT = Path(__file__).parent
sys.path.insert(0, str(HOOK_ROOT))

from core.pattern_matcher import PatternMatcher
from core.ledger_manager import LedgerManager


def load_config() -> dict:
    """Load mentor configuration."""
    config_path = Path.home() / ".claude" / "mentor-config.yaml"
    if not config_path.exists():
        return {}

    try:
        import yaml
        with open(config_path, 'r') as f:
            return yaml.safe_load(f) or {}
    except (ImportError, Exception):
        return {}


# Indicators that learning may have occurred
LEARNING_INDICATORS = [
    # Debugging success
    r"finally found (?:the|that) bug",
    r"the (?:issue|problem|bug) was",
    r"figured out (?:that|why|what)",
    r"root cause (?:was|is)",
    r"fixed (?:the|this|that) (?:issue|bug|problem)",

    # Learning moments
    r"learned that",
    r"realized (?:that|why)",
    r"(?:I|we) didn't know",
    r"turns out",
    r"the (?:trick|key|solution) (?:is|was)",

    # Mistakes acknowledged
    r"(?:my|the) mistake was",
    r"should(?:n't)? have",
    r"next time (?:I|we) (?:will|should)",
    r"won't (?:make|do) that (?:again|mistake)",

    # Time spent indicators
    r"took (?:longer|more time) than",
    r"spent (?:\d+|a lot of|too much) (?:hours?|minutes?|time)",
    r"after (?:hours?|much) (?:of)? debugging",

    # Pattern recognition
    r"this is (?:similar|like) (?:the|that)",
    r"(?:same|similar) (?:issue|problem|pattern)",
    r"we've seen this before",
    r"recurring (?:issue|problem|pattern)",
]

# Indicators of significant work
SIGNIFICANT_WORK_INDICATORS = [
    r"refactor(?:ed|ing)?",
    r"implement(?:ed|ing)?",
    r"migrat(?:ed|ing)?",
    r"upgrad(?:ed|ing)?",
    r"fix(?:ed|ing)? (?:a |the )?(?:bug|issue|problem)",
    r"add(?:ed|ing)? (?:a |the )?(?:feature|functionality)",
    r"resolv(?:ed|ing)?",
]


def analyze_session_content(content: str, config: dict) -> dict:
    """Analyze session content for learning indicators."""
    result = {
        "has_learning_indicators": False,
        "learning_matches": [],
        "has_significant_work": False,
        "work_matches": [],
        "has_pattern_violations": False,
        "violations": [],
        "content_length": len(content),
    }

    if not content:
        return result

    # Check minimum length
    min_length = config.get("harvesting", {}).get("min_session_length", 500)
    if len(content) < min_length:
        return result

    # Check for learning indicators
    for pattern in LEARNING_INDICATORS:
        try:
            matches = re.findall(pattern, content, re.IGNORECASE)
            if matches:
                result["has_learning_indicators"] = True
                result["learning_matches"].extend(matches[:2])  # Limit to 2 per pattern
        except re.error:
            continue

    # Check for significant work
    for pattern in SIGNIFICANT_WORK_INDICATORS:
        try:
            if re.search(pattern, content, re.IGNORECASE):
                result["has_significant_work"] = True
                result["work_matches"].append(pattern)
        except re.error:
            continue

    # Check for pattern violations mentioned
    matcher = PatternMatcher()
    violations = matcher.find_violations_in_transcript(content)
    if violations:
        result["has_pattern_violations"] = True
        result["violations"] = violations[:3]  # Top 3

    return result


def format_harvest_message(analysis: dict, config: dict) -> str:
    """Format the lesson harvest suggestion message."""
    lines = ["", "**Shadow Mentor**: This session had some learning moments.", ""]

    # Summary of what was detected
    indicators = []

    if analysis["has_learning_indicators"]:
        sample = analysis["learning_matches"][:2]
        indicators.append(f"Learning indicators detected: {len(analysis['learning_matches'])} phrases")

    if analysis["has_pattern_violations"]:
        count = len(analysis["violations"])
        indicators.append(f"Pattern concerns: {count} potential issues discussed")

    if analysis["has_significant_work"]:
        indicators.append("Significant work completed")

    if indicators:
        lines.append("**Detected:**")
        for ind in indicators:
            lines.append(f"- {ind}")
        lines.append("")

    # Socratic reflection prompts
    lines.append("**Consider reflecting on:**")

    questions = []
    if analysis["has_learning_indicators"]:
        questions.append("What was the key insight from this session?")
    if analysis["has_pattern_violations"]:
        questions.append("Should any patterns be added to the never-again list?")
    if analysis["has_significant_work"]:
        questions.append("What would you do differently next time?")

    if not questions:
        questions = ["What's one thing worth remembering from this session?"]

    for q in questions[:3]:
        lines.append(f"- {q}")

    lines.append("")
    lines.append("Run `/lesson-check` to capture insights for future sessions.")

    return "\n".join(lines)


def main():
    """Main entry point for Stop hook."""
    try:
        input_data = json.load(sys.stdin)
    except json.JSONDecodeError:
        sys.exit(0)

    # Load configuration
    config = load_config()

    # Check if harvesting is enabled
    harvesting_config = config.get("harvesting", {})
    if not harvesting_config.get("auto_prompt", True):
        sys.exit(0)

    # Check stop reason
    stop_reason = input_data.get("reason", "")
    if harvesting_config.get("skip_on_interrupt", True) and stop_reason == "user_interrupt":
        sys.exit(0)

    # Get session content if available
    # Note: The actual transcript may not be available via hooks
    # This hook works best when session content is passed or when
    # we analyze based on other indicators
    session_id = input_data.get("session_id", "")
    cwd = input_data.get("cwd", "")

    # For now, we'll look for indicators in any available content
    # In a full implementation, this would integrate with session storage
    content = input_data.get("transcript", "")

    # If no transcript, check for other indicators
    if not content:
        # Check if there's a message or context available
        message = input_data.get("message", "")
        if message:
            content = message

    # If still no content, use a heuristic based on session duration or events
    # For now, we'll just increment session count and optionally prompt
    ledger = LedgerManager()
    ledger.increment_session_count()

    # Only show prompt if we have content to analyze
    if content:
        analysis = analyze_session_content(content, config)

        should_prompt = (
            analysis["has_learning_indicators"] or
            analysis["has_pattern_violations"] or
            (analysis["has_significant_work"] and analysis["content_length"] > 1000)
        )

        if should_prompt:
            message = format_harvest_message(analysis, config)
            output = {"systemMessage": message}
            print(json.dumps(output))

    sys.exit(0)


if __name__ == "__main__":
    main()
