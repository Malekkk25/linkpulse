# Small official Python image
FROM python:3.13-slim
WORKDIR /app
# Install libraries first so Docker can reuse this layer
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY main.py observability.py ./
# Run as a normal user, not admin (security)
RUN useradd -m appuser
USER appuser
EXPOSE 8000
CMD ["fastapi", "run", "main.py", "--port", "8000"]