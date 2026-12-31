import json
from pathlib import Path

import argparse
from script.filtrar_ofertas import buscar_palabras
from script.importar_jobicy import leer_ofertas_jobicy
from script.demo_clasificacion import clasificar_con_gemini

from script.repositorio_clasificaciones import(
    guardar_clasificacion_jobicy,
    leer_clasificaciones_postgres,
)

BASE = Path(__file__).resolve().parent.parent

def guardar_clasificaciones(ruta_salida,guardadas_por_enlace):
    temporal = ruta_salida.with_suffix(".json.tmp")
    temporal.write_text(
        json.dumps(
            list(guardadas_por_enlace.values()),
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8"
    )
    temporal.replace(ruta_salida)

def clasificar_ofertas_jobicy(max_nuevas: int)-> dict[str,int]:
    ofertas = leer_ofertas_jobicy(BASE / "salidas"/ "jobicy.json")
    candidatas = [
        oferta
        for oferta in ofertas
        if "java" in buscar_palabras(oferta["nombre"], oferta["descripcion"])
    ]

    print(f"Ofertas seleccionadas: {len(candidatas)}")

    enlaces = [oferta["enlace"] for oferta in candidatas]
    guardadas_por_enlace = leer_clasificaciones_postgres(enlaces)

    
    reutilizadas = 0
    llamadas_gemini = 0
    pendientes = 0

    for oferta in candidatas:
        enlace = oferta["enlace"]
        nombre = oferta["nombre"]
        descripcion = oferta["descripcion"]
        guardada = guardadas_por_enlace.get(enlace)

        if (
            guardada is not None
            and guardada.get("nombre") == nombre
            and guardada.get("descripcion") == descripcion
        ):

            reutilizadas += 1
            print(f"Reutilizada: {nombre}")
            continue

        if llamadas_gemini >= max_nuevas:            
            pendientes += 1
            continue

        print(f"Clasificando con Gemini: {nombre}", flush=True)
        llamadas_gemini += 1
        resultado = clasificar_con_gemini({
            "titulo": nombre,
            "descripcion": descripcion,
        })

        clasificacion = {
            "enlace": enlace,
            "nombre": nombre,
            "descripcion": descripcion,
            "clasificacion": resultado["clasificacion"],
            "motivo": resultado["motivo"],
        }
        guardar_clasificacion_jobicy(clasificacion)
        guardadas_por_enlace[enlace] = clasificacion

    return{
        "reutilizadas" : reutilizadas,
        "llamadas_gemini": llamadas_gemini,
        "pendientes": pendientes
    }

def main(argv=None):
    
    parser = argparse.ArgumentParser(description="Clasifica ofertas de Jobicy. ")
    parser.add_argument(
        "--max-nuevas",
        type=int,
        default=3,
        help="Máximo de llamadas a Gemini en esta ejecución",
    )
    argumentos = parser.parse_args(argv)

    if argumentos.max_nuevas < 0:
        parser.error("--max-nuevas debe ser cero o mayor.")

    resumen = clasificar_ofertas_jobicy(argumentos.max_nuevas)

    print(f"Clasificaciones reutilizadas: {resumen['reutilizadas']}")
    print(f"Llamadas a Gemini:  {resumen['llamadas_gemini']}")
    print(f"Ofertas pendientes: {resumen['pendientes']}")

   
if __name__== "__main__":
    main()