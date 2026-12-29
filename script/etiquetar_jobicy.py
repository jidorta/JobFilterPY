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
    for oferta in ofertas:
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

    ruta_evaluacion.write_text(
       json.dumps(evaluacion,ensure_ascii=False,indent=2),
       encoding="utf-8"
    )
    print(f"\nOfertas etiquetadas: {len(evaluacion)}")

if __name__== "__main__":
   main()
    