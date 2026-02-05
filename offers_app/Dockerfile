# Utiliza la imagen oficial de Python
FROM python:3.9-slim

# Establece el directorio de trabajo
WORKDIR /app

# Instalar dependencias
RUN apt-get update && \
    apt-get install -y libpq-dev gcc && \
    apt-get clean

# Copia el Pipfile al contenedor
COPY Pipfile ./

# Instala pipenv y las dependencias del proyecto
RUN pip install pipenv && pipenv lock && pipenv install --system --deploy

# Copia todo el código del proyecto al contenedor
COPY . .

# Expone el puerto que utilizará Flask
EXPOSE 3003

# Define las variables de entorno para Flask
ENV FLASK_APP=src/main.py
ENV FLASK_ENV=development

# Comando para iniciar la aplicación Flask
CMD ["flask", "run", "--host=0.0.0.0", "--port=3003"]
