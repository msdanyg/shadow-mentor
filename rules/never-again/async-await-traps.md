---
name: async-await-traps
category: never-again
severity: medium
error_pattern: "\\.forEach\\s*\\(\\s*async"
applies_to: ["*.ts", "*.tsx", "*.js", "*.jsx"]
created_from_session: "2025-01-17-shadow-mentor-init"
occurrence_count: 0
last_updated: 2025-01-17
---

# Async/Await Traps

Common mistakes with async/await that cause silent failures.

## The Mistake

Using `await` inside `.forEach()` or `.map()` without understanding that:
- `forEach` ignores async callbacks - it doesn't wait
- `map` returns an array of Promises, not resolved values

### Bad Pattern 1: forEach with async

```javascript
// BROKEN - forEach ignores async, doesn't wait
items.forEach(async (item) => {
  await processItem(item);  // NOT AWAITED BY FOREACH
});
console.log('Done');  // Runs IMMEDIATELY, not after processing!
```

### Bad Pattern 2: map without Promise.all

```javascript
// BROKEN - creates promises but doesn't await them
const results = items.map(async (item) => {
  return await processItem(item);
});
console.log(results);  // Array of Promises, not results!
```

## Correct Patterns

### Option 1: Promise.all with map (parallel)

```javascript
// CORRECT - runs all in parallel, waits for all
const results = await Promise.all(
  items.map(async (item) => {
    return await processItem(item);
  })
);
console.log('Done');  // Actually waits
console.log(results); // Array of resolved values
```

### Option 2: for...of (sequential)

```javascript
// CORRECT - runs one at a time, in order
for (const item of items) {
  await processItem(item);
}
console.log('Done');  // Actually waits
```

### Option 3: for...of with accumulation

```javascript
// CORRECT - sequential with results
const results = [];
for (const item of items) {
  const result = await processItem(item);
  results.push(result);
}
```

### Option 4: Promise.allSettled (parallel, fault-tolerant)

```javascript
// CORRECT - parallel, continues even if some fail
const results = await Promise.allSettled(
  items.map(async (item) => processItem(item))
);

// Check results
results.forEach((result, i) => {
  if (result.status === 'fulfilled') {
    console.log(`Item ${i}: ${result.value}`);
  } else {
    console.error(`Item ${i} failed: ${result.reason}`);
  }
});
```

## Detection

The error pattern regex detects:
- `forEach` followed by `async`
- `map` followed by `async` (without Promise.all)
- `await` followed by `.forEach(` or `.map(`

Risk score: **0.8** (high - often causes silent failures)

## Why This Is Dangerous

1. **Silent failures**: Code appears to work but doesn't wait
2. **Race conditions**: Operations complete in unpredictable order
3. **Hard to debug**: No errors thrown, just wrong behavior
4. **Intermittent**: May work sometimes if operations are fast enough

## When This Happened

- **Initial occurrence**: Added during Shadow Mentor initialization
- **Pattern source**: Common JavaScript pitfall documented in many resources
- **Impact**: Can cause data corruption, incomplete operations, race conditions

## Related Patterns

- See `golden-patterns/typescript.md` for async best practices
- Related trap: Not handling Promise rejections in parallel operations
