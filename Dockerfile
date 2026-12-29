FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock* ./
RUN uv sync --frozen --no-dev || uv pip install --system --no-cache-dir pydantic

COPY app ./app
COPY infra ./infra
COPY main.tf ./main.tf

RUN useradd --create-home --shell /bin/bash appuser && chown -R appuser:appuser /app
USER appuser

ENTRYPOINT ["python3", "-m", "app.cli"]
CMD ["Check budget for 2 days", "--destination", "Seoul", "--days", "2"]
