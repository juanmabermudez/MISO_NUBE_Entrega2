# RF-005: Consultar Publicaciones con Scores

## Descripción
El usuario (propietario de la publicación) puede consultar una publicación completa con todas las ofertas recibidas, ordenadas por utilidad (score) de forma descendente.

## Patrones de Diseño Utilizados

### 1. **API Composition Pattern con Agregación**
**Propósito**: Recuperar datos de múltiples servicios y agregar en una respuesta coherente

**Implementación en RF-005**:
- Requirements App obtiene publicación (Posts Service)
- Obtiene ofertas (Offers Service)
- Para cada oferta: obtiene score (Scores Service)
- Obtiene detalles de ruta (Routes Service)
- Agrupa y ordena todo

**Ubicación**: `requirements_app/src/controllers/rf005_controller.py`

**Flujo de agregación**:
```
Publication
├── offers[]
│   ├── offer data (from offers_app)
│   └── score (from scores_app)
├── route (from routes_app)
└── owner data (from users_app - optional)
```

### 2. **Resilience Pattern (Graceful Degradation)**
**Propósito**: El sistema sigue funcionando aunque Scores service no esté disponible

**Implementación**:
```
Para cada oferta:
  score = obtener_score() || null
  
Resultado: ofertas con scores = null si no disponible
Orden: Mantener ofertas con null al final
```

**Especificación de Requisito**:
> "Si no es posible obtener la oferta temporalmente (indisponibilidad) se debe presentar el valor null"

**Ubicación**: `requirements_app/src/controllers/rf005_controller.py:GetPublicationController.execute()`

**Endpoint resiliente**:
```
GET /scores/offer/{id}/value → 200 OK {"data": {"score": null}}
Si Scores service está down → timeout → score = null ✓
```

### 3. **Sorting/Ordering Pattern**
**Propósito**: Ordenar datos con valores null de forma controlada

**Algoritmo**:
```python
sorted(offers, key=lambda x: (
    x['score'] is None,  # null values last (False before True)
    -x['score'] if x['score'] else 0  # descending numeric
))

Ejemplo con datos:
  [{'id': 1, 'score': 500},
   {'id': 2, 'score': null},
   {'id': 3, 'score': 750},
   {'id': 4, 'score': 250}]
   
Resultado ordenado:
  [{'id': 3, 'score': 750},
   {'id': 1, 'score': 500},
   {'id': 4, 'score': 250},
   {'id': 2, 'score': null}]
```

**Ubicación**: `requirements_app/src/controllers/rf005_controller.py`

### 4. **Authorization Pattern**
**Propósito**: Validar que solo el propietario pueda ver la publicación

**Implementación**:
```
GET /rf005/posts/{id}
├── 1. Extract user_id from token
├── 2. Get post.userId
├── 3. if user_id != post.userId
│   └── Return 401 Unauthorized
└── 4. else continue
```

**Ubicación**: `requirements_app/src/controllers/rf005_controller.py`

### 5. **Caching Consideration (Não implementado)**
**Por qué no**:
- Scores cambian cuando se crean nuevas ofertas
- Cache invalidation es complejo en sistema distribuido
- Requisito no especifica necesidad de cache

**Si se implementara**:
- Cache: Publicación + Ofertas por 5-10 minutos
- Invalidación: Al crear nueva oferta
- TTL: Basado en frecuencia de ofertas

## Flujo Técnico

```
GET /rf005/posts/{id}
├── 1. Extract user_id from Bearer token
├── 2. GET /posts/{id} (validate existence)
├── 3. Authorize: if post.owner_id != user_id → 401
├── 4. GET /offers?post_id={id}
├── 5. For each offer:
│   └── GET /scores/offer/{offer_id}/value (timeout=5s)
│       ├── if success: offer.score = result
│       └── if fail: offer.score = null (log error)
├── 6. Sort offers by score descending (null last)
├── 7. GET /routes/{post.route_id} (enrich publication)
├── 8. Build response:
│   {
│     "publication": {
│       "id": "...",
│       "owner": "...",
│       "route": {...},
│       "offers": [
│         {"id": "...", "value": 100, "score": 750},
│         {"id": "...", "value": 50, "score": null},
│         ...
│       ]
│     }
│   }
└── 9. Return 200 OK
```

## Optimización de Rendimiento

**Problema**: Para 100 ofertas, hacemos 100 llamadas HTTP a Scores service

**Posibles Mejoras** (no implementadas):
1. **Batch endpoint**: GET /scores/bulk?offer_ids=1,2,3...
   - Reduce de 100 calls a 1
   - Requiere cambio en scores_app

2. **Join en Requirements**: 
   - Cache local de scores en memory
   - TTL de 5 minutos

3. **Message Queue**:
   - Prefetch scores en background
   - Disponibles cuando se consulta

## Códigos HTTP Utilizados

| Código | Situación |
|--------|-----------|
| 200 | Publicación obtenida exitosamente |
| 401 | Usuario no autenticado o no es propietario |
| 404 | Publicación no encontrada |
| 503 | Posts service o Offers service no disponible |

## Contrato de Respuesta

```json
{
  "data": {
    "publication": {
      "id": "uuid",
      "title": "string",
      "description": "string",
      "owner_id": "uuid",
      "route_id": "uuid",
      "route": {
        "id": "uuid",
        "origin": "string",
        "destination": "string",
        "departure_date": "ISO8601",
        "arrival_date": "ISO8601"
      },
      "offers": [
        {
          "id": "uuid",
          "value": 100.50,
          "size": "LARGE",
          "fragile": false,
          "score": 1995,
          "created_by": "uuid"
        },
        {
          "id": "uuid",
          "value": 75.50,
          "size": "MEDIUM",
          "fragile": true,
          "score": null,
          "created_by": "uuid"
        }
      ]
    }
  },
  "msg": "Publication retrieved successfully"
}
```

## Características de Calidad

| Atributo | Nivel | Justificación |
|----------|-------|---------------|
| **Disponibilidad** | ALTA | Funciona con scores_app down |
| **Consistencia** | EVENTUAL | Scores pueden no estar actualizados |
| **Rendimiento** | BAJA | N+1 calls para N ofertas |
| **Seguridad** | ALTA | Autorización por propietario |
| **Escalabilidad** | MEDIA | Limitado por timeout de red |

## Referencias a Código

- **Controller**: [requirements_app/src/controllers/rf005_controller.py](../../../requirements_app/src/controllers/rf005_controller.py)
- **Scores Service Client**: [requirements_app/src/services/__init__.py](../../../requirements_app/src/services/__init__.py)
- **Routes**: [requirements_app/src/routes/__init__.py](../../../requirements_app/src/routes/__init__.py)

## Diagrama de Secuencia

![RF-005 Sequence Diagram](rf005_sequence.puml)
