FROM python:3.12-slim AS builder

WORKDIR /build
RUN pip install --no-cache-dir build
COPY pyproject.toml .
COPY src/ ./src/
RUN python -m build --wheel --outdir /dist

FROM python:3.12-slim AS runtime

WORKDIR /app
COPY --from=builder /dist/*.whl /tmp/
RUN pip install --no-cache-dir /tmp/*.whl && rm -rf /tmp/*.whl

EXPOSE 8000
CMD ["uvicorn", "orders_app.main:app", "--host", "0.0.0.0", "--port", "8000"]
