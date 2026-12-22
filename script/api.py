from typing import Literal

from fastapi import FastAPI, HTTPException

from script.filtrar_ofertas import DATOS, buscar_ofertas, leer_csv, procesar

app = FastAPI (title= "JobFilterPY")

@app.get("/ofertas")
def listar_ofertas(
    palabra: str | None = None,
    modalidad: Literal["remoto", "hibrido", "sin_confirmar"] | None = None,
    desde: str | None = None,
    hasta: str | None = None,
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
    

    return {"total": len(resultados), "ofertas":resultados}

