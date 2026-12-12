FROM node:20-bookworm-slim AS frontend-build
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim
WORKDIR /app
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --frozen --no-dev
COPY backend/ ./backend/
COPY data/ ./data/
COPY --from=frontend-build /frontend/dist ./frontend/dist/
WORKDIR /app/backend
ENV DATABASE_URL=sqlite:///../data/chitfund.db
ENV PYTHONUNBUFFERED=1
EXPOSE 8000
CMD ["sh", "-c", "uv run --frozen python seed.py && uv run --frozen uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
