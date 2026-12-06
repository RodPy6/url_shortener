# URL Shortener

A URL shortener for logged-in users of **[nikiforos.vip](https://nikiforos.vip)**, with optional password-protected links.

I searched for projects that teach the principles you need to be "job ready", and a URL shortener was one of them. Building one that I can also use as a clipboard, and hiding a URL behind a password-protected short link, seemed like a nice addition to a simple project.


![URL shortener](screenshots/shorties.png)

## Features

- **Short links** for any `http`/`https` URL, each with a name for easy management
- **Password-protected links**: the app generates a strong random password, shows it **once**, and stores only its bcrypt hash
- **Limited access attempts** for protected links: each wrong password uses up one attempt (or leave it unlimited)
- **Per-user link list**: users only see and delete their own links
- Login through the platform's shared [Auth](https://github.com/RodPy6/Auth) session; short links themselves are public, so anyone with the link can use it

## Security decisions

| Risk | How it's handled |
|---|---|
| Guessable short links | Codes come from `secrets.token_urlsafe(6)` (cryptographically random), with retry on the rare collision |
| Stolen database | Link passwords are random 32-byte tokens, stored only as bcrypt hashes, and shown to the user once |
| Abuse of the redirect (open redirect to internal services, loops) | Every URL is validated before saving: only `http`/`https`, only ports 80/443, no `user:pass@` credentials, no `localhost` or the site's own domain, and IP addresses must be public (no private, loopback or multicast ranges) |
| Malformed or malicious input | Length limits, forbidden characters (`<>"'` and whitespace), domain format check with punycode (IDN) support |
| Users reading other users' links | Every query filters by the logged-in `user_id` |
| Orphan data | Links reference the user in the Auth database with `ON DELETE CASCADE`, and the app exposes an erase endpoint used by Auth during account deletion |

## How a protected link works

1. A user creates a protected link and chooses how many wrong attempts are allowed.
2. The app generates a random password, hashes it with bcrypt, and shows it once.
3. Anyone opening the short link gets a password form instead of a redirect.
4. A correct password redirects to the original URL; a wrong one uses up one attempt.

## Project structure

```
url_shortener_flask_app.py  Routes: dashboard, create/delete links, redirect, password check
brain.py                    Link creation and listing logic
url_shortener_db.py         Database queries
security.py                 bcrypt hashing and checks
validators.py               URL, id and text validation
central_intelligence.py     Shared platform settings (theme)
set_up.py                   Creates the tables
exceptions.py               Custom exceptions mapped to Flask error handlers
nikiforos_i18n.py           Greek / English translations shared across the platform
```

## Running it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

set -a && . ./.env && set +a
python set_up.py
gunicorn -w 2 -b 127.0.0.1:5002 url_shortener_flask_app:app
```

### Environment variables

| Variable | Purpose |
|---|---|
| `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` | URL shortener database |
| `CENTRAL_DB_HOST`, `CENTRAL_DB_NAME` | Shared platform settings |
| `AUTH_DB_NAME` | Auth database, referenced by the foreign key |
| `FLASK_SECRET_KEY`, `SESSION_COOKIE_DOMAIN` | Must match Auth, so the shared session cookie is accepted |
| `ACTIVE_DOMAIN` | Public base URL used to build the short links |
| `AUTH_REDIRECT_URL` | Where logged-out users are sent |

## Notes

- The frontend templates are generated with AI tools and are not part of this repository.
