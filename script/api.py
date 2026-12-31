import json
import os
import psycopg
from script.repositorio_clasificaciones import leer_clasificaciones_postgres
from typing import Literal
from fastapi  import FastAPI, HTTPException, Query
from pydantic import BaseModel
from script.filtrar_ofertas import (buscar_ofertas, clasificar_ubicacion_espana, DATOS, leer_csv,
    procesar)
from script.importar_remotive import leer_ofertas_remotive
from script.importar_jobicy import leer_ofertas_jobicy
from script.clasificar_jobicy import clasificar_ofertas_jobicy
from script.clasificar_jobicy import guardar_clasificaciones
from threading import Lock

class OfertaRespuesta(BaseModel):
    fecha: str
    nombre: str
    descripcion: str
    correo: str | None = None
    coincidencias: str
    modalidad: Literal["remoto", "hibrido", "sin_confirmar"]
    empresa: str  | None = None
    ubicacion_admitida: str  | None = None
    fuente: str  | None = None
    coincidencias_titulo: str  | None = None
    compatibilidad_espana: Literal[
        "compatible","no_compatible","por_confirmar"
    ] | None = None
    clasificacion_ia: str | None = None
    motivo_ia: str | None = None

class BusquedaRespuesta(BaseModel):
    total: int
    ofertas: list[OfertaRespuesta]

app = FastAPI (title= "JobFilterPY")

@app.get("/ofertas", 
         response_model=BusquedaRespuesta, 
         response_model_exclude_unset=True
)
def listar_ofertas(
    palabra: str | None = None,
    modalidad: Literal["remoto", "hibrido", "sin_confirmar"] | None = None,
    desde: str | None = None,
    hasta: str | None = None,
    limite: int = Query(default=20, ge=1, le=100),
    desplazamiento: int = Query(default=0, ge=0),
    orden: Literal["recientes","antiguas"] | None = None,
    fuente: Literal["csv", "remotive", "jobicy"] = "csv",
    excluir_no_compatibles: bool = False,
    clasificacion_ia: Literal["backend_java", "otro_perfil", "dudosa"] | None= None,
):
    salidas = DATOS.parent / "salidas"

    if fuente == "remotive":        
        try:
            validas = leer_ofertas_remotive(salidas / "remotive.json")
        except FileNotFoundError as error:
            raise HTTPException(
                status_code=503,
                detail="Falta la copia local en salidas/remotive.json",
            ) from error

    elif fuente == "jobicy":
        try:
            validas = leer_ofertas_jobicy(salidas / "jobicy.json")               
        except FileNotFoundError as error:
                raise HTTPException(
                    status_code= 503,
                    detail="Falta salidas/jobicy.json. Ejecuta python -m script.actualizar_jobicy",
            )from error

    else:
        filas = leer_csv(DATOS / "ofertas.csv")
        validas, _ = procesar(filas)

      
    try:
        resultados = buscar_ofertas(
            validas,
            palabra = palabra,
            modalidad = modalidad,
            desde = desde,
            hasta = hasta,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    if fuente in ("remotive", "jobicy"):
        for oferta in resultados:
            oferta["compatibilidad_espana"] = clasificar_ubicacion_espana(
                oferta.get("ubicacion_admitida")
            )

        if excluir_no_compatibles:
            resultados = [
                oferta
                for oferta in resultados
                if oferta["compatibilidad_espana"] != "no_compatible"
            ]

    if fuente == "jobicy":
        enlaces = [
            oferta["enlace"] for oferta in resultados if oferta.get("enlace")
        ]

        try:
            por_enlace = leer_clasificaciones_postgres(enlaces)
        except psycopg.OperationalError as error:
            raise HTTPException(
                status_code=503,
                detail="No se pudo conectar con PostgreSQL.",
            )from error

        for oferta in resultados:
            guardada = por_enlace.get(oferta.get("enlace"))
            if guardada is None:
                continue

            if(
                guardada["nombre"] != oferta["nombre"]
                or guardada["descripcion"] != oferta["descripcion"]
            ):
                continue

            oferta["clasificacion_ia"] = guardada["clasificacion"]
            oferta["motivo_ia"] = guardada["motivo"]

    if clasificacion_ia is not None:
        resultados = [
            oferta for oferta in resultados
            if oferta.get("clasificacion_ia") == clasificacion_ia
        ]

    if orden is not None:
        resultados = sorted(
            resultados,
            key=lambda oferta: oferta["fecha"],
            reverse=orden == "recientes",
        )

    pagina = resultados[desplazamiento:desplazamiento + limite]
    return {"total" : len(resultados), "ofertas": pagina}
        
    
    

   

@app.get("/evaluacion/jobicy")
def evaluacion_jobicy():
    from script.evaluar_jobicy import calcular_evaluacion

    try:
        return calcular_evaluacion()
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail="Primero genera la evaluación con python -m script.etiquetar_jobicy."
        )from error

bloqueo_clasificacion_jobicy = Lock()


@app.post("/clasificaciones/jobicy")
def ejecutar_clasificacion_jobicy(
    max_nuevas: int = Query(default=0, ge=0, le=3)
):
    if not bloqueo_clasificacion_jobicy.acquire(blocking=False):
        raise HTTPException(
            status_code=409,
            detail="Ya hay una clasificación de Jobicy en curso",
        )

    try:
        return clasificar_ofertas_jobicy(max_nuevas)
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail="Primero descarga las ofertas de Jobicy.",
        )from error
    finally:
        bloqueo_clasificacion_jobicy.release()


@app.get("/evaluacion/jobicy/pendiente")
def siguiente_oferta_para_evaluar():
    salidas = DATOS.parent / "salidas"
    ruta_clasificaciones = salidas / "jobicy_clasificacion.json"
    ruta_evaluacion = salidas / "jobicy_evaluacion.json"

    if not ruta_clasificaciones.is_file():
        return {"oferta": None}

    clasificaciones = json.loads(ruta_clasificaciones.read_text(encoding="utf-8"))
    revisadas = set()

    if ruta_evaluacion.is_file():
        evaluacion = json.loads(ruta_evaluacion.read_text(encoding="utf-8"))
        revisadas = {item["enlace"] for item in evaluacion}

    for oferta in clasificaciones:
        if oferta["enlace"] not in revisadas:
            return {
                "oferta": {
                    "enlace": oferta["enlace"],
                    "nombre": oferta["nombre"],
                    "descripcion": oferta.get("descripcion", ""),
             },
        }
    return {'oferta': None}

class EtiquetaManualJobicy(BaseModel):
    enlace: str
    etiqueta_manual: Literal["backend_java","otro_perfil", "dudosa"]

bloqueo_clasificacion_jobicy = Lock()
bloqueo_evaluacion_jobicy = Lock()


@app.post("/evaluacion/jobicy/etiquetas")
def guardar_etiqueta_jobicy(peticion: EtiquetaManualJobicy):
    salidas = DATOS.parent / "salidas"
    ruta_clasificaciones = salidas / "jobicy_clasificacion.json"
    ruta_evaluacion = salidas / "jobicy_evaluacion.json"

    with bloqueo_evaluacion_jobicy:
        if not ruta_clasificaciones.is_file():
            raise HTTPException(404, "Primero clasifica las ofertas de Jobicy.")

        clasificaciones = json.loads(
            ruta_clasificaciones.read_text(encoding="utf-8")
        )
        oferta = next(
            (item for item in clasificaciones if item["enlace"]== peticion.enlace),
            None,
        )
        if oferta is None:
            raise HTTPException(404, "No se encontró la oferta clasificada.")

        evaluacion = {}
        if ruta_evaluacion.is_file():
            guardadas = json.loads(ruta_evaluacion.read_text(encoding="utf-8"))
            evaluacion = {item["enlace"]: item for item in guardadas}

        anterior = evaluacion.get(peticion.enlace)
        if anterior is not None:
            if anterior["etiqueta_manual"] == peticion.etiqueta_manual:
                return anterior
            raise HTTPException(409,"Esta oferta ya tiene una etiqueta manual.")

        registro = {
            "enlace": oferta["enlace"],
            "nombre": oferta["nombre"],
            "etiqueta_manual": peticion.etiqueta_manual,
            "etiqueta_gemini": oferta["clasificacion"],
        }

        evaluacion[peticion.enlace] = registro
        guardar_clasificaciones(ruta_evaluacion, evaluacion)
        return registro 
