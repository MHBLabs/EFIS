ARG PYTHON_IMAGE=python:3.12-slim-bookworm
FROM ${PYTHON_IMAGE}
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app/backend
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r /app/requirements.txt && useradd --create-home efis
COPY backend/ ./
USER efis
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
