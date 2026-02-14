# RF-003: Crear Publicaciones

## Descripción
El usuario puede crear una nueva publicación especificando:
- Una ruta (origen, destino, fechas de viaje)
- Detalles de la publicación

## Patrones de Diseño Utilizados

### 1. **API Composition Pattern**
**Propósito**: Orquestar múltiples servicios para completar una operación asociada
**Implementación en RF-003**:
- Requirements App actúa como orquestador
- Llama a Routes Service para validar/crear ruta
- Llama a Posts Service para crear publicación
- **Ubicación del código**: `requirements_app/src/controllers/rr003_controller.py`

**Ventajas**:
- Separación de responsabilidades
- Cada servicio maneja su dominio
- Fácil de testear y mantener

**Desventajas**:
- Múltiples round-trips de red
- Complejidad afrontada en orquestador
- Posible inconsistencia si falla intermedio

**Mitigación**:
- Validaciones en orquestador antes de escribir
- Transaccionalidad a nivel de orquestación
- Logging detallado de cada paso

### 2. **Transaction Saga Pattern (Compensating Transactions)**
**Propósito**: Manejar transacciones distribuidas

**Escenarios de rollback**:
```
1. Route validation falla
   → No se crea publicación
   
2. Ruta válida pero Post creation falla
   → Ruta fue creada pero publicación no
   → POST /routes/{id} puede no tener publicación asociada
   → Se acepta (base de datos normalizadas, pueden coexistir)
```

**Ubicación**: `requirements_app/src/controllers/rr003_controller.py:CreatePublicationController`

### 3. **Database Per Service Pattern**
**Propósito**: Independencia operacional y autonomía de datos

**Implementación**:
- `posts_app` tiene `posts_db`
- `routes_app` tiene `routes_db`
- Cada servicio gestiona su propio estado
- Relación: Route existe en routes_db, Post referencia route_id en posts_db

**Ventajas**:
- Autonomía de escala
- Independencia tecnológica
- Fallos aislados

**Características de Calidad**:
| Atributo | Nivel | Justificación |
|----------|-------|---------------|
| Disponibilidad | Media | Si routes falla, no se pueden crear publicaciones |
| Escalabilidad | Alta | Cada servicio escala independientemente |
| Rendimiento | Media | Requiere dos llamadas de red |
| Consistencia | Eventual | Posts y Routes pueden estar temporalmente desincronizados |
| Seguridad | Alta | Datos aislados por servicio |

## Flujo Técnico

```
POST /rf003/posts
├── 1. Extract user_id from Bearer token
├── 2. Validate request body
│   ├── Check dates in future (route)
│   ├── Check expiration >= 1 day from now
│   └── Validate body schema
├── 3. POST /routes (create route)
│   └── Returns route_id
├── 4. POST /posts (create publication)
│   ├── With route_id reference
│   └── With user_id as owner
├── 5. If either fails
│   └── Return proper HTTP status
└── 6. Return 201 Created with IDs
```

## Códigos HTTP Utilizados

| Código | Situación |
|--------|-----------|
| 201 | Publicación creada exitosamente |
| 400 | Datos inválidos (fechas, formato) |
| 401 | Token no válido o ausente |
| 412 | Pre-condición falla (ej: usuario ya tiene publicación en esa ruta) |
| 503 | Routes service no disponible |

## Referencias a Código

- **Controller**: [requirements_app/src/controllers/rr003_controller.py](../../../requirements_app/src/controllers/rr003_controller.py)
- **Routes**: [requirements_app/src/routes/__init__.py](../../../requirements_app/src/routes/__init__.py)
- **Service Client**: [requirements_app/src/services/__init__.py](../../../requirements_app/src/services/__init__.py)

## Diagrama de Secuencia

![RF-003 Sequence Diagram](rf003_sequence.puml)
