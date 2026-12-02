from datetime import datetime, timezone
import sqlite3
from typing import Optional

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, ConfigDict
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from .database import conectar, inicializar

limiter = Limiter(key_func=get_remote_address, default_limits=["60/minute"])
app = FastAPI(title="FiveM Shield API", version="1.0.0")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

SEVERIDADES = {"baja", "media", "alta", "critica"}
ESTADOS = {"detectado", "investigando", "mitigado", "cerrado"}

class IncidenteIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tipo: str = Field(min_length=2, max_length=30)
    severidad: str
    descripcion: str = Field(min_length=5, max_length=500)
    trafico_mbps: float = Field(ge=0, le=1_000_000)
    estado: str = "detectado"

class IncidentePatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tipo: Optional[str] = Field(default=None, min_length=2, max_length=30)
    severidad: Optional[str] = None
    descripcion: Optional[str] = Field(default=None, min_length=5, max_length=500)
    trafico_mbps: Optional[float] = Field(default=None, ge=0, le=1_000_000)
    estado: Optional[str] = None

def validar_categoria(severidad, estado):
    if severidad not in SEVERIDADES:
        raise HTTPException(status_code=400, detail="severidad debe ser baja, media, alta o critica")
    if estado not in ESTADOS:
        raise HTTPException(status_code=400, detail="estado debe ser detectado, investigando, mitigado o cerrado")

def obtener(conn, incidente_id):
    fila = conn.execute("SELECT * FROM incidentes WHERE id=?", (incidente_id,)).fetchone()
    return dict(fila) if fila else None

@app.on_event("startup")
def startup():
    inicializar()

@app.get("/")
def inicio():
    return {
        "nombre": "FiveM Shield API",
        "descripcion": "Registro y monitoreo académico de incidentes de seguridad FiveM",
        "version": "1.0.0",
        "rutas": ["/incidentes", "/incidentes/{id}", "/estadisticas"]
    }

@app.get("/incidentes")
@limiter.limit("60/minute")
def listar_incidentes(request: Request, severidad: Optional[str] = Query(default=None)):
    if severidad and severidad not in SEVERIDADES:
        raise HTTPException(status_code=400, detail="Filtro severidad inválido")
    with conectar() as conn:
        if severidad:
            filas = conn.execute("SELECT * FROM incidentes WHERE severidad=? ORDER BY id", (severidad,)).fetchall()
        else:
            filas = conn.execute("SELECT * FROM incidentes ORDER BY id").fetchall()
        return [dict(f) for f in filas]

@app.get("/incidentes/{incidente_id}")
def obtener_incidente(incidente_id: int):
    with conectar() as conn:
        dato = obtener(conn, incidente_id)
    if dato is None:
        raise HTTPException(status_code=404, detail="Incidente no encontrado")
    return dato

@app.post("/incidentes", status_code=201)
@limiter.limit("30/minute")
def crear_incidente(request: Request, datos: IncidenteIn):
    validar_categoria(datos.severidad, datos.estado)
    with conectar() as conn:
        total = conn.execute("SELECT COUNT(*) FROM incidentes").fetchone()[0]
        if total >= 1000:
            raise HTTPException(status_code=400, detail="Límite de 1000 incidentes alcanzado")
        fecha = datetime.now(timezone.utc).isoformat()
        cur = conn.execute(
            "INSERT INTO incidentes(tipo,severidad,descripcion,fecha,trafico_mbps,estado) VALUES(?,?,?,?,?,?)",
            (datos.tipo, datos.severidad, datos.descripcion, fecha, datos.trafico_mbps, datos.estado)
        )
        nuevo = obtener(conn, cur.lastrowid)
    return nuevo

@app.put("/incidentes/{incidente_id}")
def reemplazar_incidente(incidente_id: int, datos: IncidenteIn):
    validar_categoria(datos.severidad, datos.estado)
    with conectar() as conn:
        if obtener(conn, incidente_id) is None:
            raise HTTPException(status_code=404, detail="Incidente no encontrado")
        conn.execute(
            "UPDATE incidentes SET tipo=?, severidad=?, descripcion=?, trafico_mbps=?, estado=? WHERE id=?",
            (datos.tipo, datos.severidad, datos.descripcion, datos.trafico_mbps, datos.estado, incidente_id)
        )
        return obtener(conn, incidente_id)

@app.patch("/incidentes/{incidente_id}")
def modificar_incidente(incidente_id: int, datos: IncidentePatch):
    cambios = datos.model_dump(exclude_unset=True)
    if not cambios:
        raise HTTPException(status_code=400, detail="Debe enviar al menos un campo")
    with conectar() as conn:
        actual = obtener(conn, incidente_id)
        if actual is None:
            raise HTTPException(status_code=404, detail="Incidente no encontrado")
        nuevo = {**actual, **cambios}
        validar_categoria(nuevo["severidad"], nuevo["estado"])
        conn.execute(
            "UPDATE incidentes SET tipo=?, severidad=?, descripcion=?, trafico_mbps=?, estado=? WHERE id=?",
            (nuevo["tipo"], nuevo["severidad"], nuevo["descripcion"], nuevo["trafico_mbps"], nuevo["estado"], incidente_id)
        )
        return obtener(conn, incidente_id)

@app.delete("/incidentes/{incidente_id}")
def eliminar_incidente(incidente_id: int):
    with conectar() as conn:
        cur = conn.execute("DELETE FROM incidentes WHERE id=?", (incidente_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Incidente no encontrado")
    return JSONResponse(status_code=200, content={"mensaje": "Incidente eliminado", "id": incidente_id})

@app.get("/estadisticas")
def estadisticas():
    with conectar() as conn:
        total, promedio = conn.execute("SELECT COUNT(*), COALESCE(AVG(trafico_mbps),0) FROM incidentes").fetchone()
        altos = conn.execute("SELECT COUNT(*) FROM incidentes WHERE severidad='alta'").fetchone()[0]
        criticos = conn.execute("SELECT COUNT(*) FROM incidentes WHERE severidad='critica'").fetchone()[0]
    return {"total_incidentes": total, "incidentes_altos": altos, "incidentes_criticos": criticos, "trafico_promedio_mbps": round(promedio, 2)}
