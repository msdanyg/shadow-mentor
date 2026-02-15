---
name: lesson-check
description: "Session reflection and lesson extraction for the Shadow Mentor system. Use at the end of sessions, after debugging difficult issues, when pattern violations were caught, or when you want to capture insights for future sessions. Invoked via /lesson-check command. Analyzes the current session, extracts lessons, and updates the growth ledger."
---

# Lesson Check

A structured reflection protocol for capturing learning from Claude Code sessions.

## When to Use

- End of a productive session (prompted by Stop hook)
- After debugging a difficult issue
- When a pattern violation was caught and corrected
- When you want to explicitly capture a lesson
- When significant architectural decisions were made
- After completing a complex feature

## Reflection Protocol

### Phase 1: Session Analysis

Review what happened in this session:

**Gather Context**
1. Read `~/.claude/growth_ledger.md` to understand recent patterns
2. Note the current project and what was worked on
3. Identify key moments: debugging, decisions, discoveries

**Ask Reflection Questions**
Use questions from `references/socratic-questions.md`:
- "What took longer than expected?"
- "What would you do differently?"
- "Is this likely to happen again?"
- "What assumption was wrong?"

### Phase 2: Lesson Extraction

For each significant learning moment, categorize:

**Level Ups** (positive learning)
- New techniques or patterns learned
- Insights that improved understanding
- Skills that got stronger
- "Aha moments" worth remembering

**Red Flags** (warnings for future)
- Mistakes made and why
- Anti-patterns encountered
- Time sinks that could be avoided
- Edge cases that surprised us

### Phase 3: Assessment

For each lesson, determine:

1. **Confidence Level**
   - High: Verified through testing or clear evidence
   - Medium: Makes sense but not fully validated
   - Low: Hypothesis that needs more data

2. **Scope**
   - Global: Applies across all projects
   - Project-specific: Only relevant to current project
   - Language-specific: Applies to certain file types

3. **Action Required**
   - Just log to ledger
   - Create a golden pattern rule
   - Create a never-again rule
   - Update existing rule

### Phase 4: Ledger Update

Generate entries for `~/.claude/growth_ledger.md`:

**Level Up Entry Format:**
```markdown
### YYYY-MM-DD: [Title]
- **Session**: [Context/project name]
- **Insight**: [What was learned]
- **Confidence**: [High/Medium/Low]
- **Related Pattern**: [Link to golden-patterns/ if applicable]
```

**Red Flag Entry Format:**
```markdown
### Recurring: [Pattern Name]
- **Occurrences**: [Count] ([dates])
- **Pattern**: [Description or regex]
- **Status**: [Monitoring/Added to never-again/Resolved]
- **Trigger Rule**: [Link to never-again/ rule if created]
```

### Phase 5: Rule Generation (Optional)

If a new pattern emerged that should be codified:

**For Golden Patterns:**
Create `~/.claude/rules/golden-patterns/[name].md`:
```yaml
---
name: [pattern-name]
category: golden-pattern
priority: [high/medium/low]
applies_to: ["*.ts", "*.py"]  # file patterns
last_updated: YYYY-MM-DD
confidence: [1-100]
---

# [Pattern Name]

## Preferred Approach
[Description of the right way]

## Code Example
[Example code showing the pattern]

## Why This Works
[Rationale]
```

**For Never-Again Rules:**
Create `~/.claude/rules/never-again/[name].md`:
```yaml
---
name: [rule-name]
category: never-again
severity: [critical/high/medium/low]
error_pattern: "[regex pattern to detect]"
created_from_session: "YYYY-MM-DD-[context]"
occurrence_count: 1
---

# [Mistake Name]

## The Mistake
[What went wrong]

## Bad Pattern
[Code example to avoid]

## Correct Pattern
[Code example of the fix]

## Detection
- Regex: [pattern]
- Risk score: [0.0-1.0]

## When This Happened
- **Project**: [name]
- **Date**: [date]
- **Impact**: [what went wrong]
- **Debugging Time**: [how long it took]
```

## Output Format

When running `/lesson-check`, produce:

```markdown
## Session Reflection: [Date]

### What Happened
[Brief summary of session activities]

### Lessons Identified

#### Level Ups
1. **[Title]**: [Description]
   - Confidence: [High/Medium/Low]
   - Scope: [Global/Project-specific]
   - Action: [Log to ledger / Create pattern rule]

#### Red Flags
1. **[Title]**: [Description]
   - Severity: [High/Medium/Low]
   - Pattern: [Regex or description]
   - Action: [Log to ledger / Create never-again rule]

### Updates Made
- [ ] Growth ledger updated with [N] entries
- [ ] Created golden pattern: [name] (if applicable)
- [ ] Created never-again rule: [name] (if applicable)

### Reflection Questions for Next Session
1. [Question to keep in mind]
2. [Another question]
```

## Integration with Growth Ledger

After identifying lessons:
1. Use Edit tool to add entries to `~/.claude/growth_ledger.md`
2. Place Level Ups after the "## Level Ups" section header
3. Place Red Flags after the "## Red Flags" section header
4. Add Error Log entries if pattern violations occurred

## Tips for Effective Reflection

- Be specific: "API error handling" > "error handling"
- Include context: When, where, what project
- Note the cost: How much time was lost to mistakes
- Connect patterns: Link to similar past issues
- Think prevention: How could this be caught earlier next time?
