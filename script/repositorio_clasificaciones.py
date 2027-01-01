import psycopg

from psycopg.rows import dict_row


def guardar_clasificaciones_postgres(conexion,clasificacion):
    conexion.execute(
                """
        INSERT INTO public.clasificaciones_jobicy
            (enlace, nombre, descripcion, clasificacion, motivo)
        VALUES
            (%(enlace)s, %(nombre)s, %(descripcion)s,
             %(clasificacion)s, %(motivo)s)
        ON CONFLICT (enlace) DO UPDATE SET
            nombre = EXCLUDED.nombre,
            descripcion = EXCLUDED.descripcion,
            clasificacion = EXCLUDED.clasificacion,
            motivo = EXCLUDED.motivo
        """,
        clasificacion,
    )

def guardar_clasificacion_jobicy(clasificacion):
    with psycopg.connect(
        host="127.0.0.1",
        port=5433,
        dbname="jobfilter",
        user="jobfilter",
        connect_timeout=5,
    )as conexion:
        guardar_clasificaciones_postgres(conexion, clasificacion)


def buscar_clasificacion_postgres(conexion,enlace):
    with conexion.cursor(row_factory=dict_row) as cursor:
        cursor.execute(
            """
            SELECT enlace, nombre, descripcion, clasificacion, motivo
            FROM public.clasificaciones_jobicy
            WHERE enlace = %s
            """,
            (enlace,),  
        )
        return cursor.fetchone()

def leer_clasificaciones_postgres(enlaces: list[str] | None = None )-> dict:
    if enlaces == []:
        return{}

    consulta = """
        SELECT enlace, nombre, descripcion, clasificacion, motivo
        FROM public.clasificaciones_jobicy
    """
    parametros = ()

    if enlaces is not None:
        consulta += " WHERE enlace = ANY(%s)"
        parametros = (enlaces,)

    consulta +=  " ORDER BY enlace"

    with psycopg.connect(
        host="127.0.0.1",
        port=5433,
        dbname="jobfilter",
        user="jobfilter",
        connect_timeout=5,
    ) as conexion:
        with conexion.cursor(row_factory=dict_row) as cursor:
            cursor.execute(consulta,parametros)            
            return{fila["enlace"]: fila for fila in cursor}