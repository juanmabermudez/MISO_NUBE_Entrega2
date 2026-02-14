# Documentación Técnica - Proyecto Entrega 2

## Índice de Contenidos

- [Documentación Técnica - Proyecto Entrega 2](#documentación-técnica---proyecto-entrega-2)
  - [Índice de Contenidos](#índice-de-contenidos)
  - [Visión General](#visión-general)
  - [Arquitectura del Sistema](#arquitectura-del-sistema)
  - [Requisitos Funcionales](#requisitos-funcionales)
  - [Tecnologías Utilizadas](#tecnologías-utilizadas)
  - [Guía de Despliegue](#guía-de-despliegue)

## Visión General

Este proyecto implementa un sistema de publicación de rutas y ofertas de transporte distribuido en microservicios. Se compone de dos entregas:

### Entrega 1: Servicios Base (Kernel)
- **users_app** (Puerto 3000): Gestión de usuarios y autenticación
- **posts_app** (Puerto 3001): Gestión de publicaciones
- **offers_app** (Puerto 3002): Gestión de ofertas
- **routes_app** (Puerto 3003): Gestión de rutas de viaje

### Entrega 2: Nuevas Funcionalidades
- **requirements_app** (Puerto 3007): Orquestador para RF-003, RF-004, RF-005
- **scores_app** (Puerto 3006): Cálculo de utilidad de ofertas

## Arquitectura del Sistema

### Diagrama de Componentes

Visualiza cómo todos los servicios se conectan:
- [Diagrama de Componentes](./diagrams/components.puml)
- **Vista**: 6 servicios (Entrega 1 + Entrega 2) + Gateway
- **Comunicación**: HTTP/REST entre servicios
- **Base de Datos**: PostgreSQL (una BD por servicio)
- **Orquestación**: Kubernetes con Ingress

### Diagrama de Deployment

Estructura de Kubernetes:
- Services: ClusterIP para comunicación interna
- Deployments: Replicación y health checks
- Ingress: Enrutamiento externo unificado

## Requisitos Funcionales

### RF-003: Crear Publicaciones
**Endpoint**: `POST /rf003/posts`

Permite a un usuario crear una nueva publicación especificando:
- Ruta del viaje (origen, destino, fechas)
- Información de la publicación

**Patrones de Diseño**: [RF-003 Detallado](./requirements/rf003_patterns.md)
- API Composition Pattern
- Database Per Service Pattern
- Saga Pattern

**Diagrama de Secuencia**: [RF-003 Sequence](./diagrams/rf003_sequence.puml)

### RF-004: Crear Ofertas
**Endpoint**: `POST /rf004/posts/{id}/offers`

Permite a usuarios crear ofertas para publicaciones, con cálculo automático de score:
- Validación de publicación existente y no expirada
- Prevención de auto-ofertas
- Cálculo de utilidad (score) basado en características

**Patrones de Diseño**: [RF-004 Detallado](./requirements/rf004_patterns.md)
- API Composition Pattern
- Resilience Pattern (Scores service puede fallar)
- Compensating Transactions

**Algoritmo de Score**:
```
Base = offer_value * 10
Multiplier = {SMALL: 1.0, MEDIUM: 1.5, LARGE: 2.0}
Penalty = 5 si fragile, 0 si no
Score = (Base * Multiplier) - Penalty
```

**Diagrama de Secuencia**: [RF-004 Sequence](./diagrams/rf004_sequence.puml)

### RF-005: Consultar Publicaciones
**Endpoint**: `GET /rf005/posts/{id}`

Retorna una publicación con todas las ofertas ordenadas por score (descendente):
- Validación: solo propietario puede consultar
- Resiliencia: maneja scores no disponibles
- Ordenamiento: descendente por score, null al final

**Patrones de Diseño**: [RF-005 Detallado](./requirements/rf005_patterns.md)
- API Composition Pattern con Agregación
- Graceful Degradation (scores opcionales)
- Authorization Pattern

**Diagrama de Secuencia**: [RF-005 Sequence](./diagrams/rf005_sequence.puml)

## Tecnologías Utilizadas

### Backend Framework
- **Flask 3.0.3**: Web framework ligero y flexible
- **SQLAlchemy 2.0.30**: ORM para operaciones de base de datos
- **Psycopg2**: Driver PostgreSQL

### Base de Datos
- **PostgreSQL**: Base de datos relacionales (RDS en AWS)
- **Patrón**: Database per Service (BD independiente por microservicio)

### Comunicación Inter-Servicio
- **HTTP/REST**: API Composition Pattern
- **Requests Library**: Cliente HTTP Python
- **Timeouts**: 5 segundos por defecto (configurable)

### Infraestructura & Orquestación
- **Docker**: Containerización de aplicaciones
- **Kubernetes**: Orquestación de contenedores
- **Ingress**: Enrutamiento HTTP externo
- **Health Probes**: Liveness y Readiness checks

### Testing
- **Pytest**: Framework de testing
- **Pytest-Flask**: Integration testing
- **Cobertura ≥70%**: Per requisitos

## Guía de Despliegue

### Prerequisitos
- Docker instalado
- Kubernetes cluster (Minikube para desarrollo)
- PostgreSQL disponible o RDS configurado

### Construcción de Imágenes

```bash
# Construir scores_app
docker build -t scores-app:latest ./scores_app/

# Construir requirements_app
docker build -t requirements-app:latest ./requirements_app/
```

### Despliegue en Kubernetes

```bash
# Crear deployments y services para nuevos servicios
kubectl apply -f k8s/scores_app.yaml
kubectl apply -f k8s/requirements_app.yaml

# Crear Ingress para enrutamiento
kubectl apply -f k8s/ingress.yaml

# Verificar despliegue
kubectl get deployments
kubectl get services
kubectl get ingress
```

### Configuración de Variables de Entorno

**scores_app**:
```
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=postgres-service
DB_PORT=5432
DB_NAME=scores_db
```

**requirements_app**:
```
POSTS_SERVICE_URL=http://posts-app-service:3001
OFFERS_SERVICE_URL=http://offers-app-service:3002
ROUTES_SERVICE_URL=http://routes-app-service:3003
USERS_SERVICE_URL=http://users-app-service:3000
SCORES_SERVICE_URL=http://scores-app-service:3006
SERVICE_TIMEOUT=5
```

## Patrones de Diseño Aplicados

| Patrón | RF | Ubicación | Propósito |
|--------|----|-----------|---------| 
| API Composition | RF-003, RF-004, RF-005 | requirements_app | Orquestar múltiples servicios |
| Database per Service | Todos | Cada app | Autonomía y escalabilidad |
| Saga Pattern | RF-004 | requirements_app | Transacciones distribuidas |
| Resilience/Graceful Degradation | RF-004, RF-005 | scores_app, requirements_app | Manejar fallos parciales |
| Authorization | RF-005 | requirements_app | Control de acceso |

## Características de Calidad

### Disponibilidad
- ✅ Scores service puede fallar sin bloquear creación de ofertas (RF-004)
- ✅ Scores no disponible devuelve null en RF-005 (no error)

### Escalabilidad
- ✅ Cada servicio escala independientemente
- ✅ Base de datos por servicio permite replicación independiente

### Rendimiento
- ⚠️ RF-005 hace N+1 calls para N ofertas (consideración futura: batch endpoint)
- ✅ Timeouts de 5s previenen hanging

### Seguridad
- ✅ Bearer token authentication en todos los endpoints sensitivos
- ✅ Validación de propiedad (no auto-ofertas, solo dueño ve publicación)

### Mantenibilidad
- ✅ Patrones documentados y consistentes
- ✅ Código separado por responsabilidad (controllers, services, repositories)

## Estructura de Carpetas

```
docs/
├── README.md (este archivo)
├── diagrams/
│   ├── components.puml          # Visión general de componentes
│   ├── rf003_sequence.puml      # Secuencia RF-003
│   ├── rf004_sequence.puml      # Secuencia RF-004
│   ├── rf005_sequence.puml      # Secuencia RF-005
│   └── ...
└── requirements/
    ├── rf003_patterns.md        # Análisis de patrones RF-003
    ├── rf004_patterns.md        # Análisis de patrones RF-004
    ├── rf005_patterns.md        # Análisis de patrones RF-005
    └── ...
```

## Equipo de Desarrollo

**Grupo 9 - MISW-4301**
- **c.riosp** (25%)
- **jm.bermudezv1** (25%)
- **s.moraf** (25%)
- **df.cruza** (25%)

## Referencias

- [Board del Proyecto](https://github.com/orgs/MISW-4301-Desarrollo-Apps-en-la-Nube/projects/316/views/1)
- [Repositorio Principal](https://github.com/MISW-4301-Desarrollo-Apps-en-la-Nube/202611-grupo9-proyecto)
- [GitHub Pages Documentation](https://github.com/MISW-4301-Desarrollo-Apps-en-la-Nube/202611-grupo9-proyecto/deployments/github-pages)
