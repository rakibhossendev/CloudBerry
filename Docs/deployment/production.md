# Production Deployment

Do **not** use `app.run()` in production. `app.run()` starts Flask's single-process development server.

## WSGI Deployment with Gunicorn (Linux / macOS)

`CloudBerry` implements the WSGI callable interface (`__call__`), so Gunicorn can serve `app` directly:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 myapp:app
```

## WSGI Deployment with Waitress (Windows / Cross-Platform)

```bash
pip install waitress
waitress-serve --host=0.0.0.0 --port=8000 myapp:app
```

## Production Checklist

1. Set `debug=False` (the default).
2. Load `secret_key` from an environment variable, never hardcode secrets.
3. Set an appropriate `max_content_length` to protect against oversized payloads.
4. Run behind a reverse proxy (such as Nginx or Caddy) with TLS enabled.
