FROM python:3.14-slim

LABEL authors="Nikiforos Rodopoulos"

ENV FLASK_HOST=0.0.0.0

WORKDIR /url_shortener_flask_app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5002

CMD ["python3", "url_shortener_flask_app.py"]
