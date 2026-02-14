# RF-004: Crear Ofertas

## Descripción
El usuario puede crear una oferta para una publicación específica, indicando:
- Valor de la oferta
- Características del envío (tamaño, fragilidad)

El sistema automáticamente calcula la utilidad (score) de la oferta.

## Patrones de Diseño Utilizados

### 1. **API Composition Pattern (Extended)**
**Propósito**: Orquestar múltiples servicios incluyendo cálculo de score

**Implementación en RF-004**:
- Requirements App valida publicación (Posts Service)
- Crea oferta (Offers Service)
- Calcula score (Scores Service) - **En paralelo o después**
- **Ubicación del código**: `requirements_app/src/controllers/rf004_controller.py`

**Stack de servicios**:
```
Requirements App
├── POST /posts/{id} (validate publication)
├── POST /offers (create offer)
└── POST /scores (calculate utility)
    └── Scores App (almacena puntuación)
```

### 2. **Resilience Pattern (Circuit Breaker Partial)**
**Propósito**: El sistema continúa operativo incluso si el servicio de scores falla

**Implementación**:
```python
try:
    score = scores_service.create_score(...)
except Exception:
    # Log error pero continuar
    # Oferta se crea sin score
    pass
```

**Comportamiento**:
- ✅ Oferta creada: sí
- 📊 Score calculado: condicionalmente
- 🔄 RF-005 luego obtiene score: resiliente (retorna null si no disponible)

**Ventajas**:
- Disponibilidad: Offers funcionan sin Scores
- Degradación elegante: scores_app puede fallar temporalmente
- No bloquea operación crítica (crear oferta)

**Ubicación**: `requirements_app/src/controllers/rf004_controller.py:CreateOfferController.execute()`

### 3. **Database Per Service Pattern**
**Propósito**: Cada servicio gestiona su propia persistencia

**Schema**:
```
posts_db: publications table
offers_db: offers table
scores_db: scores table (NEW - Entrega 2)
```

**Relaciones**:
- Offer.publication_id → Publication.id (cross-database reference)
- Score.offer_id → Offer.id (cross-database reference)

| Atributo | Nivel | Justificación |
|----------|-------|---------------|
| Integridad Referencial | Baja | No hay constraints entre BDs, validaciones en app |
| Autonomía | Alta | Cada BD puede escalarse independientemente |
| Recoverey | Media | Fallos de una BD no afectan las otras |

### 4. **Saga Pattern (Compensating Transactions)**
**Propósito**: Manejar transacciones distribuidas con rollback

**Escenarios**:
```
Escenario 1: Posts falla→ Oferta no se crea ✓
Escenario 2: Offers falla→ Publicación debe ser válida (ya validamos)
Escenario 3: Scores falla→ Oferta se crea sin score ✓ (resiliente)
Escenario 4: Oferta existe→ Offers service devuelve error
```

**Garantías**:
- Oferta o no se crea (no estados intermedios visibles)
- Score es eventual (puede calcularse después)

## Flujo Técnico

```
POST /rf004/posts/{id}/offers
├── 1. Extract user_id from Bearer token
├── 2. Validate request body
│   ├── offer_value > 0
│   ├── size in {SMALL, MEDIUM, LARGE}
│   └── fragile is boolean
├── 3. Validate publication exists (GET /posts/{id})
│   ├── Check post is not expired
│   └── Check user_id != post.userId (can't offer own post)
├── 4. POST /offers (create offer)
│   ├── offer_id = uuid()
│   ├── post_id = id
│   ├── user_id = extracted
│   └── Created_date = now()
├── 5. POST /scores (calculate utility) [async/resilient]
│   ├── if success: score stored
│   └── if fail: log error, continue
├── 6. Return 201 Created
└── 7. If validation fails, return 400/403/404/412
```

## Algoritmo de Puntuación (Score)

```
Base = offer_value * 10
Multiplier_by_size = {
    SMALL: 1.0,
    MEDIUM: 1.5,
    LARGE: 2.0
}
Penalty_if_fragile = {
    true: 5,
    false: 0
}

Final_Score = (Base * Multiplier) - Penalty

Ejemplo:
  offer_value: 100
  size: LARGE
  fragile: true
  
  Base: 100 * 10 = 1000
  Con multiplier: 1000 * 2.0 = 2000
  Con penalidad: 2000 - 5 = 1995
  Score Final: 1995
```

**Ubicación**: `scores_app/src/models/score.py`

## Códigos HTTP Utilizados

| Código | Situación |
|--------|-----------|
| 201 | Oferta creada (con o sin score) |
| 400 | Datos inválidos (formato, tipo) |
| 401 | Token no válido |
| 403 | Usuario es dueño de la publicación |
| 404 | Publicación no encontrada |
| 412 | Pre-condición falla (publicación expirada) |
| 503 | Posts service no disponible |

## Características de Calidad Afectadas

| Atributo | Impacto | Mitigación |
|----------|--------|-----------|
| **Disponibilidad** | ALTA | Scores falla no bloquea creación de oferta |
| **Consistencia** | BAJA | Score puede no existir inicialmente (eventual) |
| **Rendimiento** | MEDIA | Tabla de ofertas puede crecer rápidamente |
| **Seguridad** | ALTA | Validaciones de propiedad de publicación |
| **Scalabilidad** | MEDIA | Depende de Offers y Scores services |

## Referencias a Código

- **Controller**: [requirements_app/src/controllers/rf004_controller.py](../../../requirements_app/src/controllers/rf004_controller.py)
- **Scores Service**: [scores_app/src/models/score.py](../../../scores_app/src/models/score.py)
- **Score Repository**: [scores_app/src/adapters/database/score_repository.py](../../../scores_app/src/adapters/database/score_repository.py)

## Diagrama de Secuencia

![RF-004 Sequence Diagram](rf004_sequence.puml)
