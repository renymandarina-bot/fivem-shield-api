# FiveM Shield API

**API REST para el monitoreo y registro de incidentes de seguridad en servidores FiveM.**

## URL pública

https://fivem-shield-api.onrender.com/

## 1. Integrantes y sección

- Integrante 1: Erik Albanes / RUT: 
- Integrante 2: Renata Dahmen / RUT: 21.469.749-1
- Asignatura: Taller de Programación II
- Sección: NRC-27084
- Docente: Guillermo Fuentes

## 2. Descripción del problema real

### Contexto

El proyecto surge de la necesidad de mejorar el monitoreo de seguridad de un servidor de FiveM alojado en un VPS con sistema operativo Windows Server y ubicado en Brasil.

Los servidores de FiveM pueden experimentar problemas relacionados con el tráfico de red, como aumentos anormales de conexiones, latencia elevada, desconexiones de jugadores y posibles ataques de denegación de servicio distribuido (DDoS).

Cuando estos eventos ocurren, resulta importante contar con información organizada que permita registrar los incidentes, consultar sus características y conocer su estado.

### Problema identificado

Ha pasado que mientras Renata tenía publicado su servidor, recibía varios ataques DDoS por otros dueños/programadores de servidores externos, la experiencia tanto para los jugadores es muy molesta, para los administradores es preocupante ya que puede llevar a cabo un clear total del servidor, por ende, se necesitaba algo para ir monitoreando y verificando si es un ataque o no y así poder detenerlo.

### Personas afectadas

El problema afecta principalmente a los administradores del servidor, quienes necesitan supervisar su funcionamiento y registrar eventos de seguridad.

También puede afectar a los jugadores, ya que los problemas de disponibilidad y conectividad pueden dificultar su experiencia de juego.

### Solución propuesta

Se desarrolló FiveM Shield API, una API REST utilizando Python y FastAPI que permite registrar, consultar, modificar y eliminar incidentes de seguridad.

La API centraliza información como el tipo de incidente, su severidad, una descripción, el tráfico estimado y su estado de seguimiento.

### ¿Por qué se necesita una API?

Una API permite que diferentes aplicaciones puedan intercambiar información de manera estructurada.

En este proyecto, permite que un panel de administración u otro sistema pueda registrar y consultar incidentes mediante solicitudes HTTP, sin acceder directamente a la base de datos.

Esto facilita la futura integración con herramientas de monitoreo y sistemas de protección del servidor.

**Alcance:** esta versión registra y analiza incidentes. No bloquea directamente ataques DDoS ni sustituye la mitigación de red proporcionada por el proveedor del VPS.

## 3. Tecnologías utilizadas

| Tecnología | Función |
|---|---|
| Python | Lenguaje de programación utilizado. |
| FastAPI | Desarrollo de la API REST. |
| Uvicorn | Servidor que ejecuta la aplicación. |
| SQLite | Almacenamiento de los incidentes. |
| SQLAlchemy | Biblioteca de acceso a bases de datos instalada para el proyecto. |
| Pydantic | Validación de los datos recibidos. |
| SlowAPI | Limitación de solicitudes HTTP. |
| GitHub | Almacenamiento y control de versiones del código. |
| Render | Publicación de la API en internet. |

## 4. Recurso de la API

El recurso principal se denomina `incidentes`.

Representa los eventos de seguridad registrados durante el monitoreo del servidor FiveM.

### Campos y validaciones

| Campo | Tipo | Validación |
|---|---|---|
| `id` | Entero | Identificador autogenerado por la base de datos. |
| `tipo` | Texto | Obligatorio, entre 2 y 30 caracteres. |
| `severidad` | Texto | Obligatorio. Valores permitidos: baja, media, alta y critica. |
| `descripcion` | Texto | Obligatoria, entre 5 y 500 caracteres. |
| `fecha` | Fecha y hora | Generada automáticamente por la API en formato ISO 8601 UTC. |
| `trafico_mbps` | Número decimal | Obligatorio, entre 0 y 1.000.000. |
| `estado` | Texto | Valores permitidos: detectado, investigando, mitigado y cerrado. |

La API permite almacenar un máximo de 1.000 incidentes.

## 5. Endpoints y códigos de respuesta

La API utiliza los métodos HTTP GET, POST, PUT, PATCH y DELETE.

| Método | Endpoint | Descripción | Respuesta esperada |
|---|---|---|---|
| GET | `/` | Presentación de la API y rutas disponibles. | 200 |
| GET | `/incidentes` | Listar todos los incidentes. | 200 |
| GET | `/incidentes/{id}` | Consultar un incidente por identificador. | 200 / 404 |
| POST | `/incidentes` | Crear un incidente. | 201 / 422 / 429 |
| PUT | `/incidentes/{id}` | Reemplazar los datos de un incidente. | 200 / 404 / 422 |
| PATCH | `/incidentes/{id}` | Modificar parcialmente un incidente. | 200 / 400 / 404 / 422 |
| DELETE | `/incidentes/{id}` | Eliminar un incidente. | 200 / 404 |
| GET | `/estadisticas` | Obtener estadísticas de los incidentes. | 200 |

### Códigos HTTP utilizados

- **200 OK:** solicitud procesada correctamente.
- **201 Created:** incidente creado correctamente.
- **400 Bad Request:** solicitud con datos o parámetros inválidos.
- **404 Not Found:** incidente no encontrado.
- **422 Unprocessable Entity:** los datos recibidos no cumplen las validaciones del modelo.
- **429 Too Many Requests:** se superó el límite de solicitudes permitido.

## 6. Ejemplos de los cinco métodos HTTP

Los siguientes ejemplos utilizan el incidente con identificador 1. Debe existir previamente para realizar las operaciones de consulta, modificación y eliminación.

### GET — Consultar incidentes

Solicitud:

`GET /incidentes`

Permite obtener todos los incidentes registrados.

También se puede filtrar por severidad:

`GET /incidentes?severidad=alta`

Ejemplo de respuesta:

```json
[
  {
    "id": 1,
    "tipo": "UDP",
    "severidad": "alta",
    "descripcion": "Aumento anormal de trafico",
    "fecha": "2026-12-01T10:30:00+00:00",
    "trafico_mbps": 120.5,
    "estado": "detectado"
  }
]
```

### POST — Crear un incidente

Solicitud:

`POST /incidentes`

Cuerpo JSON:

```json
{
  "tipo": "UDP",
  "severidad": "alta",
  "descripcion": "Aumento anormal de trafico",
  "trafico_mbps": 120.5,
  "estado": "detectado"
}
```

Respuesta esperada:

`201 Created`

El identificador y la fecha son generados automáticamente.

### PUT — Reemplazar un incidente

Solicitud:

`PUT /incidentes/1`

Cuerpo JSON:

```json
{
  "tipo": "UDP",
  "severidad": "media",
  "descripcion": "Incidente revisado",
  "trafico_mbps": 80,
  "estado": "investigando"
}
```

Respuesta esperada:

`200 OK`

Este método reemplaza los datos modificables del incidente.

### PATCH — Modificar parcialmente un incidente

Solicitud:

`PATCH /incidentes/1`

Cuerpo JSON:

```json
{
  "estado": "mitigado"
}
```

Respuesta esperada:

`200 OK`

Este método permite modificar solamente los campos enviados, conservando los demás datos.

### DELETE — Eliminar un incidente

Solicitud:

`DELETE /incidentes/1`

Respuesta esperada:

`200 OK`

Ejemplo de respuesta:

```json
{
  "mensaje": "Incidente eliminado",
  "id": 1
}
```

## 7. Lógica del problema y estadísticas

La API incorpora funcionalidades que permiten analizar la información registrada.

### Filtro por severidad

Permite consultar incidentes según su nivel de severidad.

Ejemplo:

`GET /incidentes?severidad=alta`

### Estadísticas

Endpoint:

`GET /estadisticas`

Calcula:

- Total de incidentes registrados.
- Cantidad de incidentes de severidad alta.
- Cantidad de incidentes de severidad crítica.
- Promedio del tráfico registrado en Mbps.

Ejemplo de respuesta:

```json
{
  "total_incidentes": 12,
  "incidentes_altos": 3,
  "incidentes_criticos": 1,
  "trafico_promedio_mbps": 45.7
}
```

Los valores anteriores son ilustrativos. La API calcula las estadísticas utilizando los datos existentes en la base de datos.

## 8. Medidas de seguridad

La API incorpora las siguientes medidas:

### Validación de datos

Se utilizan modelos Pydantic para validar los campos recibidos.

Se establecen límites de longitud para los textos y restricciones para los valores numéricos.

Los campos no definidos en el modelo son rechazados.

### Limitación de solicitudes

Se utiliza SlowAPI para limitar las solicitudes por dirección IP.

- Límite general: 60 solicitudes por minuto.
- Límite de creación de incidentes: 30 solicitudes por minuto.

Cuando se supera el límite, la API responde con el código HTTP 429.

### Control de registros

La API permite un máximo de 1.000 incidentes para evitar un crecimiento ilimitado de la base de datos.

### Consultas seguras a la base de datos

Las consultas SQL utilizan parámetros para evitar la incorporación directa de datos recibidos dentro de las instrucciones SQL.

### Protección de la información

No se almacenan contraseñas ni credenciales del servidor FiveM dentro de los registros de incidentes.

### Alcance de la protección DDoS

Las medidas implementadas protegen principalmente la aplicación y su almacenamiento frente a solicitudes excesivas y datos inválidos.

La mitigación de ataques volumétricos contra la red del servidor requiere protección adicional del proveedor del VPS, especialmente para tráfico UDP.

## 9. Cómo ejecutar el proyecto localmente

### Requisitos

- Python 3.12 o una versión compatible.
- Git.
- Visual Studio Code (opcional).

### Instalación

Clonar el repositorio:

```bash
git clone https://github.com/TU-USUARIO/fivem-shield-api.git
cd fivem-shield-api
```

Crear un entorno virtual:

```bash
python -m venv venv
```

Activarlo en Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Instalar las dependencias:

```bash
pip install -r requirements.txt
```

Ejecutar la API:

```bash
uvicorn app.main:app --reload
```

La API estará disponible localmente en:

`http://127.0.0.1:8000`

La documentación interactiva estará disponible en:

`http://127.0.0.1:8000/docs`

La base de datos SQLite se crea automáticamente al iniciar la aplicación.

## 10. Publicación en Render

La API se encuentra publicada en Render.

URL pública:

https://fivem-shield-api.onrender.com/

### Configuración de publicación

- Tipo de servicio: Web Service.
- Repositorio: GitHub.
- Runtime: Python.
- Comando de instalación:

```bash
pip install -r requirements.txt
```

- Comando de inicio:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### Verificación

Una vez publicada, se puede acceder a:

- API principal: https://fivem-shield-api.onrender.com/
- Documentación: https://fivem-shield-api.onrender.com/docs
- Incidentes: https://fivem-shield-api.onrender.com/incidentes
- Estadísticas: https://fivem-shield-api.onrender.com/estadisticas

### Persistencia

La aplicación utiliza SQLite para almacenar los incidentes.

Se debe verificar que el almacenamiento utilizado por el servicio de alojamiento conserve los datos después de reiniciar o volver a desplegar la aplicación.

Si el alojamiento no garantiza persistencia del archivo SQLite, se debe utilizar un almacenamiento persistente o migrar a PostgreSQL.

## 11. Conclusión

FiveM Shield API permite registrar, consultar y administrar incidentes de seguridad relacionados con un servidor FiveM mediante una API REST desarrollada en Python.

El proyecto implementa operaciones CRUD, validaciones de datos, almacenamiento persistente, limitación de solicitudes y estadísticas.

Esta solución constituye una base para futuras mejoras, como la integración con herramientas de monitoreo del servidor y sistemas externos de mitigación DDoS.

## 12. Repositorio

Código fuente:

https://github.com/renymandarina-bot/fivem-shield-api



## IMPORTANTE
Documento realizado por IA y verificado por ambos integrantes.
