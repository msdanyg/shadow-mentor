#!/usr/bin/env bash
set -euo pipefail

# Shadow Mentor Installer for Claude Code
# Installs hooks, rules, agents, and skills to ~/.claude/

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLAUDE_DIR="$HOME/.claude"

echo "=== Shadow Mentor Installer ==="
echo ""

# Check for Claude Code config directory
if [ ! -d "$CLAUDE_DIR" ]; then
    echo "Creating ~/.claude/ directory..."
    mkdir -p "$CLAUDE_DIR"
fi

# Create directory structure
echo "Creating directory structure..."
mkdir -p "$CLAUDE_DIR/hooks/shadow-mentor/core"
mkdir -p "$CLAUDE_DIR/rules/golden-patterns"
mkdir -p "$CLAUDE_DIR/rules/never-again"
mkdir -p "$CLAUDE_DIR/agents"
mkdir -p "$CLAUDE_DIR/skills/lesson-check/references"

# Copy hooks
echo "Installing hooks..."
cp "$SCRIPT_DIR/hooks/shadow-mentor/__init__.py" "$CLAUDE_DIR/hooks/shadow-mentor/"
cp "$SCRIPT_DIR/hooks/shadow-mentor/pretool_guardian.py" "$CLAUDE_DIR/hooks/shadow-mentor/"
cp "$SCRIPT_DIR/hooks/shadow-mentor/stop_harvest.py" "$CLAUDE_DIR/hooks/shadow-mentor/"
cp "$SCRIPT_DIR/hooks/shadow-mentor/core/__init__.py" "$CLAUDE_DIR/hooks/shadow-mentor/core/"
cp "$SCRIPT_DIR/hooks/shadow-mentor/core/pattern_matcher.py" "$CLAUDE_DIR/hooks/shadow-mentor/core/"
cp "$SCRIPT_DIR/hooks/shadow-mentor/core/risk_scorer.py" "$CLAUDE_DIR/hooks/shadow-mentor/core/"
cp "$SCRIPT_DIR/hooks/shadow-mentor/core/ledger_manager.py" "$CLAUDE_DIR/hooks/shadow-mentor/core/"
chmod +x "$CLAUDE_DIR/hooks/shadow-mentor/"*.py
chmod +x "$CLAUDE_DIR/hooks/shadow-mentor/core/"*.py

# Copy rules
echo "Installing rules..."
cp "$SCRIPT_DIR/rules/mentor-persona.md" "$CLAUDE_DIR/rules/"
cp "$SCRIPT_DIR/rules/README.md" "$CLAUDE_DIR/rules/"
cp "$SCRIPT_DIR/rules/golden-patterns/"*.md "$CLAUDE_DIR/rules/golden-patterns/"
cp "$SCRIPT_DIR/rules/never-again/"*.md "$CLAUDE_DIR/rules/never-again/"

# Copy agent
echo "Installing quality-auditor agent..."
cp "$SCRIPT_DIR/agents/quality-auditor.md" "$CLAUDE_DIR/agents/"

# Copy skill
echo "Installing lesson-check skill..."
cp "$SCRIPT_DIR/skills/lesson-check/SKILL.md" "$CLAUDE_DIR/skills/lesson-check/"
cp "$SCRIPT_DIR/skills/lesson-check/references/socratic-questions.md" "$CLAUDE_DIR/skills/lesson-check/references/"

# Copy config (don't overwrite existing)
if [ ! -f "$CLAUDE_DIR/mentor-config.yaml" ]; then
    echo "Installing default configuration..."
    cp "$SCRIPT_DIR/mentor-config.yaml" "$CLAUDE_DIR/"
else
    echo "Keeping existing mentor-config.yaml (not overwriting)"
fi

# Create growth ledger (don't overwrite existing)
if [ ! -f "$CLAUDE_DIR/growth_ledger.md" ]; then
    echo "Creating growth ledger..."
    cp "$SCRIPT_DIR/growth_ledger.template.md" "$CLAUDE_DIR/growth_ledger.md"
else
    echo "Keeping existing growth_ledger.md (not overwriting)"
fi

# Configure hooks in settings.json
echo ""
echo "=== Hook Configuration ==="
echo ""

SETTINGS_FILE="$CLAUDE_DIR/settings.json"

if [ -f "$SETTINGS_FILE" ]; then
    # Check if shadow-mentor hooks are already configured
    if grep -q "shadow-mentor" "$SETTINGS_FILE" 2>/dev/null; then
        echo "Shadow Mentor hooks already configured in settings.json"
    else
        echo "NOTE: You need to add hooks to $SETTINGS_FILE manually."
        echo ""
        echo "Add these to your existing hooks configuration:"
        echo ""
        cat <<'HOOKS'
In "PreToolUse", add to the hooks array:
  {
    "type": "command",
    "command": "python3 ~/.claude/hooks/shadow-mentor/pretool_guardian.py",
    "timeout": 3000
  }

In "Stop", add to the hooks array:
  {
    "type": "command",
    "command": "python3 ~/.claude/hooks/shadow-mentor/stop_harvest.py",
    "timeout": 5000
  }
HOOKS
    fi
else
    echo "No settings.json found. Creating with Shadow Mentor hooks..."
    cat > "$SETTINGS_FILE" <<'JSON'
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "*",
        "hooks": [
          {
            "type": "command",
            "command": "python3 ~/.claude/hooks/shadow-mentor/pretool_guardian.py",
            "timeout": 3000
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 ~/.claude/hooks/shadow-mentor/stop_harvest.py",
            "timeout": 5000
          }
        ]
      }
    ]
  }
}
JSON
fi

echo ""
echo "=== Installation Complete ==="
echo ""
echo "Files installed to: $CLAUDE_DIR"
echo ""
echo "Installed:"
echo "  - Hooks:    hooks/shadow-mentor/ (pattern guardian + lesson harvester)"
echo "  - Rules:    rules/ (mentor persona + golden patterns + never-again)"
echo "  - Agent:    agents/quality-auditor.md"
echo "  - Skill:    skills/lesson-check/"
echo "  - Config:   mentor-config.yaml"
echo "  - Ledger:   growth_ledger.md"
echo ""
echo "Next steps:"
echo "  1. Restart Claude Code"
echo "  2. Write some code - the pattern guardian is active"
echo "  3. Run /lesson-check at the end of sessions"
echo "  4. Add your own rules to rules/golden-patterns/ and rules/never-again/"
echo ""
echo "Full guide: SHADOW_MENTOR_GUIDE.md"
