---
name: typescript-patterns
category: golden-pattern
priority: high
applies_to: ["*.ts", "*.tsx"]
last_updated: 2025-01-17
confidence: 85
---

# TypeScript Golden Patterns

Preferred approaches for TypeScript development.

## Type Safety

### Prefer `unknown` over `any` for external data

```typescript
// Bad
function parseJSON(json: string): any {
  return JSON.parse(json);
}

// Good
function parseJSON(json: string): unknown {
  return JSON.parse(json);
}

// Then narrow the type
const data = parseJSON(input);
if (isUser(data)) {
  console.log(data.name);
}
```

### Use discriminated unions for state machines

```typescript
// Good - compiler enforces handling all cases
type RequestState =
  | { status: 'idle' }
  | { status: 'loading' }
  | { status: 'success'; data: User }
  | { status: 'error'; error: Error };

function handleState(state: RequestState) {
  switch (state.status) {
    case 'idle': return 'Not started';
    case 'loading': return 'Loading...';
    case 'success': return state.data.name;
    case 'error': return state.error.message;
  }
}
```

## Error Handling

### Result types over throwing

```typescript
// Good - explicit error handling at call site
type Result<T, E = Error> =
  | { ok: true; data: T }
  | { ok: false; error: E };

async function fetchUser(id: string): Promise<Result<User>> {
  try {
    const response = await fetch(`/api/users/${id}`);
    if (!response.ok) {
      return { ok: false, error: new Error(`HTTP ${response.status}`) };
    }
    const data = await response.json();
    return { ok: true, data };
  } catch (error) {
    return { ok: false, error: error as Error };
  }
}

// Usage
const result = await fetchUser('123');
if (result.ok) {
  console.log(result.data.name);
} else {
  console.error(result.error.message);
}
```

## Async Patterns

### Use AbortController for cancellable operations

```typescript
// Good - can be cancelled
async function fetchWithTimeout(url: string, timeout: number): Promise<Response> {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeout);

  try {
    const response = await fetch(url, { signal: controller.signal });
    return response;
  } finally {
    clearTimeout(timeoutId);
  }
}
```

### Prefer async/await over raw promises

```typescript
// Bad - callback hell
function getData() {
  return fetch('/api/data')
    .then(res => res.json())
    .then(data => processData(data))
    .then(result => saveResult(result))
    .catch(err => handleError(err));
}

// Good - linear, readable flow
async function getData() {
  try {
    const res = await fetch('/api/data');
    const data = await res.json();
    const result = await processData(data);
    await saveResult(result);
  } catch (err) {
    handleError(err);
  }
}
```

## Null Safety

### Use optional chaining and nullish coalescing

```typescript
// Good
const name = user?.profile?.name ?? 'Anonymous';

// Instead of
const name = user && user.profile && user.profile.name ? user.profile.name : 'Anonymous';
```

### Prefer explicit null checks for clarity

```typescript
// When null has meaning, be explicit
function getUser(id: string): User | null {
  const user = database.find(id);
  if (!user) return null;
  return user;
}
```

## Why These Patterns Work

- **Type safety**: Catches bugs at compile time instead of runtime
- **Explicit errors**: Forces callers to handle error cases
- **Cancellation**: Prevents memory leaks and race conditions
- **Readability**: Linear code flow is easier to understand and debug
