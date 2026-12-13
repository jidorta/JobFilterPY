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
- Filtrado mediante palabras clave.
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

## Ejecución

Desde la raíz del proyecto:

```bash
python script/filtrar_ofertas.py
```

No requiere dependencias externas.

## Resultados

La aplicación genera automáticamente dos archivos:

- ofertas-validas.csv
- ofertas-rechazadas.csv

Las ofertas rechazadas incluyen el motivo del rechazo.

## Futuras mejoras

- Generación de informes estadísticos.
- Filtrado por ubicación y modalidad de trabajo.
- Integración con API de empleo.
- Persistencia en base de datos.
- Incorporación de inteligencia artificial.

## Contexto

Proyecto personal desarrollado con apoyo de inteligencia
artificial para aplicar los conocimientos adquiridos durante
mi formación en programación con Python e IA.

## Autor

José Ibán Dorta Piñero