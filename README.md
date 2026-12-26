# JobFilterPy

Aplicación desarrollada en Python para automatizar el filtrado,
normalización y validación de ofertas de empleo desde archivos CSV.

## Objetivo

Facilitar la búsqueda de empleo mediante la identificación
automática de ofertas que coincidan con un conjunto de
palabras clave previamente configuradas.

## Funcionalidades

- Lectura de archivos CSV.
- Normalización de textos.
- Eliminación de espacios y tildes.
- Validación de correos electrónicos.
- Validación y normalización de fechas.
- Detección de modalidad a partir de la descripción de la oferta.
- Búsqueda por palabra clave y modalidad, por separado o combinadas.
- Detección de ofertas duplicadas.
- Clasificación de ofertas válidas y rechazadas.
- Exportación de resultados a CSV.

## Tecnologías

- Python 3
- CSV
- Pathlib
- Datetime
- Expresiones regulares
- Unicodedata
- argparse

## Ejecución

Desde la raíz del proyecto, ejecuta el script para procesar `datos/ofertas.csv`:

```powershell
python script/filtrar_ofertas.py
```

Para buscar ofertas por palabra clave y modalidad:

```powershell
python script/filtrar_ofertas.py --palabra JAVA --modalidad remoto
```
Para buscar ofertas publicadas desde una fecha, incluyendo ese día:

```powershell
python script/filtrar_ofertas.py --desde 2026-12-13 --palabra JAVA --modalidad remoto
```

```powershell
python script/filtrar_ofertas.py --desde 2026-12-12 --hasta 2026-12-13
```
Puedes usar `--desde` por separado o combinarlo con los otros filtros.
Puedes usar `--hasta` por separado o combinarlo con los otros filtros.

Con el CSV de ejemplo, esta búsqueda devuelve «Programador Java».
Puedes usar `--palabra` y `--modalidad` por separado o combinarlos.
Las modalidades disponibles son `remoto`, `hibrido` y `sin_confirmar`.

El script utiliza la biblioteca estándar de Python.

## API local con FastAPI

Desde la raíz del proyecto, instala las dependencias y arranca la API:

```powershell
python -m pip install -r requirements.txt
python -m uvicorn script.api:app --reload
```

Abre la [documentación interactiva](http://127.0.0.1:8000/docs) para probar `GET /ofertas`.
Puedes combinar los filtros `palabra`, `modalidad`, `desde` y `hasta`.

[Ejemplo de búsqueda de Java remoto](http://127.0.0.1:8000/ofertas?palabra=JAVA&modalidad=remoto).
Con el CSV de ejemplo, devuelve «Programador Java» en formato JSON.

Si la búsqueda no encuentra ofertas, devuelve `{"total": 0, "ofertas": []}`.
Si la fecha inicial es posterior a la final, devuelve un error HTTP 400.

### Paginación de ofertas

`GET /ofertas` admite dos parámetros opcionales:

- `limite` indica cuántas ofertas se devuelven como máximo. Acepta valores de 1 a 100 y su valor por defecto es 20.
- `desplazamiento` indica cuántas ofertas se saltan. Su valor por defecto es 0.

Con Uvicorn en marcha, abre estas dos URLs para probar la paginación:

- [Primeras dos ofertas](http://127.0.0.1:8000/ofertas?limite=2&desplazamiento=0)
- [Siguientes dos ofertas](http://127.0.0.1:8000/ofertas?limite=2&desplazamiento=2)

Con el CSV de ejemplo, ambas respuestas devuelven `total: 4` y dos ofertas distintas.
`total` cuenta todas las coincidencias de la búsqueda y `ofertas` contiene las de la página solicitada.

## Ofertas de Remotive desde una copia local

JobFilterPY puede mostrar ofertas de Remotive a partir de un archivo JSON local.

1. Abre la [consulta de ejemplo de Remotive](https://remotive.com/api/remote-jobs?search=java&limit=5).
2. Guarda la respuesta JSON completa como `salidas/remotive.json` en la raíz del proyecto.
3. Arranca FastAPI y Angular siguiendo las instrucciones anteriores.
4. En la pantalla de búsqueda, selecciona **Remotive** y pulsa **Buscar**.
   Deja vacía la palabra clave si quieres ver todas las ofertas de la copia.

También puedes comprobar la carga desde la API local en
[`GET /ofertas?fuente=remotive&limite=2`](http://127.0.0.1:8000/ofertas?fuente=remotive&limite=2).

La interfaz muestra la empresa, la ubicación admitida y el enlace original,
con Remotive como fuente. FastAPI lee la copia local en cada búsqueda.
Para refrescar los datos, reemplaza el JSON por una respuesta nueva.

## Resultados

La aplicación genera estos archivos en `salidas/`:

- `ofertas-validas.csv` contiene las ofertas válidas.
- `ofertas-rechazadas.csv` contiene las ofertas rechazadas y el motivo del rechazo.

Cuando indicas una palabra clave o una modalidad, la aplicación también
muestra las coincidencias en la terminal y las guarda en `ofertas-filtradas.csv`.
Cada búsqueda reemplaza ese archivo. Si no hay coincidencias, solo se guarda
la cabecera.

## Pruebas

Para instalar `pytest` y ejecutar las pruebas desde la raíz del proyecto:

```powershell
python -m pip install pytest
python -m pytest -q
```

## Futuras mejoras

- Generación de informes estadísticos.
- Filtrado por ubicación
- Integración con API de empleo.
- Persistencia en base de datos.
- Incorporación de inteligencia artificial.

## Contexto

Proyecto personal desarrollado con apoyo de inteligencia
artificial para aplicar los conocimientos adquiridos durante
mi formación en programación con Python e IA.

## Autor

José Ibán Dorta Piñero