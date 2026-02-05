# Posts App

Componente que cumple con la función de gestionar las publicaciones (posts) en la plataforma. La dinámica consiste en que el **Arrendador** crea publicaciones en la plataforma indicando el trayecto en el que puede llevar un envío. Los **Arrendatarios** pueden revisar las publicaciones y ofertar por un espacio en el maletero ofrecido.

## Índice

1. [Estructura](#estructura)
2. [Requisitos Previos](#requisitos-previos)
3. [Variables de Ambiente](#variables-de-ambiente)
4. [Ejecución](#ejecución)
5. [Uso](#uso)
6. [Pruebas](#pruebas)
7. [Despliegue en Kubernetes](#despliegue-en-kubernetes)
8. [Otras Características](#otras-características)
9. [Documentación Técnica](#documentación-técnica)
10. [Autor](#autor)

## Estructura

```
posts_app/
├── src/
│   ├── __init__.py
│   ├── assembly.py                          # Inyección de dependencias
│   ├── config.py                            # Configuración de BD
│   ├── db.py                                # Inicialización SQLAlchemy
│   ├── errors.py                            # Jerarquía de errores HTTP
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── post.py                      # Modelo de dominio Post
│   │   ├── ports/
│   │   │   ├── __init__.py
│   │   │   └── post_repository_port.py      # Interfaz de repositorio
│   │   └── use_cases/
│   │       ├── __init__.py
│   │       ├── base_use_case.py             # Clase base
│   │       ├── create_post_use_case.py
│   │       ├── get_pet_use_case.py
│   │       ├── get_posts_use_case.py
│   │       ├── delete_post_use_case.py
│   │       ├── count_posts_use_case.py
│   │       └── reset_posts_use_case.py
│   ├── adapters/
│   │   ├── __init__.py
│   │   └── sqlalchemy/
│   │       ├── __init__.py
│   │       └── post_repository_adapter.py   # Implementación ORM
│   └── entrypoints/
│       ├── __init__.py
│       └── api/
│           ├── __init__.py
│           ├── app.py                       # Factory Flask
│           ├── main.py                      # Entry point
│           └── routes.py                    # Endpoints HTTP
├── tests/
│   ├── api/
│   │   ├── pets.postman_collection.json     # Tests Postman (22 cases)
│   │   └── test_posts_api.py                # Tests pytest (13 cases)
│   └── unit/
│       ├── conftest.py
│       └── domain/
│           └── models/
│               └── test_pet.py
├── Dockerfile                               # Containerización
├── docker-compose.yml                       # Orquestación local
├── Pipfile                                  # Dependencias
├── Pipfile.lock
├── pyproject.toml
└── README.md                                # Este archivo
```

## Requisitos Previos

- **Docker & Docker Compose** (para despliegue local)
- **Kubernetes (Minikube)** (para despliegue K8s)

## Variables de Ambiente

Las variables se definen automáticamente en:

- **Docker Compose**: `docker-compose.yml`
- **Kubernetes**: `k8s/posts_app/posts_app.yaml` (ConfigMap)

## Ejecución

### Opción 1: Ejecución con Docker Compose

```bash
# Desde raíz de posts_app/

# 1. Construir imagen
docker-compose build

# 2. Ejecutar servicios
docker-compose up -d

# 3. Verificar estado
docker-compose ps

# 4. Ver logs
docker-compose logs -f posts-app
docker-compose logs -f posts-db

# App disponible en: http://localhost:3001
# BD disponible en: localhost:5432

# 5. Detener servicios
docker-compose down
```

### Opción 2: Despliegue en Kubernetes (Minikube)

```bash
# Desde raíz del proyecto

# 1. Cargar imagen en Minikube
minikube image load posts-app:latest

# 2. Desplegar solo posts_app
kubectl apply -k k8s/posts_app/

# 3. Verificar despliegue
kubectl get pods -l app=posts-app
kubectl get svc posts-app-service

# 4. Obtener URL de acceso
minikube service posts-app-service --url

# 5. Probar endpoint
curl $(minikube service posts-app-service --url)/posts/ping

# 6. Ver logs
kubectl logs -l app=posts-app
kubectl logs -l app=posts-db

# 7. Limpiar
kubectl delete -k k8s/posts_app/
```

## Uso

### Endpoints Disponibles

#### 1. **POST /posts** - Crear publicación

```bash
curl -X POST http://localhost:3001/posts \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "route_id": "550e8400-e29b-41d4-a716-446655440001",
    "expire_at": "2026-02-05T10:30:00"
  }'
```

**Respuesta (201):**

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440002",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "route_id": "550e8400-e29b-41d4-a716-446655440001",
  "expire_at": "2026-02-05T10:30:00",
  "created_at": "2026-02-04T10:30:00"
}
```

#### 2. **GET /posts** - Listar publicaciones

```bash
# Listar todos
curl http://localhost:3001/posts

# Con filtros
curl "http://localhost:3001/posts?expire=true&route=550e8400-e29b-41d4-a716-446655440001"
```

**Parámetros de Query:**

- `expire` (boolean): `true` para posts no expirados, `false` para expirados
- `route` (UUID): Filtrar por ruta específica
- `owner` (UUID): Filtrar por propietario

#### 3. **GET /posts/{id}** - Obtener publicación específica

```bash
curl http://localhost:3001/posts/550e8400-e29b-41d4-a716-446655440002
```

#### 4. **DELETE /posts/{id}** - Eliminar publicación

```bash
curl -X DELETE http://localhost:3001/posts/550e8400-e29b-41d4-a716-446655440002
```

#### 5. **GET /posts/count** - Contar publicaciones

```bash
curl http://localhost:3001/posts/count
```

**Respuesta:**

```json
{
  "count": 5
}
```

#### 6. **POST /posts/reset** - Limpiar base de datos

```bash
curl -X POST http://localhost:3001/posts/reset
```

#### 7. **GET /posts/ping** - Health check

```bash
curl http://localhost:3001/posts/ping
```

**Respuesta:**

```json
{
  "msg": "pong"
}
```

### Códigos de Respuesta

| Código | Significado                                       |
| ------ | ------------------------------------------------- |
| 200    | OK - Operación exitosa                            |
| 201    | Created - Recurso creado                          |
| 400    | Bad Request - Parámetros inválidos                |
| 404    | Not Found - Recurso no existe                     |
| 412    | Precondition Failed - Validación de fecha fallida |
| 500    | Internal Server Error                             |

## Pruebas

### Pruebas Unitarias (pytest)

```bash
# Ejecutar todas las pruebas
$env:PYTHONPATH = "src"
python -m pytest tests/ -v

# Ejecutar con cobertura
python -m pytest tests/ -v --cov=src --cov-report=term-missing

# Ejecutar pruebas específicas
python -m pytest tests/api/test_posts_api.py -v

# Generar reporte HTML
python -m pytest tests/ --cov=src --cov-report=html
# Abrir: htmlcov/index.html
```

**Requisito:** ≥70% cobertura de código

### Pruebas de Integración (Postman)

```bash
# Importar colección: tests/api/pets.postman_collection.json
# En Postman:
# 1. File → Import → Seleccionar JSON
# 2. Ejecutar colección completa
# 3. Verificar 22 tests pasen

# O con Newman (CLI):
npm install -g newman
newman run tests/api/pets.postman_collection.json
```

## Despliegue en Kubernetes

### Archivos K8s

- [k8s/posts_app/posts_db.yaml](../../k8s/posts_app/posts_db.yaml) - PostgreSQL con PV/PVC, ConfigMap, Service, NetworkPolicy
- [k8s/posts_app/posts_app.yaml](../../k8s/posts_app/posts_app.yaml) - Flask app con Deployment, Service (NodePort), healthchecks, NetworkPolicy
- [k8s/posts_app/kustomization.yaml](../../k8s/posts_app/kustomization.yaml) - Coordinador local

### Requisitos K8s

- Namespace: `default` (obligatorio)
- ImagePullPolicy: `Never` (para Minikube local)
- Healthchecks: `/posts/ping` en puerto 3001
- NetworkPolicies: Aislamiento entre BD y app

### Verificar Despliegue

```bash
# Recursos
kubectl get all -n default

# BD
kubectl get pods -l app=posts-db
kubectl exec -it <pod-db> -- psql -U postgres -c "\l"

# App
kubectl get pods -l app=posts-app
kubectl logs <pod-app>

# Red
kubectl get networkpolicies
```

## Otras Características

### Arquitectura Hexagonal

- **Domain**: Lógica de negocio pura (sin dependencias externas)
- **Ports**: Interfaces que define el dominio
- **Adapters**: Implementaciones concretas (PostgreSQL, HTTP)
- **Use Cases**: Orquestación de operaciones
- **Entrypoints**: Exposición HTTP

### Validaciones

- UUIDs en formato `550e8400-e29b-41d4-a716-446655440000`
- Fechas ISO 8601: `YYYY-MM-DDTHH:MM:SS` (UTC)
- Fecha expiración debe ser futura

### Manejo de Errores

```python
# Errores HTTP personalizados
InvalidUUIDError       # 400 Bad Request
InvalidParamFormat     # 412 Precondition Failed
PostNotFoundError      # 404 Not Found
IncompleteParams       # 400 Bad Request
```

### Base de Datos

- PostgreSQL 15-alpine
- SQLAlchemy ORM 2.0.30
- Esquema automático (sin migraciones aún)

## Documentación Técnica

- **Vistas de Arquitectura**: `docs/diagrams/`
  - Vista Funcional (hexágono + BD)
  - Vista de Información (entidades y relaciones)
  - Vista de Despliegue (Docker + K8s)
  - Vista de Red (NetworkPolicies)

- **Especificación API**: [tests/api/pets.postman_collection.json](tests/api/pets.postman_collection.json) (22 test cases)
- **Configuración Global**: [config.yaml](../config.yaml)

## Autor

**MISW-4301 - Desarrollo de Aplicaciones en la Nube**  
Grupo 9 - Semestre 202611
