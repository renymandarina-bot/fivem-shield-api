# FiveM Shield API

> **URL pública HTTPS:** completar después de publicar: `https://TU-URL/`

## Integrantes
- Integrante 1: completar nombre y sección
- Integrante 2: completar nombre y sección

## Problema real
Completar con una experiencia real del servidor FiveM: qué situación de tráfico anormal o preocupación de seguridad se presentó, cuándo ocurre y qué consecuencias tiene. No afirmar que hubo un ataque si no está confirmado.

## A quién afecta
A los administradores y jugadores del servidor FiveM (describir relación real del equipo con el servidor).

## Datos y por qué una API
Se registran tipo, severidad, descripción, fecha, tráfico estimado en Mbps y estado del incidente. La API permite que un panel u otra herramienta consulte y actualice esos registros desde distintos programas.

## Acceso a la API
Reemplazar los enlaces por la URL publicada:
- Base: `https://TU-URL/`
- Listado: `https://TU-URL/incidentes`
- Elemento: `https://TU-URL/incidentes/1`
- Filtro: `https://TU-URL/incidentes?severidad=alta`
- Estadísticas: `https://TU-URL/estadisticas`
- Documentación interactiva: `https://TU-URL/docs`

## Recurso y validaciones
`incidentes`: `id` entero autogenerado; `tipo` texto 2–30 caracteres; `severidad` una de baja/media/alta/critica; `descripcion` texto 5–500 caracteres; `fecha` fecha-hora UTC generada por la API; `trafico_mbps` número entre 0 y 1.000.000; `estado` detectado/investigando/mitigado/cerrado. Máximo 1.000 registros.

## Endpoints

| Método | Ruta | Acción | Respuesta |
|---|---|---|---|
| GET | `/` | Presentación y rutas | 200 |
| GET | `/incidentes` | Listar, opcional `?severidad=alta` | 200 |
| GET | `/incidentes/{id}` | Obtener uno | 200 / 404 |
| POST | `/incidentes` | Crear | 201 / 400 / 429 |
| PUT | `/incidentes/{id}` | Reemplazar | 200 / 400 / 404 |
| PATCH | `/incidentes/{id}` | Modificar parcialmente | 200 / 400 / 404 |
| DELETE | `/incidentes/{id}` | Eliminar | 200 / 404 |
| GET | `/estadisticas` | Resumen calculado | 200 |

## Ejemplos (PowerShell)
Crear:
```powershell
$body = @{tipo="UDP"; severidad="alta"; descripcion="Aumento anormal de trafico"; trafico_mbps=120.5; estado="detectado"} | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri "https://TU-URL/incidentes" -ContentType "application/json" -Body $body
```
Listar:
```powershell
Invoke-RestMethod "https://TU-URL/incidentes"
```
Obtener:
```powershell
Invoke-RestMethod "https://TU-URL/incidentes/1"
```
Reemplazar:
```powershell
$body = @{tipo="UDP"; severidad="media"; descripcion="Incidente revisado"; trafico_mbps=80; estado="investigando"} | ConvertTo-Json
Invoke-RestMethod -Method Put -Uri "https://TU-URL/incidentes/1" -ContentType "application/json" -Body $body
```
Modificar parcialmente:
```powershell
$body = @{estado="mitigado"} | ConvertTo-Json
Invoke-RestMethod -Method Patch -Uri "https://TU-URL/incidentes/1" -ContentType "application/json" -Body $body
```
Eliminar:
```powershell
Invoke-RestMethod -Method Delete -Uri "https://TU-URL/incidentes/1"
```

## Seguridad
- Límite de 60 solicitudes por minuto por IP (y 30/minuto para creación).
- Campos validados y textos limitados.
- Máximo 1.000 registros.
- Respuestas de error controladas.
- No se incluyen contraseñas ni tokens en el repositorio.
- Esta API registra incidentes; no mitiga por sí sola ataques DDoS de red.

## Ejecutar localmente
```powershell
python -m venv venv
.env\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Abrir `http://127.0.0.1:8000/docs`.

## Publicar
Publicar como aplicación Python ASGI con comando de inicio:
`uvicorn app.main:app --host 0.0.0.0 --port $PORT`
Configurar el servicio para usar almacenamiento persistente para `incidentes.db`; si el alojamiento no garantiza persistencia de disco, usar PostgreSQL. Tras publicar, verificar HTTPS y actualizar la URL al inicio de este README.

## Historial de trabajo
Ambos integrantes deben realizar commits propios, con mensajes descriptivos y reales. No inventar commits ni atribuir trabajo que no realizaron.
