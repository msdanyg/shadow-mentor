# Socratic Reflection Questions

A curated collection of questions for session reflection and lesson extraction.

## For Debugging Sessions

### Understanding the Problem
1. "What was your initial hypothesis about the bug?"
2. "Where did the actual bug differ from your assumption?"
3. "What symptom led you to the root cause?"
4. "What was the first thing that didn't behave as expected?"

### Learning from the Fix
5. "How could you have found this faster?"
6. "What tool or technique would have helped?"
7. "What assumptions did you make that were wrong?"
8. "If you saw this symptom again, what would you check first?"

### Prevention
9. "Could this bug have been caught by a test?"
10. "What input validation would have prevented this?"
11. "Should this become a never-again pattern?"

## For Architectural Decisions

### Understanding Trade-offs
1. "What trade-offs did you consider?"
2. "Why did you reject the alternatives?"
3. "What would make you revisit this decision?"
4. "What's the cost of being wrong?"

### Future Impact
5. "How does this affect future changes?"
6. "What becomes harder because of this choice?"
7. "What becomes easier?"
8. "In 6 months, what will you wish you had done differently?"

### Patterns
9. "Have we made similar decisions before?"
10. "Is this consistent with our other architectural choices?"
11. "Should this be documented as a golden pattern?"

## For Pattern Recognition

### Identifying Patterns
1. "Have we seen something similar before?"
2. "What makes this situation unique?"
3. "Could this become a recurring issue?"
4. "What's the underlying pattern, not just the surface symptom?"

### Classifying Patterns
5. "Is this a golden pattern (to follow) or never-again (to avoid)?"
6. "How confident are we in this classification?"
7. "Does this apply to all projects or just this one?"
8. "What regex could detect this pattern?"

### Connecting Patterns
9. "What other patterns does this relate to?"
10. "Is this a symptom of a larger pattern?"
11. "What patterns does this conflict with?"

## For Skill Assessment

### What Was Learned
1. "What did you learn that you didn't know before?"
2. "What technique improved during this session?"
3. "What concept clicked that was confusing before?"

### Confidence Check
4. "What confidence level do you have in this solution?"
5. "Where do you still have uncertainty?"
6. "What would help you solidify this knowledge?"

### Transfer
7. "How does this apply to other projects?"
8. "What's the generalized lesson?"
9. "Who else might benefit from learning this?"

## For Time/Effort Analysis

### Understanding Time Spent
1. "What took longer than expected?"
2. "What was faster than expected?"
3. "Where did you get stuck?"
4. "What unblocked you?"

### Optimization
5. "What could be automated?"
6. "What CLI shortcut would have helped?"
7. "What documentation would have saved time?"
8. "What's a 3-step process that should be 1 step?"

## For Mistakes and Recovery

### Understanding the Mistake
1. "What was the mistake?"
2. "When did you realize something was wrong?"
3. "What was the root cause?"
4. "What assumptions led to this?"

### Preventing Recurrence
5. "How can this be detected automatically?"
6. "What guardrail would catch this?"
7. "Should this trigger an interruption warning?"
8. "What severity should this have?"

### Recovery
9. "How did you recover?"
10. "What was the impact?"
11. "What would have made recovery easier?"

## Quick Reflection Checklist

At the end of any session, ask:

- [ ] **What worked well?** (potential golden pattern)
- [ ] **What didn't work?** (potential never-again)
- [ ] **What surprised me?** (gap in knowledge)
- [ ] **What would I do differently?** (lesson learned)
- [ ] **What should I remember next time?** (ledger entry)

## Socratic Question Levels (1-8)

Use appropriate depth based on the situation:

| Level | Type | Example | When to Use |
|-------|------|---------|-------------|
| 1 | Clarifying | "What do you mean by X?" | Starting point |
| 2 | Probing Assumptions | "Why do you assume that?" | Challenge beliefs |
| 3 | Probing Evidence | "What evidence supports this?" | Verify claims |
| 4 | Alternative Viewpoints | "What if we tried Y instead?" | Expand options |
| 5 | Implications | "If we do X, what happens to Y?" | Trace consequences |
| 6 | Meta-Questions | "Why is this the right question?" | Reflect on process |
| 7 | Pattern Recognition | "Does this remind you of Z?" | Connect experiences |
| 8 | Action Planning | "What's our first step?" | Move to action |

For recurring issues, escalate through levels. A first-time issue might get Level 2-3 questions. A third occurrence should get Level 6-8 questions to address the systemic problem.
