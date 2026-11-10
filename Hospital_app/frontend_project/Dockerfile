FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# run as a normal user, not root
RUN useradd --create-home appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

# apply migrations, collect static files, then serve over HTTPS
CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py collectstatic --noinput && gunicorn frontend_project.wsgi:application --bind 0.0.0.0:8000 --workers 3 --certfile /.certs/localhost+2.pem --keyfile /.certs/localhost+2-key.pem"]
