# Installation Guide

StudyShare is a Flask + SQLite web app. It runs on port **8000**.

## Requirements

- **Docker** (Option A), or
- **Python 3.11+** and `pip` (Option B)

## Option A: Docker Compose

```bash
git clone https://github.com/MargulanYe/studyshare.git
cd studyshare
docker compose up --build
```

Open <http://localhost:8000>.

- Run in the background: `docker compose up -d --build`
- Stop: `docker compose down`
- Stop and delete all stored data: `docker compose down -v`

The SQLite database lives in the `studyshare-data` Docker volume (mounted at `/app/instance`), so your data persists between restarts.

## Option B: Local Python (virtual environment)

```bash
git clone https://github.com/MargulanYe/studyshare.git
cd studyshare
python -m venv venv
```

Activate the environment:

- Windows (PowerShell): `venv\Scripts\activate`
- macOS / Linux: `source venv/bin/activate`

Then:

```bash
pip install -r requirements.txt
python app.py
```

Open <http://localhost:8000>. On first start the database is created at `instance/studyshare.db` and filled with demo materials and planner tasks.

## Configuration (optional)

Copy `.env.example` to `.env` to override defaults.

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Flask secret key. **Change it in production.** |
| `DATABASE_URL` | SQLite location, for example `sqlite:///instance/studyshare.db` |

With Docker Compose you can set the key like this:

```bash
SECRET_KEY=my-long-random-value docker compose up --build
```

## Running the tests

```bash
pip install -r requirements-dev.txt
pytest
```

Tests also run automatically on every push and pull request through GitHub Actions (`.github/workflows/ci.yml`).

## Useful pages

| URL | Description |
|---|---|
| `/` | Study Materials Hub |
| `/upload` | Share a new material |
| `/planner` | Collaborative Study Planner |
| `/moderation` | Moderation queue |
| `/privacy` | Privacy summary |
| `/export/json`, `/export/csv` | Open data export |

## Troubleshooting

- **Port 8000 is already in use:** stop the other program, or change the left side of `"8000:8000"` in `docker-compose.yml` (for example `"8080:8000"`).
- **`docker: command not found`:** install Docker Desktop and restart the terminal.
- **Want a fresh database:** with Docker run `docker compose down -v`; locally delete `instance/studyshare.db`.
