from typing import Literal

from fastapi  import FastAPI, HTTPException, Query
from pydantic import BaseModel
from script.filtrar_ofertas import DATOS, buscar_ofertas, leer_csv, procesar
class OfertaRespuesta(BaseModel):
    fecha: str
    nombre: str
    descripcion: str
    correo: str
    coincidencias: str
    modalidad: Literal["remoto", "hibrido", "sin_confirmar"]

class BusquedaRespuesta(BaseModel):
    total: int
    ofertas: list[OfertaRespuesta]

app = FastAPI (title= "JobFilterPY")

@app.get("/ofertas", response_model=BusquedaRespuesta)
def listar_ofertas(
    palabra: str | None = None,
    modalidad: Literal["remoto", "hibrido", "sin_confirmar"] | None = None,
    desde: str | None = None,
    hasta: str | None = None,
    limite: int = Query(default=20, ge=1, le=100),
    desplazamiento: int = Query(default=0, ge=0),
    orden: Literal["recientes","antiguas"] | None = None,
):
    filas = leer_csv(DATOS / "ofertas.csv")
    validas, _ = procesar(filas)

    try:

        resultados = buscar_ofertas(
            validas,
            palabra = palabra,
            modalidad=modalidad,
            desde=desde,
            hasta=hasta,
        )
    except ValueError as error:
        raise HTTPException(status_code= 400, detail=str(error)) from error

    if orden is not None:
        resultados = sorted(
            resultados,
            key=lambda oferta: oferta["fecha"],
            reverse=orden == "recientes"
        )
    
    pagina = resultados[desplazamiento:desplazamiento + limite]
    return {"total": len(resultados), "ofertas":pagina}

