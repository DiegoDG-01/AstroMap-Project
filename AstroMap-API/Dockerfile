FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim
LABEL authors="DiegoDG"

WORKDIR /app

EXPOSE 8000

COPY pyproject.toml .
COPY uv.lock .
COPY src/ ./

RUN uv venv
RUN uv sync --frozen --no-cache

CMD ["/app/.venv/bin/uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]