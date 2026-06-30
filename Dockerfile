# =====================================================================
# Stage 1: Build stage to compile dependencies (Legacy Engine Friendly)
# =====================================================================
FROM ghcr.io/astral-sh/uv:python3.12-alpine AS builder

WORKDIR /app

# Enable bytecode compilation for faster execution inside the container
ENV UV_COMPILE_BYTECODE=1

# Copy only dependency management files first to utilize Docker layer caching
COPY pyproject.toml uv.lock ./

# Install dependencies cleanly without creating a local virtual environment project
RUN uv sync --frozen --no-install-project --no-dev

# =====================================================================
# Stage 2: Final runtime stage
# =====================================================================
FROM python:3.12-alpine

WORKDIR /app

# Performance & Logging Configurations
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/app/.venv/bin:$PATH"

# Security: Create a non-privileged system user
RUN addgroup -S appgroup && adduser -S appuser -G appgroup

# Copy the pre-installed packages and virtual environment from the builder stage
COPY --from=builder /app/.venv /app/.venv

# Ensure the virtual environment binaries are in the system environment PATH
ENV PATH="/app/.venv/bin:$PATH"

# Copy source files and transfer ownership to the app user
COPY --chown=appuser:appgroup app/ /app/

# Security: Drop root privileges entirely
USER appuser

# Expose FastAPI's default internal network port
EXPOSE 8000

# 6. Infrastructure: Add a container healthcheck (requires 'curl' or standard python verification)
# This hits your app's health/readiness endpoint every 30 seconds to ensure it's responsive.
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/v1/hello', timeout=5)"

# Run the production ASGI server (Uvicorn)
# Since main.py is copied directly into /app, uvicorn finds it as "main:app"
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]