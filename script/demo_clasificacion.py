from script.filtrar_ofertas import buscar_palabras
import argparse
import json
import os
from urllib.request import Request,urlopen

def clasificar_con_gemini(oferta):
    clave = os.environ.get("GEMINI_API_KEY")
    if not clave:
        raise SystemExit("Configura GEMINI_API_KEY en esta terminal.")

    instruccion = (
        "Clasifica el puesto como backend_java, otro perfil o dudosa. "
        "Mencionar Java en la descripción no basta para que sea backend Java."
        "Devuelve JSON con clasfificacion y motivo. "
    )
    anuncio =f"{oferta['titulo']}\n{oferta['descripcion']}"
    cuerpo = {
        "systemInstruction": {"parts": [{"text": instruccion}]},
        "contents": [{"parts": [{"text": anuncio}]}],
        "generationConfig": {"responseMimeType": "application/json"},
    }

    peticion = Request(
        "https://generativelanguage.googleapis.com/v1beta/models/"
        "gemini-3.1-flash-lite:generateContent",
        data = json.dumps(cuerpo).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key":clave},
        method="POST"
    )

    try:
        with urlopen(peticion,timeout=60) as respuesta:
            datos = json.load(respuesta)
    except TimeoutError:
        raise SystemExit(
            "Gemini tardó demasiado en responder. Prueba de nuevo más tarde."
        )from None

    partes = datos["candidates"][0]["content"]["parts"]
    texto = "".join(parte.get("text","") for parte in partes if not parte.get("thought"))
    resultado = json.loads(texto)
    clasificacion = "_".join(resultado["clasificacion"].lower().split())

    if clasificacion not in {"backend_java","otro_perfil","dudosa"}:
        raise ValueError(f"Clasificación inesperada de Gemini: {clasificacion}")

    resultado["clasificacion"] = clasificacion
    return resultado 


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gemini", action="store_true")
    argumentos = parser.parse_args()
    ejemplos = [
        {
            "titulo": "Desarrollador Backend Java",
            "descripcion": "Desarrollar APIs REST con Java y Spring Boot.",
            "clasificacion_esperada": "backend_java",
        },
        {
            "titulo": "Desarrollador Frontend React",
            "descripcion": "Crear interfaces con React y consumir una API escrita en Java.",
            "clasificacion_esperada": "otro_perfil",
        }
    ]

    for oferta in ejemplos:
        palabras = buscar_palabras(oferta["titulo"], oferta["descripcion"])
        print(oferta["titulo"])
        print(f" El filtro encuentra Java: { 'si' if 'java' in palabras else 'no'}")
        print(f" Clasificacion esperada: {oferta['clasificacion_esperada']}")

        if argumentos.gemini:
            resultado = clasificar_con_gemini(oferta)
            print(f" Gemini: {resultado['clasificacion']}")
            print(f" Motivo: {resultado['motivo']}")


if __name__== "__main__":
    main()