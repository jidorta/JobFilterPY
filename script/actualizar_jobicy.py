import json
from pathlib import Path
from urllib.request import urlopen


BASE = Path(__file__).resolve().parent.parent
DESTINO = BASE / "salidas" / "jobicy.json"
URL = "https://jobicy.com/api/jobs?geo=europe&industry=engineering&tag=java&count=5"

def main():
    with urlopen(URL,timeout=15) as respuesta:
        datos = json.load(respuesta)

    if not isinstance(datos,dict) or not isinstance(datos.get("jobs"), list):
        raise SystemExit("Jobicy no devolvió una lista de ofertas.")


    DESTINO.parent.mkdir(exist_ok=True)
    temporal = DESTINO.with_suffix(".tmp")
    temporal.write_text(
        json.dumps(datos,ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    temporal.replace(DESTINO)

    print(f"Ofertas de Jobicy guardadas: {len(datos['jobs'])}")

if __name__ == "__main__":
    main()