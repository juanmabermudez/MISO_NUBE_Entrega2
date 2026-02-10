FROM python:3.11-slim

WORKDIR /app

# Crear entorno virtual
RUN python -m venv venv
ENV PATH="/app/venv/bin:$PATH"

# Instalar dependencias
COPY src/requirements.txt .
RUN  pip install --upgrade pip &&pip install --no-cache-dir -r requirements.txt

# Copiar código (será sobrescrito en dev por el volumen)
COPY . .

EXPOSE 3003
ENV FLASK_APP=src/app.py
ENV PYTHONPATH=src

CMD ["flask", "run", "--host=0.0.0.0", "--port=3003"]