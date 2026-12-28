import json
from pathlib import Path

from script.filtrar_ofertas import buscar_palabras
from script.importar_jobicy import leer_ofertas_jobicy
from script.demo_clasificacion import clasificar_con_gemini

BASE = Path(__file__).resolve().parent.parent

def main():
    ofertas = leer_ofertas_jobicy(BASE / "salidas" / "jobicy.json")

    candidatas = [
        oferta
        for oferta in ofertas
        if "java" in buscar_palabras(oferta["nombre"], oferta["descripcion"])
    ][:3]

    print(f"Ofertas seleccionadas: {len(candidatas)}")

    ruta_salida = BASE / "salidas" / "jobicy_clasificacion.json"
    guardadas_por_enlace = {}

    if ruta_salida.is_file():
        with ruta_salida.open(encoding="utf-8") as archivo:
            guardadas = json.load(archivo)

        guardadas_por_enlace = {
            item["enlace"]: item for item in guardadas
        }
    reutilizadas = 0
    llamadas_gemini = 0

    clasificaciones = []

    for oferta in candidatas:
        enlace = oferta["enlace"]
        nombre = oferta["nombre"]
        descripcion = oferta["descripcion"]
        guardada = guardadas_por_enlace.get(enlace)

        if(
            guardada is not None
            and guardada.get("nombre") == nombre
            and guardada.get("descripcion") == descripcion

        ):
    
            clasificaciones.append(guardada)
            reutilizadas += 1
            print(f"Reutilizada: {nombre}")
            continue

        print(f"Clasificando con Gemini: {nombre}",flush=True)
        llamadas_gemini +=1
        resultado = clasificar_con_gemini({
            "titulo": nombre,
            "descripcion": descripcion,
        })

        clasificaciones.append({
            "enlace": enlace,
            "nombre": nombre,
            "descripcion": descripcion,
            "clasificacion": resultado["clasificacion"],
            "motivo": resultado["motivo"],
        })
        
    ruta_salida.write_text(
        json.dumps(clasificaciones,ensure_ascii=False,indent=2),
        encoding="utf-8",
    )

    print(f"Clasificaciones reutilizadas: {reutilizadas}")
    print(f"Llamadas a Gemini: {llamadas_gemini}")

if __name__== "__main__":
    main()