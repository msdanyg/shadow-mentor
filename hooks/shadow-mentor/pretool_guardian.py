#!/usr/bin/env python3
"""
Shadow Mentor PreToolUse Hook - Pattern Guardian

Checks code operations against never-again patterns before execution.
Provides Socratic warnings without blocking by default (configurable).

Runs alongside claude-island-state.py (parallel execution).
"""

import json
import os
import sys
from pathlib import Path

# Add core module path
HOOK_ROOT = Path(__file__).parent
sys.path.insert(0, str(HOOK_ROOT))

from core.pattern_matcher import PatternMatcher
from core.risk_scorer import RiskScorer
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


def generate_socratic_question(violation: dict, config: dict) -> str:
    """Generate a Socratic question based on the violation."""
    rule_name = violation.get("rule_name", "unknown pattern")
    occurrence_count = violation.get("occurrence_count", 0)

    # Base questions by severity
    severity = violation.get("severity", "medium")
    questions = {
        "critical": f"We've hit this before with serious consequences. What happens if this {rule_name} pattern fails in production?",
        "high": f"Remember the '{rule_name}' issue? What was the root cause last time, and is this situation different?",
        "medium": f"This matches the '{rule_name}' pattern. What trade-offs are we making here?",
        "low": f"I noticed a '{rule_name}' pattern. Is this intentional for this use case?",
    }

    question = questions.get(severity, questions["medium"])

    # Escalate question depth for recurring issues
    if occurrence_count > 3:
        question = f"This is the {occurrence_count}th time we've seen '{rule_name}'. What's preventing us from solving this systematically?"

    return question


def format_warning_message(violations: list, risk_score: float, action: str, config: dict) -> str:
    """Format the warning message for display."""
    scorer = RiskScorer()

    lines = ["", "**Shadow Mentor** detected pattern concerns:", ""]

    # Risk score display
    lines.append(scorer.format_risk_display(risk_score))
    lines.append("")

    # Violation details
    for v in violations[:3]:  # Limit to top 3
        severity_icon = {"critical": "[X]", "high": "[!]", "medium": "[~]", "low": "[.]"}.get(
            v.get("severity", "medium"), "[~]"
        )

        lines.append(f"{severity_icon} **{v['rule_name']}** ({v['severity']})")
        lines.append(f"    {v['message']}")

        # Add source session reference if available
        source = v.get("source_session")
        if source:
            lines.append(f"    _From session: {source}_")

        # Add Socratic question
        if config.get("socratic", {}).get("socratic_mode", True):
            question = generate_socratic_question(v, config)
            lines.append(f"    > {question}")

        lines.append("")

    if len(violations) > 3:
        lines.append(f"_...and {len(violations) - 3} more patterns detected_")
        lines.append("")

    # Action guidance
    action_messages = {
        "block": "**Action**: Blocked. Please address the patterns above before proceeding.",
        "review": "**Action**: Proceeding with caution. Consider the warnings carefully.",
        "warn": "**Action**: Noted. Proceeding with awareness.",
    }
    if action in action_messages:
        lines.append(action_messages[action])

    return "\n".join(lines)


def log_violation(violations: list, was_prevented: bool, tool_input: dict):
    """Log the violation to the growth ledger."""
    if not violations:
        return

    ledger = LedgerManager()

    # Get context from tool input
    file_path = tool_input.get("file_path", tool_input.get("path", ""))
    context = {
        "file": file_path,
        "tool": tool_input.get("_tool_name", "unknown"),
    }

    # Log the most severe violation
    top_violation = max(violations, key=lambda v: {
        "critical": 4, "high": 3, "medium": 2, "low": 1
    }.get(v.get("severity", "medium"), 2))

    ledger.add_error_log(
        error_type="pattern_violation",
        severity=top_violation.get("severity", "medium"),
        context=context,
        pattern_cluster=top_violation.get("rule_name", "unknown"),
        was_prevented=was_prevented,
        action_taken="Socratic intervention" if not was_prevented else "Blocked by guardian"
    )


def main():
    """Main entry point for PreToolUse hook."""
    try:
        input_data = json.load(sys.stdin)
    except json.JSONDecodeError:
        # Can't parse input, don't block
        sys.exit(0)

    tool_name = input_data.get("tool_name", "")
    tool_input = input_data.get("tool_input", {})

    # Load configuration
    config = load_config()

    # Check if mentor is enabled
    if not config.get("mentor", {}).get("enabled", True):
        sys.exit(0)

    # Check if interruption is enabled
    if not config.get("interruption", {}).get("enabled", True):
        sys.exit(0)

    # Only check code-writing operations
    if tool_name not in ["Write", "Edit", "Bash"]:
        sys.exit(0)

    # Extract content to check
    content = ""
    file_path = ""

    if tool_name == "Write":
        content = tool_input.get("content", "")
        file_path = tool_input.get("file_path", "")
    elif tool_name == "Edit":
        content = tool_input.get("new_string", "")
        file_path = tool_input.get("file_path", "")
    elif tool_name == "Bash":
        # For Bash, check the command (less common to match patterns here)
        content = tool_input.get("command", "")
        file_path = ""

    if not content:
        sys.exit(0)

    # Check against patterns
    matcher = PatternMatcher()
    scorer = RiskScorer()

    violations = matcher.check_content(content, file_path)

    if not violations:
        sys.exit(0)

    # Calculate risk score
    risk_score = scorer.calculate_risk(violations)
    action = scorer.get_action(risk_score)

    # Store tool name for logging
    tool_input["_tool_name"] = tool_name

    # Generate warning message
    message = format_warning_message(violations, risk_score, action, config)

    # Determine response based on action
    if action == "block":
        # High risk - block and ask
        log_violation(violations, was_prevented=True, tool_input=tool_input)

        output = {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny"
            },
            "systemMessage": message
        }
        print(json.dumps(output))

    else:
        # Lower risk - warn but allow
        log_violation(violations, was_prevented=False, tool_input=tool_input)

        output = {
            "systemMessage": message
        }
        print(json.dumps(output))

    sys.exit(0)


if __name__ == "__main__":
    main()
