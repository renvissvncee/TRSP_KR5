# FastAPI Tasks API

## Create virtual environment

```bash
python -m venv .venv
```

## Install dependencies

```bash
pip install -r requirements.txt
```

## Run application

```bash
uvicorn app.main:app --reload
```

## Run tests

```bash
pytest
```

## Run Docker

```bash
docker compose up --build
```