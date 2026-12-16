FROM python:3.14-slim

LABEL authors="Nikiforos Rodopoulos"

ENV FLASK_HOST=0.0.0.0

WORKDIR /url_shortener_flask_app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5002

CMD ["gunicorn", "-w", "2", "-b", "0.0.0.0:5002", "url_shortener_flask_app:app"]
