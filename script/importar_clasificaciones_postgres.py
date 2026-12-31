import json
from getpass import getpass
from pathlib import Path

import psycopg

BASE = Path(__file__).resolve().parent.parent

def main():
    ruta = BASE / "salidas" / "jobicy_clasificacion.json"
    clasificaciones = json.loads(ruta.read_text(encoding="utf-8"))

    contraseña = getpass("Contraseña de PostgreSQL: ")

    with psycopg.connect(
        host="127.0.0.1",
        port=5433,
        dbname="jobfilter",
        user="jobfilter",
        password=contraseña,
    ) as conexion:
        with conexion.cursor() as cursor:
            cursor.executemany(
                """
                INSERT INTO public.clasificaciones_jobicy
                    (enlace, nombre, descripcion, clasificacion, motivo)
                VALUES
                    (%(enlace)s, %(nombre)s, %(descripcion)s,
                     %(clasificacion)s, %(motivo)s)
                ON CONFLICT (enlace) DO NOTHING
                """,
                clasificaciones,
            )
            insertadas = cursor.rowcount

    print(f"Clasificaciones leídas: {len(clasificaciones)}")
    print(f"Clasificaciones insertadas: {insertadas}")


if __name__ == "__main__":
    main()