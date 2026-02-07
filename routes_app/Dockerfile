FROM python:3.11-slim

RUN apt-get update && \
    apt-get install -y gcc libpq-dev && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

COPY Pipfile ./
RUN pip install --no-cache-dir pipenv && pipenv lock && pipenv install --system --deploy

COPY . .

EXPOSE 3003

ENV FLASK_APP=src/app.py
ENV PYTHONPATH=src

CMD ["pipenv", "run", "flask", "run", "--host=0.0.0.0", "--port=3002"]