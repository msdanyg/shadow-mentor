# Shadow Mentor User Guide

A persistent mentoring system for Claude Code that learns from your mistakes, remembers your preferences, and provides Socratic guidance across all projects.

---

## Quick Start

The Shadow Mentor is **already active**. It will:
- Warn you when you write code matching known anti-patterns
- Prompt for lesson capture at session end
- Provide the `quality-auditor` agent for code reviews

### Key Commands

| Command | What It Does |
|---------|--------------|
| `/lesson-check` | Reflect on the session and capture learnings |
| "Review this code" | Triggers the quality-auditor agent |
| "Audit my changes" | Quality-auditor reviews against growth ledger |

---

## How It Works

### 1. Pattern Guardian (Automatic)

When you write code, the PreToolUse hook checks it against `~/.claude/rules/never-again/` patterns.

**What you'll see:**

```
**Shadow Mentor** detected pattern concerns:

[!] Risk Score: 0.50

[~] **async-await-traps** (medium)
    Common mistakes with async/await that cause silent failures.
    > This matches the 'async-await-traps' pattern. What trade-offs are we making here?

**Action**: Noted. Proceeding with awareness.
```

**Risk levels:**
- `[OK]` (< 0.3): Approved silently
- `[!]` (0.3-0.6): Warning shown, proceeds
- `[!!]` (0.6-0.8): Strong warning, proceeds
- `[!!!]` (> 0.8): **Blocked** - must address before continuing

### 2. Lesson Harvesting (Session End)

When you end a session, if learning indicators are detected (debugging, discoveries, mistakes), you'll see:

```
**Shadow Mentor**: This session had some learning moments.

**Detected:**
- Learning indicators detected: 3 phrases
- Pattern concerns: 1 potential issue discussed

**Consider reflecting on:**
- What was the key insight from this session?
- Should any patterns be added to the never-again list?

Run `/lesson-check` to capture insights for future sessions.
```

### 3. Quality Auditor (On-Demand)

Ask for a code review and the quality-auditor agent activates:

```
You: "Review this implementation before I commit"

Claude: I'll use the quality-auditor agent to review your changes
against our established patterns and lessons learned.
```

The agent will:
- Read your growth ledger for context
- Check against golden patterns
- Scan for never-again violations
- Provide Socratic questions, not just criticism

---

## Managing Your Rules

### Adding a Golden Pattern

Create a file in `~/.claude/rules/golden-patterns/`:

```yaml
---
name: your-pattern-name
category: golden-pattern
priority: high
applies_to: ["*.ts", "*.py"]
last_updated: 2025-01-17
confidence: 85
---

# Pattern Name

## When to Use
[Description]

## Code Example
```code
// Good pattern
```

## Why This Works
[Rationale]
```

### Adding a Never-Again Rule

Create a file in `~/.claude/rules/never-again/`:

```yaml
---
name: your-rule-name
category: never-again
severity: medium  # low, medium, high, critical
error_pattern: "regex-to-detect"
applies_to: ["*.ts", "*.js"]
created_from_session: "2025-01-17-context"
occurrence_count: 1
---

# Mistake Name

## The Mistake
[What went wrong]

## Bad Pattern
```code
// Don't do this
```

## Correct Pattern
```code
// Do this instead
```

## When This Happened
- **Project**: [name]
- **Impact**: [what went wrong]
- **Debugging Time**: [how long]
```

### Severity Guidelines

| Severity | Risk Score | When to Use |
|----------|------------|-------------|
| `low` | 0.3 | Minor style issues |
| `medium` | 0.5 | Potential bugs, code smells |
| `high` | 0.8 | Likely bugs, security issues |
| `critical` | 1.0 | Definite bugs, data loss risk |

---

## The Growth Ledger

Located at `~/.claude/growth_ledger.md`, this file tracks:

### Level Ups
Positive learnings - techniques discovered, skills improved:

```markdown
### 2025-01-17: Mastered Result Types
- **Session**: API refactoring
- **Insight**: Result types make error handling explicit and testable
- **Confidence**: High
- **Related Pattern**: `golden-patterns/typescript.md`
```

### Red Flags
Recurring issues to watch for:

```markdown
### Recurring: Missing Null Checks
- **Occurrences**: 3 (2025-01-10, 2025-01-12, 2025-01-15)
- **Pattern**: Accessing nested properties without optional chaining
- **Status**: Added to never-again list
- **Trigger Rule**: `rules/never-again/null-access.md`
```

### Error Log
Automatic JSON entries when pattern violations occur:

```json
{
  "timestamp": "2025-01-17T14:30:00Z",
  "error_type": "pattern_violation",
  "severity": "medium",
  "context": { "file": "src/api.ts", "tool": "Write" },
  "pattern_cluster": "async-await-traps",
  "was_prevented": true,
  "action_taken": "Socratic intervention"
}
```

---

## Running /lesson-check

At any time, run `/lesson-check` to reflect on the current session:

```
You: /lesson-check
```

The skill will guide you through:

1. **Session Analysis** - What happened? What went wrong/right?
2. **Lesson Extraction** - What's worth remembering?
3. **Classification** - Level-Up or Red Flag?
4. **Ledger Update** - Adds entries to growth_ledger.md
5. **Rule Creation** - Optionally creates new pattern rules

### Reflection Questions

The skill uses Socratic questions from `~/.claude/skills/lesson-check/references/socratic-questions.md`:

- "What took longer than expected?"
- "What would you do differently?"
- "Is this likely to happen again?"
- "What assumption was wrong?"

---

## Configuration

Edit `~/.claude/mentor-config.yaml` to customize behavior:

```yaml
# Enable/disable the mentor
mentor:
  enabled: true
  persona: "senior-peer"  # or "strict-mentor", "collaborative"

# Adjust risk thresholds
risk_thresholds:
  auto_approve: 0.3   # Below: silent pass
  review: 0.6         # Above: prominent warning
  block: 0.8          # Above: blocks the action

# Pattern violation behavior
interruption:
  enabled: true
  on_never_again: true
  socratic_mode: true

# Session end prompts
harvesting:
  auto_prompt: true
  min_session_length: 500
  skip_on_interrupt: true
```

---

## File Locations

| File | Purpose |
|------|---------|
| `~/.claude/growth_ledger.md` | Persistent learning record |
| `~/.claude/mentor-config.yaml` | Configuration settings |
| `~/.claude/rules/mentor-persona.md` | Behavioral directives |
| `~/.claude/rules/golden-patterns/*.md` | Preferred approaches |
| `~/.claude/rules/never-again/*.md` | Mistakes to avoid |
| `~/.claude/agents/quality-auditor.md` | Code review agent |
| `~/.claude/skills/lesson-check/` | Session reflection skill |
| `~/.claude/hooks/shadow-mentor/` | Hook scripts |

---

## Workflow Examples

### Example 1: Catching a Mistake

```
You: Write a function that processes all items

Claude: [Writes code with forEach(async...)]

Shadow Mentor:
**[!] Risk Score: 0.50**
[~] **async-await-traps** (medium)
> This matches the 'async-await-traps' pattern.
> What trade-offs are we making here?

You: Oh right, use Promise.all instead

Claude: [Rewrites with correct pattern]
```

### Example 2: End of Session

```
[Session ending...]

Shadow Mentor: This session had some learning moments.
- Learning indicators detected: 2 phrases
- Significant work completed

Run `/lesson-check` to capture insights.

You: /lesson-check

Claude: Let me reflect on this session...

## Session Reflection: 2025-01-17

### Lessons Identified

#### Level Ups
1. **E-Paper Refresh Optimization**: Batching updates reduces flicker
   - Confidence: High
   - Action: Add to ledger

[Updates growth_ledger.md]
```

### Example 3: Requesting a Review

```
You: Review the API changes before I commit

Claude: [Invokes quality-auditor agent]

## Quality Audit Report

### Summary
The API changes look solid with one concern about error handling.

### Risk Score: 0.35/1.0 [!]

### Pattern Compliance
- [x] Follows golden pattern: typescript-patterns
- [ ] Missing: Result type for network errors

### Questions for the Developer
1. What happens if the API call times out?
2. Should we add retry logic here?

### Recommendations
- Consider wrapping the fetch in a Result type
```

---

## Tips for Success

1. **Run `/lesson-check` regularly** - Don't skip it, lessons compound over time

2. **Add rules when patterns repeat** - Third time you hit the same issue? Create a rule.

3. **Start with high severity** - Better to be warned and dismiss than miss a bug

4. **Review the ledger weekly** - Look for recurring red flags that need systemic fixes

5. **Trust the questions** - When the mentor asks "What happens if...", actually think about it

6. **Customize the persona** - Edit `mentor-persona.md` to match your preferred communication style

---

## Troubleshooting

### Hooks not running?
```bash
# Check settings.json has the hooks configured
cat ~/.claude/settings.json | grep shadow-mentor

# Test the hook directly
echo '{"tool_name": "Write", "tool_input": {"content": "test", "file_path": "test.ts"}}' | python3 ~/.claude/hooks/shadow-mentor/pretool_guardian.py
```

### Too many false positives?
- Lower the severity in the rule file
- Make the `error_pattern` regex more specific
- Adjust `risk_thresholds` in mentor-config.yaml

### Want to disable temporarily?
```yaml
# In mentor-config.yaml
mentor:
  enabled: false
```

### Pattern not being detected?
```bash
# Test the pattern matcher directly
cd ~/.claude/hooks/shadow-mentor
python3 -c "
from core.pattern_matcher import PatternMatcher
matcher = PatternMatcher()
violations = matcher.check_content('your code here', 'test.ts')
print(violations)
"
```

---

## Philosophy

The Shadow Mentor is built on three principles:

1. **Prevention over Detection** - Catch mistakes before they're committed, not after

2. **Questions over Commands** - "What happens if this fails?" teaches more than "Add error handling"

3. **Persistence over Memory** - Write it down. Your future self will thank you.

---

*Shadow Mentor v1.0 - Learning from yesterday to code better today*
