import json

from sklearn.metrics import confusion_matrix

from script.clasificar_jobicy import BASE 

def calcular_evaluacion():
    ruta = BASE / "salidas" / "jobicy_evaluacion.json"
    ofertas = json.loads(ruta.read_text(encoding="utf-8"))

    etiquetas = ["backend_java", "otro_perfil", "dudosa"]
    manuales = [oferta["etiqueta_manual"] for oferta in ofertas]
    predcciones = [oferta["etiqueta_gemini"] for oferta in ofertas]
    matriz = confusion_matrix(manuales,predcciones,labels=etiquetas)

    return{
        "total": len(ofertas),
        "etiquetas": etiquetas,
        "matriz": matriz.tolist(),
        "coincidencias": int (matriz.trace()),
        "backend_java_omitidas" : int(matriz[0, 1:].sum()),
        "desacuerdos": [
            oferta for oferta in ofertas
            if oferta["etiqueta_manual"] != oferta["etiqueta_gemini"]
        ],
    }


def main():
    ruta = BASE / "salidas" / "jobicy_evaluacion.json"
    ofertas = json.loads(ruta.read_text(encoding="utf-8"))

    etiquetas = ["backend_java", "otro_perfil", "dudosa"]
    manuales = [oferta["etiqueta_manual"] for oferta in ofertas]
    predicciones = [oferta["etiqueta_gemini"] for oferta in ofertas]

    matriz = confusion_matrix(manuales,predicciones,labels=etiquetas)

    print(f"Ofertas evaluadas: {len(ofertas)}")
    print("Filas: tus etiquetas. Columnas: etiquetas de Gemini.")
    print(f"Orden de las etiquetas: {', '.join(etiquetas)}")
    print(matriz)

    print ("\nDesacuerdos:")
    desacuerdos = 0

    for oferta in ofertas:
        manual = oferta["etiqueta_manual"]
        gemini = oferta["etiqueta_gemini"]
        if manual != gemini:
            desacuerdos += 1
            print(f"- {oferta['nombre']}: tu -> {manual}, Gemini -> {gemini}")

    print(f"\nCoincidencias: {len(ofertas) - desacuerdos} de {len(ofertas)}")
    print(f"Ofertas Backend Java que el filtro dejaría fuera: {matriz[0, 1:].sum()}")


if __name__== "__main__":
    main()