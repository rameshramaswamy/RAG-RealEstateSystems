# Stage 1: Builder
FROM python:3.11-slim as builder

WORKDIR /app
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Stage 2: Runtime
FROM python:3.11-slim

WORKDIR /app
ENV PYTHONPATH=/app

# Create non-root user
RUN addgroup --system kairos && adduser --system --group kairos

# Copy from builder
COPY --from=builder /root/.local /home/kairos/.local
COPY . .

# Set ownership and permissions
RUN chown -R kairos:kairos /app
USER kairos
ENV PATH=/home/kairos/.local/bin:$PATH

# Expose port
EXPOSE 8000

# Start Gunicorn with Uvicorn workers
CMD ["gunicorn", "app.main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "-b", "0.0.0.0:8000"]