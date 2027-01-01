# Testing & Contributing

## Testing Your CloudBerry Application

Use `app.test_client()` to send simulated HTTP requests in `pytest`:

```python
def test_health():
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
```

## Running the Framework Test Suite

From the repository root:

```bash
pytest -v
```
