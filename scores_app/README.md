# Scores App - Servicio de Utilidades (Scores)

## Descripción

El servicio de Scores es un microservicio que gestiona la utilidad (score) de las ofertas en el sistema. La utilidad de una oferta se calcula basándose en las características del paquete a transportar (tamaño, fragilidad) y el valor de la oferta.

## Función

Almacena y proporciona acceso a los scores de las ofertas para permitir que los usuarios puedan ver las ofertas ordenadas por utilidad (RF-005).

## Algoritmo de Cálculo de Score

El score de una oferta se calcula como:

```
Base Score = offer_value * 10
Size Multiplier:
  - SMALL = 1.0
  - MEDIUM = 1.5
  - LARGE = 2.0
Fragile Penalty = 5 (si fragile = true) o 0 (si fragile = false)

Final Score = (Base Score * Size Multiplier) - Fragile Penalty
```

Ejemplo:
- Oferta de $50, tamaño MEDIUM, no frágil
- Base: 50 * 10 = 500
- Con multiplier: 500 * 1.5 = 750
- Sin penalidad: 750 - 0 = 750
- **Score final: 750**

## Endpoints

### POST /scores/

Crea un nuevo score para una oferta.

**Request:**
```json
{
  "offer_id": "550e8400-e29b-41d4-a716-446655440000",
  "offer_value": 50.0,
  "size": "MEDIUM",
  "fragile": false
}
```

**Response (201 Created):**
```json
{
  "data": {
    "id": "score-uuid",
    "offer_id": "550e8400-e29b-41d4-a716-446655440000",
    "score": 750.0,
    "created_at": "2024-02-13T12:00:00"
  },
  "msg": "Score created successfully"
}
```

### GET /scores/offer/{offer_id}

Obtiene el score de una oferta específica.

**Response (200 OK):**
```json
{
  "data": {
    "id": "score-uuid",
    "offer_id": "550e8400-e29b-41d4-a716-446655440000",
    "score": 750.0,
    "created_at": "2024-02-13T12:00:00"
  },
  "msg": "Score retrieved successfully"
}
```

### GET /scores/offer/{offer_id}/value

Obtiene solo el valor del score. Retorna `null` si el score no existe (resiliente para RF-005).

**Response (200 OK):**
```json
{
  "data": {
    "score": 750.0
  },
  "msg": "Score value retrieved successfully"
}
```

## Configuración

### Variables de Entorno

```bash
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
DB_NAME=scores
```

## Ejecución Local

```bash
pipenv install
pipenv run flask run --host=0.0.0.0 --port=3006
```

## Ejecución en Docker

```bash
docker build -t scores-app .
docker run -e DB_USER=postgres -e DB_PASSWORD=postgres \
           -e DB_HOST=postgres -e DB_PORT=5432 \
           -e DB_NAME=scores \
           -p 3006:3006 scores-app
```

## Testing

```bash
pipenv install --dev
pipenv run pytest tests/ --cov=src --cov-report=term-missing
```

## Autor

Grupo 9 MISO - Entrega 2
