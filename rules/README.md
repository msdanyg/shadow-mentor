# Shadow Mentor Rules

This directory contains the "Developer DNA" for the Shadow Mentor system - accumulated wisdom that applies across all projects.

## Directory Structure

```
rules/
├── README.md                 # This file
├── mentor-persona.md         # Behavioral directives for the mentor
├── golden-patterns/          # Preferred approaches to follow
│   ├── typescript.md
│   ├── python.md
│   └── git-workflow.md
└── never-again/              # Mistakes to avoid
    └── async-await-traps.md
```

## Rule File Format

All rule files use YAML frontmatter + Markdown body:

```yaml
---
name: rule-name
category: golden-pattern | never-again
severity: critical | high | medium | low  # for never-again rules
priority: high | medium | low             # for golden patterns
applies_to: ["*.ts", "*.py"]              # file patterns (optional)
error_pattern: "regex pattern"            # for detection (never-again only)
created_from_session: "YYYY-MM-DD-context"
occurrence_count: N                       # how many times encountered
last_updated: YYYY-MM-DD
confidence: 1-100                         # how confident in this rule
---

# Rule Title

[Markdown body explaining the rule]
```

## Adding New Rules

### Golden Patterns

1. Create a file in `golden-patterns/` directory
2. Include YAML frontmatter with `category: golden-pattern`
3. Document:
   - When to use this pattern
   - Code examples
   - Why it works
   - Related patterns

### Never-Again Rules

1. Create a file in `never-again/` directory
2. Include YAML frontmatter with:
   - `category: never-again`
   - `severity: high|medium|low`
   - `error_pattern: "regex"` for automatic detection
3. Document:
   - What the mistake is
   - Bad pattern (what NOT to do)
   - Good pattern (what TO do instead)
   - When this happened (for context)

## How Rules Are Used

1. **PreToolUse Hook**: Checks code against `never-again/` patterns before Write/Edit
2. **Quality Auditor Agent**: References both directories when reviewing code
3. **Lesson Check Skill**: Creates new rules from session learnings

## Risk Scoring

Never-again rules contribute to a risk score (0-1):

| Severity | Weight | Action |
|----------|--------|--------|
| Critical | 1.0 | Block |
| High | 0.8 | Block (>0.8) or Warn |
| Medium | 0.5 | Warn |
| Low | 0.3 | Note |

Risk score thresholds (configurable in `~/.claude/mentor-config.yaml`):
- < 0.3: Auto-approve with note
- 0.3-0.6: Warn prominently
- 0.6-0.8: Strong warning
- > 0.8: Block and require review

## Maintaining Rules

- Review rules periodically for relevance
- Update `occurrence_count` when patterns repeat
- Archive rules that are no longer relevant (move to `archived/`)
- Increase `confidence` as rules prove useful
