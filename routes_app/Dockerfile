FROM python:3.11-slim

WORKDIR /app

RUN python -m venv venv
COPY routes_app/src/requirements.txt .

RUN . venv/bin/activate && pip install --no-cache-dir -r requirements.txt

COPY . .
ENV PYTHONPATH=./
ENV FLASK_APP=app

CMD ["./venv/bin/python", "route_app/app.py", "--port", "3002"]