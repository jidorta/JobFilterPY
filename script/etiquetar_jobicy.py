import json

from script.clasificar_jobicy import BASE


def main():
    salidas = BASE /"salidas"
    ruta_origen = salidas / "jobicy_clasificacion.json"
    ruta_evaluacion = salidas / "jobicy_evaluacion.json"

    ofertas = json.loads(ruta_origen.read_text(encoding="utf-8"))
    opciones = {
        "1": "backend_java",
        "2": "otro_perfil",
        "3": "dudosa",
    }

    evaluacion = []
    if ruta_evaluacion.is_file():
       evaluacion = json.loads(ruta_evaluacion.read_text(encoding="utf-8"))

    enlaces_etiquetados = {item["enlace"] for item in evaluacion}
    nuevas = 0

    for oferta in ofertas:
        enlace = oferta["enlace"]
        if enlace in enlaces_etiquetados:
            continue


        print(f"\n{oferta['nombre']}\n")
        print(oferta["descripcion"])

        eleccion = input("\n1 Backend Java · 2 Otro perfil · 3 Dudosa: ").strip()
        while eleccion not in opciones:
            eleccion = input("Escribe 1, 2 o 3: ").strip()

        evaluacion.append({
            "enlace": oferta["enlace"],
            "nombre": oferta["nombre"],
            "etiqueta_manual": opciones[eleccion],
            "etiqueta_gemini": oferta["clasificacion"],
        })

        enlaces_etiquetados.add(enlace)
        nuevas += 1

    ruta_evaluacion.write_text(
       json.dumps(evaluacion,ensure_ascii=False,indent=2),
       encoding="utf-8"
    )
    print(f"\nOfertas nuevas etiquetadas: {nuevas}")
    print(f"Total de ofertas en la evaluación {len(evaluacion)}")

if __name__== "__main__":
   main()
    