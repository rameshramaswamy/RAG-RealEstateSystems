FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .

# Install dependencies (Torch is large, so this takes a moment)
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Pre-download the embedding model during build to speed up startup
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]