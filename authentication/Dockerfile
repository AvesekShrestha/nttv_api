FROM python:3.14-slim

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

COPY pyproject.toml uv.lock README.md ./

RUN uv sync --frozen --no-install-project

COPY src/ ./src/

COPY alembic.ini ./
COPY alembic/ ./alembic/

CMD ["uv", "run", "uvicorn", "src.authentication.main:app", "--host", "0.0.0.0", "--port", "8001"]
