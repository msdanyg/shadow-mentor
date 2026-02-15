# Shadow Mentor

A meta-system that enhances Claude Code with persistent developer mentoring capabilities. This is not a traditional codebase - it's a distributed configuration system that gives Claude Code memory of past lessons and the ability to prevent repeated mistakes.

## System Architecture

Shadow Mentor consists of configuration files and knowledge bases distributed across `~/.claude/`:

```
~/.claude/
├── mentor-config.yaml      # Core configuration
├── growth_ledger.md        # Learning history and error log
├── rules/
│   ├── mentor-persona.md   # Behavioral directives
│   ├── golden-patterns/    # Preferred approaches to follow
│   │   ├── typescript.md
│   │   └── python.md
│   └── never-again/        # Mistakes to avoid (with detection patterns)
│       └── async-await-traps.md
└── commands/
    └── lesson-check.md     # Session reflection skill
```

## Core Components

### Configuration (`~/.claude/mentor-config.yaml`)

Controls all mentor behavior:
- **Risk thresholds**: auto_approve (0.3), review (0.6), block (0.8)
- **Interruption settings**: Whether to pause on pattern violations
- **Socratic mode**: Ask questions instead of giving direct instructions
- **Integration toggles**: Obsidian vault sync, lesson harvesting

### Golden Patterns (`~/.claude/rules/golden-patterns/`)

Best practices documented with:
- Code examples showing preferred approaches
- Explanation of why patterns work
- Related patterns and cross-references

Current patterns: TypeScript type safety, Python error handling, async patterns

### Never-Again Rules (`~/.claude/rules/never-again/`)

Mistakes to avoid, each with:
- YAML frontmatter including `error_pattern` regex for detection
- Bad pattern (what NOT to do)
- Good pattern (what TO do instead)
- Historical context (when this burned us)

Current rules: async-await-traps (forEach/map with async)

### Growth Ledger (`~/.claude/growth_ledger.md`)

Persistent learning log containing:
- **Level Ups**: New insights and skills acquired
- **Red Flags**: Recurring issues being monitored
- **Weekly Summary**: Periodic progress reflection
- **Error Log**: Structured JSON records of violations

### Mentor Persona (`~/.claude/rules/mentor-persona.md`)

Defines how Claude Code behaves as a mentor:
- Uses "we" language (shared history)
- Asks Socratic questions (8 levels of depth)
- References past lessons by date
- Interrupts on never-again patterns

## Adding New Rules

### Golden Pattern

1. Create file in `~/.claude/rules/golden-patterns/[name].md`
2. Include YAML frontmatter with `category: golden-pattern`
3. Document when to use, code examples, and why it works

### Never-Again Rule

1. Create file in `~/.claude/rules/never-again/[name].md`
2. Include YAML frontmatter:
   ```yaml
   ---
   category: never-again
   severity: high  # critical|high|medium|low
   error_pattern: "regex for detection"
   ---
   ```
3. Document bad pattern, good pattern, and when this happened

## Risk Scoring System

Severity weights (configurable in mentor-config.yaml):
| Severity | Weight | Action |
|----------|--------|--------|
| Critical | 1.0 | Block |
| High | 0.8 | Block (>0.8) or Warn |
| Medium | 0.5 | Warn |
| Low | 0.3 | Note |

Thresholds:
- **< 0.3**: Auto-approve with minor note
- **0.3-0.6**: Warn prominently
- **0.6-0.8**: Strong warning
- **> 0.8**: Block and require review

## MCP Integrations

This project enables these MCP servers (see `.claude/settings.local.json`):
- **obsidian-semantic**: Vault operations, file management, semantic search
- **smart-connections**: Find related notes via embeddings
- **granola-mcp**: Meeting transcripts and notes

## Commands

### `/lesson-check`

Session reflection skill for extracting learnings. Use:
- At the end of sessions
- After debugging difficult issues
- When pattern violations were caught
- When insights should be captured

Invokes analysis of the current session and updates the growth ledger.

## How It Works

1. **PreToolUse hooks** check code against never-again patterns before Write/Edit
2. **Mentor persona instructions** (loaded via global CLAUDE.md) guide Claude's behavior
3. **Growth ledger** provides historical context for interventions
4. **Lesson-check skill** captures new learnings at session end

## Files in This Directory

- `CLAUDE.md` - This documentation
- `.claude/settings.local.json` - Project-specific MCP server configuration

The actual system files live in `~/.claude/` to persist across all Claude Code sessions.
