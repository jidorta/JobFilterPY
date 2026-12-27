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

    clasificaciones = []

    for oferta in candidatas:
        print(f"\n{oferta['nombre']}", flush=True)

        resultado = clasificar_con_gemini({
            "titulo": oferta["nombre"],
            "descripcion": oferta["descripcion"],
        })

        clasificaciones.append({
            "enlace": oferta["enlace"],
            "nombre": oferta["nombre"],
            "clasificacion": resultado["clasificacion"],
            "motivo": resultado["motivo"]
        })

        ruta_salida = BASE / "salidas" / "jobicy_clasificacion.json"
        ruta_salida.write_text(
            json.dumps(clasificaciones,ensure_ascii=False,indent=2),
            encoding="utf-8",
        )
       

if __name__== "__main__":
    main()