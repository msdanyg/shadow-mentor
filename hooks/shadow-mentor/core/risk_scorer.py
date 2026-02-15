#!/usr/bin/env python3
"""
Risk Scorer for Shadow Mentor
Calculates risk scores based on pattern violations.
"""

from pathlib import Path
from typing import List, Dict, Optional

# Try to load config, fall back to defaults
try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


class RiskScorer:
    """Calculate risk scores based on violations."""

    # Default severity weights
    DEFAULT_SEVERITY_WEIGHTS = {
        "critical": 1.0,
        "high": 0.8,
        "medium": 0.5,
        "low": 0.3,
    }

    # Default thresholds
    DEFAULT_THRESHOLDS = {
        "auto_approve": 0.3,  # Below this: proceed with minor warning
        "review": 0.6,        # Between approve and block: warn prominently
        "block": 0.8,         # Above this: block and require review
    }

    def __init__(self, config_path: Optional[Path] = None):
        self.config_path = config_path or (Path.home() / ".claude" / "mentor-config.yaml")
        self._config = None
        self._load_config()

    def _load_config(self):
        """Load configuration from YAML file."""
        if not self.config_path.exists():
            self._config = {}
            return

        if HAS_YAML:
            try:
                with open(self.config_path, 'r') as f:
                    self._config = yaml.safe_load(f) or {}
            except (yaml.YAMLError, IOError):
                self._config = {}
        else:
            self._config = {}

    @property
    def severity_weights(self) -> Dict[str, float]:
        """Get severity weights from config or defaults."""
        if self._config and "severity_weights" in self._config:
            return self._config["severity_weights"]
        return self.DEFAULT_SEVERITY_WEIGHTS

    @property
    def thresholds(self) -> Dict[str, float]:
        """Get thresholds from config or defaults."""
        if self._config and "risk_thresholds" in self._config:
            return self._config["risk_thresholds"]
        return self.DEFAULT_THRESHOLDS

    def calculate_risk(self, violations: List[Dict]) -> float:
        """
        Calculate aggregate risk score from violations.

        Uses highest severity as base, with diminishing returns for multiple violations.
        Returns a score between 0.0 and 1.0.
        """
        if not violations:
            return 0.0

        weights = self.severity_weights
        scores = []

        for v in violations:
            severity = v.get("severity", "medium").lower()
            score = weights.get(severity, weights.get("medium", 0.5))

            # Boost score slightly for recurring patterns
            occurrence_count = v.get("occurrence_count", 0)
            if occurrence_count > 2:
                # Max 20% boost for very frequent issues
                boost = min(0.2, occurrence_count * 0.03)
                score = min(1.0, score + boost)

            scores.append(score)

        if not scores:
            return 0.0

        # Highest violation sets the floor
        max_score = max(scores)

        # Additional violations add incrementally (diminishing returns)
        additional_scores = sorted(scores, reverse=True)[1:]
        additional = sum(s * 0.1 for s in additional_scores)

        return min(1.0, max_score + additional)

    def get_action(self, risk_score: float) -> str:
        """
        Determine action based on risk score.

        Returns one of: "approve", "warn", "review", "block"
        """
        thresholds = self.thresholds

        if risk_score >= thresholds.get("block", 0.8):
            return "block"
        elif risk_score >= thresholds.get("review", 0.6):
            return "review"
        elif risk_score >= thresholds.get("auto_approve", 0.3):
            return "warn"
        else:
            return "approve"

    def get_action_message(self, action: str, violations: List[Dict]) -> str:
        """Generate an appropriate message for the action."""
        messages = {
            "block": "**BLOCKED**: High-risk pattern detected. Please review before proceeding.",
            "review": "**CAUTION**: This code matches concerning patterns. Consider the warnings carefully.",
            "warn": "**Note**: Minor pattern match detected. Proceeding with awareness.",
            "approve": "",  # No message needed
        }

        base_message = messages.get(action, "")

        if violations and action != "approve":
            # Add context about what was found
            violation_names = [v.get("rule_name", "unknown") for v in violations[:3]]
            pattern_list = ", ".join(violation_names)
            if len(violations) > 3:
                pattern_list += f" (+{len(violations) - 3} more)"
            base_message += f"\n\nTriggered by: {pattern_list}"

        return base_message

    def format_risk_display(self, risk_score: float) -> str:
        """Format risk score for display."""
        action = self.get_action(risk_score)

        # Visual indicator based on risk level
        if action == "block":
            indicator = "[!!!]"
        elif action == "review":
            indicator = "[!!]"
        elif action == "warn":
            indicator = "[!]"
        else:
            indicator = "[OK]"

        return f"{indicator} Risk Score: {risk_score:.2f}"


if __name__ == "__main__":
    # Quick test
    scorer = RiskScorer()

    # Test single high severity
    violations = [{"severity": "high"}]
    score = scorer.calculate_risk(violations)
    action = scorer.get_action(score)
    print(f"Single high: score={score:.2f}, action={action}")

    # Test multiple medium
    violations = [{"severity": "medium"}, {"severity": "medium"}]
    score = scorer.calculate_risk(violations)
    action = scorer.get_action(score)
    print(f"Two medium: score={score:.2f}, action={action}")

    # Test recurring pattern
    violations = [{"severity": "medium", "occurrence_count": 5}]
    score = scorer.calculate_risk(violations)
    action = scorer.get_action(score)
    print(f"Recurring medium: score={score:.2f}, action={action}")
