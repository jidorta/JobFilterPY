import json

from script.filtrar_ofertas import buscar_palabras
from script.importar_remotive import BASE, extraer_texto_html

def adaptar_oferta_jobicy(entrada):
    nombre = entrada["jobTitle"]
    descripcion = extraer_texto_html(entrada.get("jobDescription") or "")

    return {
        "nombre": nombre,
        "empresa": entrada["companyName"],
        "fecha": entrada["pubDate"][:10],
        "ubicacion_admitida": entrada.get("jobGeo") or "Sin confirmar",
        "modalidad": "remoto",
        "fuente": "Jobicy",
        "enlace": entrada["url"],
        "descripcion": descripcion,
        "coincidencias": ", ".join(buscar_palabras(nombre,descripcion)),
        "coincidencias_titulo": ", ".join(buscar_palabras(nombre, "")),
    }

def leer_ofertas_jobicy(ruta):
    with ruta.open(encoding="utf-8-sig") as archivo:
        datos = json.load(archivo)

    return[adaptar_oferta_jobicy(entrada) for entrada in datos["jobs"]]

if __name__ == "__main__":
    ofertas = leer_ofertas_jobicy(BASE /"salidas" / "jobicy.json")
    print(f"Ofertas adaptadas: {len(ofertas)}")

    for oferta in ofertas:
        print(f"{oferta['nombre']} | {oferta['empresa']} | {oferta['ubicacion_admitida']}")

