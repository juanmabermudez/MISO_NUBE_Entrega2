# Pets - Proyecto ejemplo

Componente que cumple con la función de gestionar las ofertas (offers) en la plataforma. La dinámica consiste en que, dado un post (publicación) existente, los usuarios pueden crear ofertas indicando detalles del paquete y el valor ofrecido. También se pueden consultar, filtrar, contar, eliminar y resetear ofertas.

## Tabla de contenido

- [Pets - Proyecto ejemplo](#pets---proyecto-ejemplo)
  - [Tabla de contenido](#tabla-de-contenido)
  - [Estructura del Proyecto](#estructura-del-proyecto)
    - [Carpeta src](#carpeta-src)
      - [Domain](#domain)
      - [Adapters](#adapters)
      - [Entrypoints](#entrypoints)
      - [Configuración y ensamble](#configuración-y-ensamble)
      - [Errores](#errores)
    - [Configuración](#configuración)
  - [Ejecución de la aplicación](#ejecución-de-la-aplicación)
    - [1. Instale las dependencias:](#1-instale-las-dependencias)
    - [2. Ejecución](#2-ejecución)
  - [Ejecutar en Docker](#ejecutar-en-docker)
  - [Ejecutar en minikube](#ejecutar-en-minikube)
  - [API Endpoints](#api-endpoints)
  - [Pet Model](#pet-model)
  - [Pruebas](#pruebas)
    - [Unitarias](#unitarias)
    - [Integración](#integración)
  - [Pipelines](#pipelines)
  - [Cómo contribuir](#cómo-contribuir)
  - [Licencia](#licencia)
  - [Autor](#autor)

## Estructura del Proyecto

```
offers_app/
├── src/
│   ├── __init__.py
│   ├── assembly.py                        # Inyección de dependencias
│   ├── config.py                          # Configuración (DATABASE_URL / default local)
│   ├── db.py                              # Engine + session factory + init_db
│   ├── main.py                            # Entry point
│   ├── session.py                         # (si aplica) config de sesión/engine
│   ├── adapters/
│   │   ├── __init__.py
│   │   └── database/
│   │       ├── __init__.py
│   │       └── offer_repository.py         # Repositorio SQLAlchemy
│   ├── controllers/
│   │   ├── __init__.py
│   │   ├── base_controller.py
│   │   ├── create_offer.py
│   │   ├── get_offer.py
│   │   ├── list_offers.py
│   │   ├── delete_offer.py
│   │   ├── count_offers.py
│   │   └── reset_offers.py
│   ├── domain/
│   │   ├── __init__.py
│   │   └── models/
│   │       ├── __init__.py
│   │       └── offer.py                    # Modelo de dominio (dataclass)
│   ├── errors/
│   │   ├── __init__.py
│   │   └── errors.py                       # Errores HTTP (400/404/412)
│   ├── models/
│   │   ├── __init__.py
│   │   └── offer.py                        # Modelo ORM (SQLAlchemy)
│   └── routes/
│       ├── __init__.py
│       ├── app.py                          # Factory Flask
│       └── offers.py                       # Endpoints HTTP
├── tests/
│   ├── conftest.py                         # Fixture: SQLite temporal por test run
│   └── api/
│       └── test_offers_api.py              # Tests pytest (API)
├── Dockerfile
├── docker-compose.yml
├── Pipfile
├── Pipfile.lock
├── pytest.ini
└── README.md                               # Este archivo
```

## Requisitos Previos

- **Docker & Docker Compose** (para despliegue local)
- **Kubernetes (Minikube)** (para despliegue K8s)

## Variables de Ambiente

Las variables se definen automáticamente en:

- **Docker Compose**: `docker-compose.yml`
- **Kubernetes**: `k8s/offers_app/offers_app.yaml` (ConfigMap)

## Ejecución

### Opción 1: Ejecución con Docker Compose

```bash
# Desde raíz de offers_app/

# 1. Construir imagen
docker-compose build

# 2. Ejecutar servicios
docker-compose up -d

# 3. Verificar estado
docker-compose ps

# 4. Ver logs
docker-compose logs -f offers-app
docker-compose logs -f offers-db

# App disponible en: http://localhost:3001
# BD disponible en: localhost:5432

# 5. Detener servicios
docker-compose down
```

### Opción 2: Despliegue en Kubernetes (Minikube)

```bash
# Desde raíz del proyecto

# 1. Cargar imagen en Minikube
minikube image load offers-app:latest

# 2. Desplegar solo offers_app
kubectl apply -k k8s/offers_app/

# 3. Verificar despliegue
kubectl get pods -l app=offers-app
kubectl get svc offers-app-service

# 4. Obtener URL de acceso
minikube service offers-app-service --url

# 5. Probar endpoint
curl $(minikube service offers-app-service --url)/offers/ping

# 6. Ver logs
kubectl logs -l app=offers-app
kubectl logs -l app=offers-db

# 7. Limpiar
kubectl delete -k k8s/offers_app/
```

## Uso

### Endpoints Disponibles

#### 1. POST /offers - Crear oferta

```bash
curl -X POST http://localhost:3003/offers \
  -H "Content-Type: application/json" \
  -d '{
    "postId": "550e8400-e29b-41d4-a716-446655440000",
    "userId": "550e8400-e29b-41d4-a716-446655440001",
    "description": "Caja con libros",
    "size": "MEDIUM",
    "fragile": false,
    "offer": 15
  }'
```

**Respuesta (201):**

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440002",
  "userId": "550e8400-e29b-41d4-a716-446655440001",
  "createdAt": "2026-02-07T20:18:35"
}
```

**Validaciones (412):**

- `size` debe ser: `SMALL | MEDIUM | LARGE`
- `offer` no puede ser negativa

#### 2. GET /offers - Listar ofertas (con filtros)

```bash
# Sin filtros
curl http://localhost:3003/offers

# Filtro por post
curl "http://localhost:3003/offers?post=550e8400-e29b-41d4-a716-446655440000"

# Filtro por owner (userId)
curl "http://localhost:3003/offers?owner=550e8400-e29b-41d4-a716-446655440001"

# Filtro AND (post + owner)
curl "http://localhost:3003/offers?post=550e8400-e29b-41d4-a716-446655440000&owner=550e8400-e29b-41d4-a716-446655440001"
```

**Parámetros de Query:**

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `post` | UUID | Filtrar por postId |
| `owner` | UUID | Filtrar por userId |

#### 3. GET /offers/{id} - Obtener oferta específica

```bash
curl http://localhost:3003/offers/550e8400-e29b-41d4-a716-446655440002
```

**Errores:**

- `400` si el id no es UUID válido
- `404` si no existe

#### 4. DELETE /offers/{id} - Eliminar oferta

```bash
curl -X DELETE http://localhost:3003/offers/550e8400-e29b-41d4-a716-446655440002
```

**Respuesta (200):**

```json
{ "msg": "la oferta fue eliminada" }
```

#### 5. GET /offers/count - Contar ofertas

```bash
curl http://localhost:3003/offers/count
```

**Respuesta:**

```json
{ "count": 5 }
```

#### 6. POST /offers/reset - Limpiar base de datos

```bash
curl -X POST http://localhost:3003/offers/reset
```

**Respuesta (200):**

```json
{ "msg": "Todos los datos fueron eliminados" }
```

#### 7. GET /offers/ping - Health check

```bash
curl http://localhost:3003/offers/ping
```

**Respuesta (200):**

```
pong
```

### Códigos de Respuesta

| Código | Significado |
|--------|-------------|
| 200 | OK - Operación exitosa |
| 201 | Created - Recurso creado |
| 400 | Bad Request - Parámetros inválidos |
| 404 | Not Found - Recurso no existe |
| 412 | Precondition Failed - Validación fallida |
| 500 | Internal Server Error |

## Pruebas

### Pruebas Unitarias (pytest)

```bash
# Ejecutar todas las pruebas
$env:PYTHONPATH = "src"
python -m pytest tests/ -v

# Ejecutar con cobertura
python -m pytest tests/ -v --cov=src --cov-report=term-missing

# Ejecutar pruebas específicas
python -m pytest tests/api/test_offers_api.py -v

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

- [k8s/offers_app/offers_db.yaml](../../k8s/offers_app/offers_db.yaml) - PostgreSQL con PV/PVC, ConfigMap, Service, NetworkPolicy
- [k8s/offers_app/offers_app.yaml](../../k8s/offers_app/offers_app.yaml) - Flask app con Deployment, Service (NodePort), healthchecks, NetworkPolicy
- [k8s/offers_app/kustomization.yaml](../../k8s/offers_app/kustomization.yaml) - Coordinador local

### Requisitos K8s

- Namespace: `default` (obligatorio)
- ImagePullPolicy: `Never` (para Minikube local)
- Healthchecks: `/offers/ping` en puerto 3001
- NetworkPolicies: Aislamiento entre BD y app

### Verificar Despliegue

```bash
# Recursos
kubectl get all -n default

# BD
kubectl get pods -l app=offers-db
kubectl exec -it <pod-db> -- psql -U postgres -c "\l"

# App
kubectl get pods -l app=offers-app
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

# Autor

**MISW-4301 - Desarrollo de Aplicaciones en la Nube**  
* Grupo 9 - Santiago Mora