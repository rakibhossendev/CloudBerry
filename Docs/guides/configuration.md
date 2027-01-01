# Configuration

Pass configuration as keyword arguments or a dictionary to `CloudBerry`:

```python
from cloudberry import CloudBerry

app = CloudBerry(
    __name__,
    config={
        "env": "production",
        "debug": False,
        "secret_key": "replace-with-env-var",
        "max_content_length": 1_048_576,
    },
)
```

## Supported Keys

- `env`: `"production"` (default), `"development"`, or `"testing"`.
- `debug`: `bool` (default `False`).
- `testing`: `bool` (default `False`).
- `secret_key`: `str | None` (default `None`).
- `max_content_length`: positive `int` in bytes (default `1_048_576`, 1 MB).
- `json_sort_keys`: `bool` (default `False`).

Invalid configuration values raise `ConfigurationError` immediately at startup.
