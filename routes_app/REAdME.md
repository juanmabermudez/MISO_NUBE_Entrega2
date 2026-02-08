# Microservicio de Trayectos

Informacion relacionada al microservicio de trayectos

## Índice

1. [Estructura](#estructura)
2. [Ejecución](#ejecución)
3. [Uso](#uso)
4. [Pruebas](#pruebas)
5. [Autor](#autor)

## Estructura

El microservicio de route-management tiene un Dockerfile que contiene la informacion para crear el contenedor, este README que se esta leyendo. Un folder llamado route_app donde esta la logica del microservicio, esta el archivo app.py que se encarga de iniciar la aplicacion de FLASK y crear las debidas conecciones con la base de datos, hay una carpeta de models el cual tiene el modelo del microservicio y un schema para interactuar con la BD, un requirements.txt file que tiene las librerias necesarias para lograr ejecutar el modulo, tambien se encuentra el folder views que tiene la logica de cada endpoint. Y por ultimo la carpeta de tests que tiene los unit test para el codigo del microservicio. 
```
└── route-management
    ├── Dockerfile
    ├── README.md
    ├── __init__.py
    ├── requirements.txt
    ├── route_app
    │   ├── __init__.py
    │   ├── app.py
    │   ├── models
    │   │   ├── __init__.py
    │   │   └── models.py
    │   ├── requirements.txt
    │   └── views
    │       ├── __init__.py
    │       ├── db_reset.py
    │       ├── ping.py
    │       └── route.py
    └── tests
        ├── __init__.py
        ├── app_test.py
        ├── ping_test.py
        ├── reset_test.py
        └── route_test.py
```
## Ejecución

Crear los contenedores desde la raiz del proyecto con el comando:
```
docker-compose up
```
Este debera levantar toda la aplicacion se puede verificar con el siguiente comando
```
docker ps -l
```
Para cancelar la ejecucion y eliminar los contenedores usar
```
docker-compose down --volumes --rmi all
```

## Uso

Explica cómo utilizar tu proyecto, como consumir el API. Cuanto más claro y conciso seas, mejor.

El servicio de gestión de trayectos permite crear trayectos (rutas) para ser usados por las publicaciones.

## 1. Creación de trayecto

Crea un trayecto con los datos brindados, solo un usuario autorizado puede realizar esta operación.
### Post
- Endpoint: /routes
- Encabezados: ```Authorization: Bearer token```
- Cuerpo:
```json
{
  "flightId": código del vuelo,
  "sourceAirportCode": código del aeropuerto de origen,
  "sourceCountry": nombre del país de origen,
  "destinyAirportCode": código del aeropuerto de destino,
  "destinyCountry": nombre del país de destino,
  "bagCost": costo de envío de maleta,
  "plannedStartDate": fecha y hora de inicio del trayecto,
  "plannedEndDate": fecha y hora de finalización del trayecto
}
```
### Respuestas
-  200 en caso de exito

## 2. Ver y filtrar trayectos

Retorna todos los trayectos o aquellos que corresponden a los parámetros de búsqueda. Solo un usuario autorizado puede realizar esta operación.
### Get
- Endpoint: /routes?flight={flightId}
- Encabezados: ```Authorization: Bearer token```
- Cuerpo: NA

### Respuestas

```json
[
  {
    "id": id del trayecto
    "flightId": código del vuelo,
    "sourceAirportCode": código del aeropuerto de origen,
    "sourceCountry": nombre del país de origen,
    "destinyAirportCode": código del aeropuerto de destino,
    "destinyCountry": nombre del país de destino,
    "bagCost": costo de envío de maleta,
    "plannedStartDate": fecha y hora de inicio del trayecto,
    "plannedEndDate": fecha y hora de finalización del trayecto,
    "createdAt": fecha y hora de creación del trayecto en formato ISO
  }
]
```


## 3. Consultar un trayecto

Retorna un trayecto, solo un usuario autorizado puede realizar esta operación.
### Get
- Endpoint: /routes/{id}
- Encabezados: ```Authorization: Bearer token```
- Cuerpo: NA

### Respuestas

```json
  {
    "id": id del trayecto
    "flightId": código del vuelo,
    "sourceAirportCode": código del aeropuerto de origen,
    "sourceCountry": nombre del país de origen,
    "destinyAirportCode": código del aeropuerto de destino,
    "destinyCountry": nombre del país de destino,
    "bagCost": costo de envío de maleta,
    "plannedStartDate": fecha y hora de inicio del trayecto,
    "plannedEndDate": fecha y hora de finalización del trayecto,
    "createdAt": fecha y hora de creación del trayecto en formato ISO
  }
```

## 4. Eliminar trayecto

Elimina el trayecto, solo un usuario autorizado puede realizar esta operación.

### Delete
- Endpoint: /routes/{id}
- Encabezados: ```Authorization: Bearer token```
- Cuerpo: NA

### Respuestas
- 200 en caso del trayecto ser eliminado

## 5. Consulta de salud del servicio

Usado para verificar el estado del servicio.
### Get
- Endpoint: /routes/ping
- Encabezados: ```Authorization: Bearer token```
- Cuerpo: NA

### Respuestas
```
Pong
```

## 6. Restablecer base de datos

Usado para limpiar la base de datos del servicio.
### Post
- Endpoint: /routes/reset
- Cuerpo: NA

### Respuestas

```
{"msg": "Todos los datos fueron eliminados"}
```


## Pruebas

Las pruebas se encuentran en el folder tests, y se pueden ejecutar desde el microservicio, el folder route-management con comando pytest --cov=. . Es necesario setear la variable de ambiente PYTHONPATH antes de ejecutar las pruebas con el comando export PYTHONPATH=./route_app


## Autor

David Felipe Cruz Aguillón