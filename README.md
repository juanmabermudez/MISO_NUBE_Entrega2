# proyecto-base  

## Tabla de contenido

- [proyecto-base](#proyecto-base)
  - [Tabla de contenido](#tabla-de-contenido)
  - [Estructura del Proyecto](#estructura-del-proyecto)
  - [Archivo de configuración](#archivo-de-configuración)
  - [Estructura de cada aplicación](#estructura-de-cada-aplicación)

## Estructura del Proyecto

```
.
├── github/
│   └── workflows/          # Pipelines del repositorio
├── k8s/                    # Archivos para despliegue en k8s
├── docs/                   # Archivos de documentación técnica
├── <aplicación>            # Archivos de aplicación. Una carpeta por cada una.
├── vale.ini                # Configuración para Vale. NO MODIFICAR
├── config.yaml             # Configuración del repositorio. Modifíquelo como primera tarea
├── Makefile                # Scripts para evaluación. NO MODIFICAR las reglas actuales
└── README.md               # Este archivo
```

1. **github/workflows**: los archivos en esta carpeta no se pueden modificar a excepción del archivo `ci_evaluador_unit.yml` el cuál debe ser utilizado para agregar un job por cada aplicación.
   * `ci_evaluador_entrega1_k8s.yml` verifica configuración de k8s y ejecuta pruebas sobre cada aplicación. Su modificación anula su entrega.
   * `ci_evaluador_entrega1_docs.yml` verifica que los diagramas de la documentación contengan los componentes esperados, hace una revisión gramática sobre el contenido del markdown. Su modificación anula su entrega.
   * `ci_evaluador_unit.yml` ejecuta pruebas unitarias. Modifique este archivo agregando un job por aplicación.
2. **k8s**: Archivos de configuración y despliegue de sus aplicaciones. Puede crear un archivo por aplicación o todos en un mismo archivo. La decisión de la estructura es suya.
3. **docs**: Archivos de la documentación técnica. Debe existir un archivo `README.md` para que se genere la página de la documentación en `github pages` y la carpeta `diagrams` con los archivos `puml` en esta. La estructura de la documentación es decisión del equipo.
4. **<aplicación>**: Una carpeta por cada aplicación. A continuación se habla en más detalle de su estructura.
5. **makefile**: El archivo `makefile` es utilizado por los pipelines evaluadores, **NO** modifique los scripts que encontrará allí, pero si puede agregar nuevos si así lo requiere.

## Archivo de configuración

El archivo `config.yaml` es el archivo más importante en el repositorio. Este archivo contiene la configuración que se usa en los pipelines para evaluar su entrega y se define la calificación de cada miembro del equipo. Si este archivo no está correctamente configurado, su entrega no puede ser calificada y será de cero.

## Estructura de cada aplicación

Cada aplicación debe seguir las siguientes reglas:

1. Cada aplicación debe estar en una carpeta independente y construida en el lenguaje de su preferencia. En este repositorio encontrará cómo ejemplo la aplicación `pets_app` construida en `Python`, `Poetry`, `FastAPI` y `Pytest`.
2. Dentro de cada carpeta de aplicación debe estar el archivo `Dockerfile` que permite la ejecución de la aplicación. Este archivo debe estar en la raiz de la carpeta y no en otras ubicaciones.
3. El nombre de la carpeta es decisión libre del equipo pero debe estar registrado en el archivo `config.yaml` o de lo contrario no podrá ser evaluado.
4. El nombre y tag de cada imagen deben ser agregadas en el archivo `config.yaml` y deben corresponder a los mismos que se usan en la configuración de despliegue de k8s. Si la configuración de este archivo no es correcta, su evaluación fallará y la nota será de cero.

Lo invitamos a revisar el archivo `README.md` de la carpeta [pets](./pets_app/) donde encontrará la documentación para utilizar ese proyecto en `Python` como su ejemplo.
## Entrega 2: Nuevos Servicios

Se han implementado dos nuevos servicios para satisfacer los requisitos funcionales RF-003, RF-004 y RF-005:

### scores_app (Puerto 3006)
Servicio para calcular la utilidad/score de las ofertas basado en sus características:
- **Requisitos**: 
  - Calcular puntos/utilidad de ofertas usando: valor_oferta * 10 * multiplicador_tamaño - penalización_fragilidad
  - Retornar null cuando el servicio no esté disponible (resilencia)
- **Tecnología**: Flask, SQLAlchemy, PostgreSQL
- **Endpoints**:
  - `POST /scores/` - Crear score
  - `GET /scores/offer/{id}` - Obtener score
  - `GET /scores/offer/{id}/value` - Obtener valor de score (retorna null si no disponible)
  - `GET /health` - Health check

### requirements_app (Puerto 3007)
Servicio orquestador que implementa los tres requisitos funcionales:
- **Requisitos**:
  - **RF-003**: Crear publicaciones con rutas asociadas
  - **RF-004**: Crear ofertas en publicaciones con cálculo automático de scores
  - **RF-005**: Obtener publicaciones con todas las ofertas ordenadas por score (descendente)
- **Tecnología**: Flask, requests, python-dotenv
- **Endpoints**:
  - `POST /rf003/posts` - Crear publicación (RF-003)
  - `POST /rf004/posts/{id}/offers` - Crear oferta (RF-004)
  - `GET /rf005/posts/{id}` - Obtener publicación con scores (RF-005)
  - `GET /health` - Health check
- **Variables de Ambiente**:
  - `POSTS_SERVICE_URL`: URL del servicio de posts
  - `OFFERS_SERVICE_URL`: URL del servicio de ofertas
  - `ROUTES_SERVICE_URL`: URL del servicio de rutas
  - `SCORES_SERVICE_URL`: URL del servicio de scores
  - `SERVICE_TIMEOUT`: Timeout para llamadas a otros servicios (default: 5 segundos)

## Despliegue en Kubernetes

### Construir imágenes Docker
```bash
# Scores app
docker build -t scores-app:latest ./scores_app/

# Requirements app
docker build -t requirements-app:latest ./requirements_app/
```

### Desplegar en K8s
```bash
# Crear los deployments y services para scores y requirements
kubectl apply -f k8s/scores_app.yaml
kubectl apply -f k8s/requirements_app.yaml

# Crear el ingress para encaminar todas las rutas
kubectl apply -f k8s/ingress.yaml
```

### Verificar despliegues
```bash
kubectl get deployments
kubectl get services
kubectl get ingress
```

### Variables de Ambiente en K8s

Las siguientes variables se configuran automáticamente en los manifiestos de K8s:

**scores_app**:
- `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `DB_NAME` - Configuración de la base de datos

**requirements_app**:
- Direcciones de servicios: `{POSTS|OFFERS|ROUTES|SCORES}_SERVICE_URL`
- Configuradas con service discovery interna de K8s