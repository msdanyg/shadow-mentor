---
name: python-patterns
category: golden-pattern
priority: high
applies_to: ["*.py"]
last_updated: 2025-01-17
confidence: 85
---

# Python Golden Patterns

Preferred approaches for Python development.

## Error Handling

### Use specific exception types

```python
# Bad - catches everything
try:
    result = process_data(data)
except Exception:
    log.error("Something went wrong")

# Good - catches what you expect
try:
    result = process_data(data)
except ValueError as e:
    log.error(f"Invalid data format: {e}")
except ConnectionError as e:
    log.error(f"Network issue: {e}")
    raise  # Re-raise if you can't handle it
```

### Context managers for resources

```python
# Good - automatic cleanup
with open('file.txt', 'r') as f:
    content = f.read()

# For custom resources
from contextlib import contextmanager

@contextmanager
def database_connection():
    conn = create_connection()
    try:
        yield conn
    finally:
        conn.close()

with database_connection() as conn:
    conn.execute(query)
```

## Type Hints

### Use type hints for function signatures

```python
from typing import Optional, List, Dict

def process_users(
    users: List[Dict[str, str]],
    active_only: bool = True
) -> Optional[List[str]]:
    """Process users and return their names."""
    if not users:
        return None

    result = []
    for user in users:
        if active_only and not user.get('active'):
            continue
        result.append(user['name'])

    return result if result else None
```

### Use dataclasses for structured data

```python
from dataclasses import dataclass
from typing import Optional

@dataclass
class User:
    id: str
    name: str
    email: str
    active: bool = True
    avatar_url: Optional[str] = None

# Automatic __init__, __repr__, __eq__
user = User(id="123", name="Alice", email="alice@example.com")
```

## List/Dict Operations

### Use comprehensions for transformations

```python
# Good - clear and Pythonic
names = [user.name for user in users if user.active]

# Readable dict comprehension
user_by_id = {user.id: user for user in users}
```

### Use itertools for complex iterations

```python
from itertools import groupby, chain

# Group items
sorted_users = sorted(users, key=lambda u: u.department)
by_department = {
    dept: list(group)
    for dept, group in groupby(sorted_users, key=lambda u: u.department)
}

# Flatten nested lists
all_items = list(chain.from_iterable(nested_lists))
```

## Path Handling

### Use pathlib instead of os.path

```python
from pathlib import Path

# Good - object-oriented and cross-platform
config_path = Path.home() / ".config" / "app" / "settings.json"

if config_path.exists():
    content = config_path.read_text()

# Create parent directories
output_path = Path("data/output/results.json")
output_path.parent.mkdir(parents=True, exist_ok=True)
output_path.write_text(json.dumps(data))
```

## Logging

### Use structured logging

```python
import logging

# Set up at module level
logger = logging.getLogger(__name__)

def process_order(order_id: str, user_id: str):
    logger.info(
        "Processing order",
        extra={"order_id": order_id, "user_id": user_id}
    )

    try:
        # ... process ...
        logger.info("Order completed", extra={"order_id": order_id})
    except Exception as e:
        logger.exception(
            "Order failed",
            extra={"order_id": order_id, "error": str(e)}
        )
        raise
```

## Why These Patterns Work

- **Specific exceptions**: Makes debugging easier, prevents swallowing errors
- **Context managers**: Guarantees cleanup even with exceptions
- **Type hints**: Catches bugs before runtime, improves IDE support
- **Comprehensions**: More readable and often faster than loops
- **Pathlib**: Cross-platform, cleaner API than os.path
