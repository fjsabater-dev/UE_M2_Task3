# Twitch Preferences API

REST API to manage users and their favorite Twitch streamers and games, built with Django REST Framework and MySQL.

## Tech stack

- Python 3.14
- Django 5.2 LTS and Django REST Framework
- MySQL 8.0
- drf-spectacular (Swagger UI)
- pytest and pytest-django
- Twitch API
- Bruno

## Getting started

### 1. Set up the environment

```powershell
# Create and activate a virtual environment
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
python -m pip install -r requirements.txt
```

### 2. Create the database

Run this in MySQL Workbench with an administrator user, replacing `your_user` with an existing MySQL user (using `root` for the API is not recommended):

```sql
CREATE DATABASE twitch_django CHARACTER SET utf8mb4;

GRANT ALL PRIVILEGES ON twitch_django.* TO 'your_user'@'localhost';
GRANT ALL PRIVILEGES ON test_twitch_django.* TO 'your_user'@'localhost';
```

`test_twitch_django` is the temporary database used by the automated tests.

### 3. Configure the credentials

Copy `.env.template` to `.env` and fill in your values. `.env` is ignored by Git.

| Variable | Description |
|----------|-------------|
| `DJANGO_SECRET_KEY` | Django secret key, in single quotes |
| `DB_HOST` | MySQL host (usually `localhost`) |
| `DB_USER` | MySQL user |
| `DB_PASSWORD` | Password of that user |
| `DB_NAME` | Database name (`twitch_django`) |
| `TWITCH_CLIENT_ID` | Client ID of your Twitch app (dev.twitch.tv/console) |
| `TWITCH_CLIENT_SECRET` | Client Secret of your Twitch app |

Generate a secret key with:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### 4. Create the tables and run the API

```powershell
python manage.py migrate
python manage.py runserver
```

The API runs at `http://127.0.0.1:8000`. Interactive docs are at `/docs`.

## Testing

### Automated tests

```powershell
python -m pytest
```

### Manual tests with Bruno

1. Start the API.
2. Open the `bruno/TwitchAPI` folder as a collection in [Bruno](https://www.usebruno.com/) and select the `local` environment.
3. Run `CreateUser` and `CreatePreference`, and copy the returned ids to the `userId` and `preferenceId` variables.
4. Run the rest of the requests.

The collection contains no credentials: Twitch keys stay in `.env`.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | API information |
| GET | `/health` | Health check |
| GET | `/docs` | Swagger UI |
| GET | `/users` | List users |
| POST | `/users` | Create a user |
| GET | `/users/{id}` | Get a user |
| PUT | `/users/{id}` | Replace a user (all fields required) |
| PATCH | `/users/{id}` | Update some fields of a user |
| DELETE | `/users/{id}` | Delete a user and their preferences |
| GET | `/users/{user_id}/preferences` | List a user's preferences |
| POST | `/users/{user_id}/preferences` | Add a streamer or game that exists on Twitch |
| DELETE | `/users/{user_id}/preferences/{preference_id}` | Delete a preference |
| GET | `/users/{user_id}/streamers` | Live status of the user's favorite streamers |
| GET | `/twitch/streamers/{login}` | Streamer info and current stream |
| GET | `/twitch/games/{name}` | Game info |

### Error codes

| Code | Meaning |
|------|---------|
| 400 | Malformed JSON |
| 404 | User, preference, streamer or game not found |
| 409 | Username, email or preference already registered |
| 422 | Invalid or missing data |
| 500 | Twitch credentials not configured |
| 502 | Twitch failed or rejected our credentials |
| 504 | Twitch did not answer in time |

## Project structure

```
manage.py        # Django command-line tool
config/          # settings and main URLs
core/            # root and health endpoints, error handler
users/           # user and preference models, serializers, views and migrations
twitch/          # Twitch API client (token + requests) and endpoints
tests/           # automated tests
bruno/           # Bruno collection with the API requests
docs/img/        # screenshots used in the documentation
```

## Documentation

The project documentation is in [`TwitchDjangoAPI_Documentation.md`](TwitchDjangoAPI_Documentation.md) (written in Spanish). It explains the design decisions, the development of each branch, the tests, the conclusions and the use of AI.
