# Shadow Mentor for Claude Code

A persistent mentoring system that gives Claude Code memory across sessions. It learns from your mistakes, enforces your coding standards, and provides Socratic guidance - like having a senior developer looking over your shoulder who remembers everything.

## What It Does

- **Catches mistakes before they happen** - PreToolUse hooks check code against your "never-again" patterns before it's written
- **Remembers lessons across sessions** - A Growth Ledger persists learnings across all projects
- **Asks instead of tells** - Socratic questioning that teaches, not just corrects
- **Audits on demand** - A read-only quality auditor agent reviews code against your accumulated wisdom

## How It Works

```
You write code
    |
    v
PreToolUse Hook fires
    |
    v
Pattern Matcher checks against ~/.claude/rules/never-again/*.md
    |
    +--> No match: proceeds silently
    |
    +--> Match found:
         |
         v
         Risk Scorer calculates severity (0.0 - 1.0)
         |
         +--> < 0.3: silent approval
         +--> 0.3 - 0.8: Socratic warning displayed
         +--> > 0.8: BLOCKED - must address first
```

## Quick Start

### Automated Install

```bash
git clone https://github.com/YOUR_USERNAME/shadow-mentor.git
cd shadow-mentor
chmod +x install.sh
./install.sh
```

### Manual Install

1. Copy files to `~/.claude/`:

```bash
# Hooks
mkdir -p ~/.claude/hooks/shadow-mentor/core
cp hooks/shadow-mentor/*.py ~/.claude/hooks/shadow-mentor/
cp hooks/shadow-mentor/core/*.py ~/.claude/hooks/shadow-mentor/core/

# Rules
mkdir -p ~/.claude/rules/golden-patterns ~/.claude/rules/never-again
cp rules/mentor-persona.md ~/.claude/rules/
cp rules/README.md ~/.claude/rules/
cp rules/golden-patterns/*.md ~/.claude/rules/rules/golden-patterns/
cp rules/never-again/*.md ~/.claude/rules/never-again/

# Agent
cp agents/quality-auditor.md ~/.claude/agents/

# Skill
mkdir -p ~/.claude/skills/lesson-check/references
cp skills/lesson-check/SKILL.md ~/.claude/skills/lesson-check/
cp skills/lesson-check/references/*.md ~/.claude/skills/lesson-check/references/

# Config
cp mentor-config.yaml ~/.claude/
cp growth_ledger.template.md ~/.claude/growth_ledger.md
```

2. Add hooks to `~/.claude/settings.json`:

```json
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
```

3. Restart Claude Code.

## System Architecture

```
~/.claude/
├── mentor-config.yaml              # Thresholds, behavior settings
├── growth_ledger.md                # Persistent learning record
│
├── rules/
│   ├── mentor-persona.md           # How Claude behaves as mentor
│   ├── golden-patterns/            # Preferred approaches
│   │   ├── typescript.md
│   │   └── python.md
│   └── never-again/                # Mistakes to avoid
│       └── async-await-traps.md
│
├── hooks/shadow-mentor/
│   ├── pretool_guardian.py          # Checks code before Write/Edit
│   ├── stop_harvest.py             # Prompts for lessons at session end
│   └── core/
│       ├── pattern_matcher.py      # Regex matching against rules
│       ├── risk_scorer.py          # Severity-weighted scoring
│       └── ledger_manager.py       # Growth ledger operations
│
├── agents/
│   └── quality-auditor.md          # Read-only code critique agent
│
└── skills/lesson-check/
    ├── SKILL.md                    # Session reflection protocol
    └── references/
        └── socratic-questions.md   # Curated reflection prompts
```

## Components

### Pattern Guardian (PreToolUse Hook)

Intercepts Write and Edit operations. Scans content against `never-again/` rules using regex patterns defined in YAML frontmatter. Calculates a risk score and either warns or blocks.

**What you see when a pattern triggers:**

```
Shadow Mentor detected pattern concerns:

[!] Risk Score: 0.50

[~] async-await-traps (medium)
    Common mistakes with async/await that cause silent failures.
    > This matches the 'async-await-traps' pattern.
    > What trade-offs are we making here?

Action: Noted. Proceeding with awareness.
```

### Growth Ledger

A markdown file that accumulates your development learnings:

- **Level Ups** - New skills and insights acquired
- **Red Flags** - Recurring issues being tracked
- **Weekly Summaries** - Periodic progress reflections
- **Error Log** - Structured JSON records of violations

### Quality Auditor Agent

A read-only agent (never writes code) that reviews changes against:
- Your growth ledger for past lessons
- Golden patterns for preferred approaches
- Never-again rules for known pitfalls

Invoke with: *"Review this implementation"* or *"Audit my changes"*

### Lesson Check Skill

Session reflection protocol invoked with `/lesson-check`. Guides you through:
1. What happened this session
2. What's worth remembering
3. Classification (Level-Up or Red Flag)
4. Growth ledger updates
5. Optional new rule creation

## Writing Rules

### Golden Pattern

```yaml
---
name: your-pattern-name
category: golden-pattern
priority: high
applies_to: ["*.ts", "*.py"]
---

# Pattern Name

## When to Use
[Description]

## Code Example
[Preferred approach]

## Why This Works
[Rationale]
```

### Never-Again Rule

```yaml
---
name: your-rule-name
category: never-again
severity: medium          # low | medium | high | critical
error_pattern: "regex"    # Pattern to detect in code
applies_to: ["*.ts"]
occurrence_count: 1
---

# Mistake Name

## The Mistake
[What went wrong]

## Bad Pattern
[Code to avoid]

## Correct Pattern
[What to do instead]
```

### Severity Reference

| Severity | Risk Score | Action |
|----------|-----------|--------|
| `low` | 0.3 | Minor note |
| `medium` | 0.5 | Warning displayed |
| `high` | 0.8 | Blocks the operation |
| `critical` | 1.0 | Blocks with strong warning |

## Configuration

Edit `~/.claude/mentor-config.yaml`:

```yaml
mentor:
  enabled: true
  persona: "senior-peer"    # senior-peer | strict-mentor | collaborative

risk_thresholds:
  auto_approve: 0.3
  review: 0.6
  block: 0.8

interruption:
  on_never_again: true
  socratic_mode: true

harvesting:
  auto_prompt: true
  min_session_length: 500
```

## Inspired By

- [AKIFQ/sav](https://github.com/AKIFQ/sav) - Shadow AI VCS with risk scoring
- [ishaan1013/shadow](https://github.com/ishaan1013/shadow) - Background coding agent with memory
- [jsonallen/example-ai-coding-rules](https://github.com/jsonallen/example-ai-coding-rules) - AI coding rule templates

## Requirements

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) CLI
- Python 3.8+ (for hook scripts)
- PyYAML (`pip install pyyaml`) - optional, for config file parsing

## License

MIT
