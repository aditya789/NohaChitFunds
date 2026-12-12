FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev
COPY . ./
ENV DATABASE_URL=sqlite:///./data/chitfund.db
EXPOSE 8000
CMD ["sh", "-c", "uv run --frozen python seed.py && uv run --frozen uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
