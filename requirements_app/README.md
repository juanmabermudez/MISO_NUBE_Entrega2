# Requirements App

## Descripción

El servicio de Requerimientos (Requirements App) es un microservicio coordinador que implementa los requerimientos funcionales RF-003, RF-004 y RF-005 orquestando llamadas a múltiples servicios del sistema.

## Requerimientos Implementados

### RF-003: Crear Publicaciones
**Endpoint**: `POST /rf003/posts`

Crea una nueva publicación con su trayecto asociado. Valida que:
- Las fechas del trayecto sean en el futuro
- La fecha de expiración sea válida
- El usuario no tenga otra publicación para el mismo trayecto

### RF-004: Crear Ofertas
**Endpoint**: `POST /rf004/posts/{id}/offers`

Crea una nueva oferta para una publicación. Valida que:
- La publicación existe
- No haya expirado
- El usuario no sea el dueño de la publicación
- Calcula automáticamente el score de la oferta

### RF-005: Consultar Publicaciones
**Endpoint**: `GET /rf005/posts/{id}`

Retorna una publicación con todas sus ofertas ordenadas descendentemente por score. Maneja resiliencia si el servicio de scores no está disponible.

## Arquitectura

```
Requirements App
    ├── RF-003 Controller
    │   └── Posts Service + Routes Service
    ├── RF-004 Controller
    │   └── Offers Service + Scores Service
    └── RF-005 Controller
        └── Posts Service + Offers Service + Scores Service + Routes Service
```

## Configuración

### Variables de Entorno

```bash
POSTS_SERVICE_URL=http://posts-app:3001
OFFERS_SERVICE_URL=http://offers-app:3002
ROUTES_SERVICE_URL=http://routes-app:3003
USERS_SERVICE_URL=http://users-app:3000
SCORES_SERVICE_URL=http://scores-app:3006
SERVICE_TIMEOUT=5
```

## Ejecución Local

```bash
pip install -r requirements.txt
export FLASK_APP=src/main.py
flask run --host=0.0.0.0 --port=3007
```

## Ejecución en Docker

```bash
docker build -t requirements-app .
docker run -e POSTS_SERVICE_URL=http://posts-app:3001 \
           -e OFFERS_SERVICE_URL=http://offers-app:3002 \
           -e ROUTES_SERVICE_URL=http://routes-app:3003 \
           -e USERS_SERVICE_URL=http://users-app:3000 \
           -e SCORES_SERVICE_URL=http://scores-app:3006 \
           -p 3007:3007 requirements-app
```

## Autor

Grupo 9 MISO - Entrega 2
