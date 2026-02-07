# Users Application

API para la gestión de usuarios del sistema de envíos de paquetes.

## Descripción

Esta aplicación implementa los endpoints para crear usuarios, autenticarse, actualizar información de usuario y consultar datos de usuarios. Utiliza PostgreSQL como base de datos y Flask como framework web.

## Estructura del proyecto

```
users_app/
├── src/
│   ├── __init__.py
│   ├── main.py              # Punto de entrada de la aplicación Flask
│   ├── session.py           # Configuración de sesión de base de datos
│   ├── models/
│   │   ├── __init__.py
│   │   └── user.py          # Modelo de Usuario (ORM)
│   ├── routes/
│   │   ├── __init__.py
│   │   └── users.py         # Definición de endpoints
│   ├── adapters/
│   │   ├── __init__.py
│   │   └── database/
│   │       ├── __init__.py
│   │       └── user_repository.py
│   └── errors/
│       ├── __init__.py
│       └── errors.py        # Excepciones personalizadas
├── tests/
│   ├── conftest.py
│   └── api/
│       └── test_users_api.py
├── Dockerfile
├── Pipfile
└── docker-compose.yml
```

## Variables de ambiente

La aplicación requiere las siguientes variables de ambiente para conectarse a la base de datos:

- `DB_USER`: Usuario de la base de datos PostgreSQL
- `DB_PASSWORD`: Contraseña del usuario
- `DB_HOST`: Host del servidor PostgreSQL
- `DB_PORT`: Puerto del servidor PostgreSQL (por defecto 5432)
- `DB_NAME`: Nombre de la base de datos

## Ejecución local

### Prerequisitos

- Python 3.11+
- PostgreSQL 12+
- pipenv

### Instalación

```bash
cd users_app
pipenv install --dev
```

### Configurar variables de ambiente

```bash
export DB_USER=postgres
export DB_PASSWORD=password
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=users_db
```

### Ejecutar la aplicación

```bash
pipenv run flask run --host=0.0.0.0 --port=3001
```

La aplicación estará disponible en `http://localhost:3001`

## Docker

### Construir la imagen

```bash
docker build -t users_app:latest .
```

### Ejecutar con Docker Compose

```bash
docker-compose up
```

## Endpoints

### 1. Crear usuario
**POST** `/users`

```json
{
  "username": "john_doe",
  "password": "securepass123",
  "email": "john@example.com",
  "dni": "1234567890",
  "fullName": "John Doe",
  "phoneNumber": "+573001234567"
}
```

**Respuestas:**
- `201`: Usuario creado exitosamente
- `400`: Campos requeridos faltantes o inválidos
- `412`: Usuario con username o email ya existe

### 2. Actualizar usuario
**PATCH** `/users/{id}`

```json
{
  "fullName": "John Updated",
  "status": "VERIFICADO",
  "phoneNumber": "+573009999999"
}
```

**Respuestas:**
- `200`: Usuario actualizado
- `400`: Datos inválidos
- `404`: Usuario no encontrado

### 3. Autenticación
**POST** `/users/auth`

```json
{
  "username": "john_doe",
  "password": "securepass123"
}
```

**Respuesta:**
```json
{
  "id": "uuid",
  "token": "random_token",
  "expireAt": "2025-02-08T10:30:00"
}
```

### 4. Obtener usuario actual
**GET** `/users/me`

**Headers:**
```
Authorization: Bearer {token}
```

**Respuesta:**
```json
{
  "id": "uuid",
  "username": "john_doe",
  "email": "john@example.com",
  "fullName": "John Doe",
  "dni": "1234567890",
  "phoneNumber": "+573001234567",
  "status": "VERIFICADO"
}
```

### 5. Contar usuarios
**GET** `/users/count`

**Respuesta:**
```json
{
  "count": 5
}
```

### 6. Health check
**GET** `/users/ping`

**Respuesta:** `pong`

### 7. Resetear base de datos
**POST** `/users/reset`

**Respuesta:**
```json
{
  "msg": "Todos los datos fueron eliminados"
}
```

## Pruebas

### Ejecutar todas las pruebas

```bash
pipenv run pytest -v
```

### Ejecutar pruebas con cobertura

```bash
pipenv run pytest --cov=src --cov-report=html
```

El reporte de cobertura se genera en `htmlcov/index.html`

## Tecnologías

- **Framework Web**: Flask
- **ORM**: SQLAlchemy
- **Base de Datos**: PostgreSQL
- **Testing**: pytest, pytest-cov, pytest-mock
- **Validación**: Expresiones regulares (regex)
- **Autenticación**: UUID para tokens

## Notas de desarrollo

- Las contraseñas se almacenan hasheadas con SHA-256 + salt único
- Los tokens expiran después de 24 horas
- Las fechas se manejan en UTC 0 en formato ISO 8601
- El username no puede contener espacios ni caracteres especiales
- Todos los correos deben ser válidos
