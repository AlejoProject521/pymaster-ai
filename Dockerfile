FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1     PYTHONUNBUFFERED=1     PORT=7860

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY core ./core
COPY static ./static

EXPOSE 7860

CMD ["sh", "-c", "python app.py --host 0.0.0.0 --port ${PORT:-7860} --no-browser"]
