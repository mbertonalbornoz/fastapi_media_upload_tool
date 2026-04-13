# Snaply API + Frontend

`api_dev` is a small social feed project with:

- a **FastAPI backend** for auth and posts
- a **Streamlit frontend** for login, upload, and feed browsing
- a **SQLite database** for local development

## Features

- JWT authentication with `fastapi-users`
- Image/video upload flow (ImageKit integration)
- Feed endpoint with ownership metadata
- Delete-your-own-post behavior
- Unit tests for all scripts under `app/`

## Tech Stack

- Python 3.12+
- FastAPI
- SQLAlchemy (async)
- Streamlit
- ImageKit SDK
- Pytest

## Project Structure

```text
api_dev/
├── app/
│   ├── app.py          # FastAPI routes (`/upload`, `/feed`, `/posts/{id}`)
│   ├── db.py           # SQLAlchemy models/session setup
│   ├── users.py        # fastapi-users auth config
│   ├── schemas.py      # Pydantic schemas
│   ├── images.py       # ImageKit client setup
│   └── frontend.py     # Streamlit UI
├── test/
│   ├── conftest.py
│   └── app/            # Unit tests for each module in `app/`
├── main.py             # Uvicorn runner
├── pyproject.toml
└── db.db               # Local SQLite database (generated at runtime)
```

## Prerequisites

- Python `>=3.12`
- `uv` (recommended) or `pip`

## Environment Variables

Create a `.env` file in the repository root:

```env
SECRET=your-jwt-secret
IMAGEKIT_PRIVATE_KEY=your-imagekit-private-key
IMAGEKIT_URL=your-imagekit-url
```

Notes:

- `SECRET` is required by `app/users.py`.
- `IMAGEKIT_PRIVATE_KEY` is required by `app/images.py`.
- `IMAGEKIT_URL` is read by the project (keep it set for completeness).

## Installation

### Option 1: with `uv` (recommended)

```zsh
cd /Users/maxibertonalbornoz/Documents/Python/api_dev
uv sync
```

### Option 2: with `pip`

```zsh
cd /Users/maxibertonalbornoz/Documents/Python/api_dev
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Run the Backend (FastAPI)

```zsh
cd /Users/maxibertonalbornoz/Documents/Python/api_dev
python main.py
```

Backend will start on `http://localhost:8000`.

Docs:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Run the Frontend (Streamlit)

In a second terminal:

```zsh
cd /Users/maxibertonalbornoz/Documents/Python/api_dev
streamlit run app/frontend.py
```

The frontend targets `API_BASE = http://localhost:8000` (defined in `app/frontend.py`).

## Run Tests

```zsh
cd /Users/maxibertonalbornoz/Documents/Python/api_dev
pytest -q
```

## Common Development Workflow

```zsh
# terminal 1
python main.py

# terminal 2
streamlit run app/frontend.py

# terminal 3
pytest -q
```

## Troubleshooting

- `SECRET environment variable is not set`
  - Ensure `.env` exists and includes `SECRET`.
- Upload errors from ImageKit
  - Verify `IMAGEKIT_PRIVATE_KEY` value.
- Frontend cannot reach backend
  - Ensure FastAPI is running at `http://localhost:8000`.

## License

Add your preferred license (for example, MIT) before publishing.

