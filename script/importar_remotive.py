import json
from pathlib import Path
from html.parser import HTMLParser
from script.filtrar_ofertas import buscar_palabras

BASE = Path(__file__).resolve().parent.parent

class ExtratorTexto(HTMLParser):
    def __init__(self):
        super().__init__()
        self.fragmentos = []

    def handle_data(self, texto):
        self.fragmentos.append(texto)

def extraer_texto_html(html):
    extractor = ExtratorTexto()
    extractor.feed(html)
    extractor.close()
    return " ".join(" ".join(extractor.fragmentos).split())


def adaptar_oferta_remotive(oferta):
    return {
        "nombre": oferta["title"],
        "empresa": oferta["company_name"],
        "fecha": oferta["publication_date"][:10],
        "ubicacion_admitida": oferta["candidate_required_location"],
        "modalidad": "remoto",
        "fuente": "Remotive",
        "enlace": oferta["url"],
        "descripcion": extraer_texto_html(oferta.get("description") or ""),
    }

def leer_ofertas_remotive(ruta):
    with ruta.open(encoding="utf-8-sig") as archivo:
        datos = json.load(archivo)

    ofertas = []
    for entrada in datos["jobs"]:
        oferta = adaptar_oferta_remotive(entrada)
        palabras = buscar_palabras(oferta["nombre"], oferta["descripcion"])
        oferta["coincidencias"] =  ", ".join(palabras)
        palabras_titulo = buscar_palabras(oferta["nombre"], "")
        oferta["coincidencias_titulo"] = ", ".join(palabras_titulo)
        ofertas.append(oferta)

    return ofertas

if __name__ == "__main__":
    ofertas = leer_ofertas_remotive(BASE / "salidas" / "remotive.json")

    print(f"Ofertas importadas: {len(ofertas)}")
    for oferta in ofertas:
        coincidencias = oferta["coincidencias"] or "ninguna"
        coincidencias_titulo = oferta["coincidencias_titulo"] or "ninguna"
        print(
            f"{oferta['nombre']} - en el titulo:  {coincidencias_titulo}"
            f" | en título o descripción: {coincidencias}"
        )

