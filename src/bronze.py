"""Capa Bronze: copia fiel de los archivos originales, guardada en Parquet."""

from datetime import datetime
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

# PASO 1: dónde están las carpetas
carpeta_proyecto = Path(__file__).resolve().parents[1]
carpeta_raw = carpeta_proyecto / "data" / "raw"
carpeta_bronze = carpeta_proyecto / "data" / "bronze"

# PASO 2: la lista de archivos a cargar
ARCHIVOS = {
    "recorridos": {
        2016: "recorridos-realizados-2016.zip",
        2019: "recorridos-realizados-2019.zip",
        2024: "recorridos-realizados-2024.zip",
    },
    "usuarios": {
        2016: "usuarios-ecobici-2016.csv",
        2019: "usuarios_ecobici_2019.csv",
        2024: "usuarios_ecobici_2024.csv",
    },
}


# PASO 3: cargar UN archivo en bronze
def ingestar_archivo(tipo, anio, nombre_archivo):
    ruta_archivo = carpeta_raw / nombre_archivo

    # 3.a) Preparar la carpeta de destino, por ejemplo bronze/recorridos/anio=2019
    carpeta_destino = carpeta_bronze / tipo / f"anio={anio}"
    carpeta_destino.mkdir(parents=True, exist_ok=True)
    ruta_destino = carpeta_destino / "data.parquet"

    # 3.b) ¿Es ZIP o CSV?
    if ruta_archivo.suffix == ".zip":
        compresion = "zip"
    else:
        compresion = None

    fecha_ingesta = datetime.now().isoformat(timespec="seconds")
    total_filas = 0
    escritor = None

    # 3.c) Leer de a pedazos de 500 mil filas
    pedazos = pd.read_csv(
        ruta_archivo,
        compression=compresion,
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
        chunksize=500_000,
    )

    for pedazo in pedazos:
        # 3.d) Agregar las 3 columnas de metadatos
        pedazo["_archivo_origen"] = nombre_archivo
        pedazo["_fecha_ingesta"] = fecha_ingesta
        pedazo["_anio"] = str(anio)

        # 3.e) Escribir el pedazo en el archivo Parquet
        tabla = pa.Table.from_pandas(pedazo, preserve_index=False)
        if escritor is None:
            escritor = pq.ParquetWriter(ruta_destino, tabla.schema)
        escritor.write_table(tabla)

        total_filas += len(pedazo)

    # 3.f) Cerrar el archivo
    escritor.close()

    print(f"Bronze | {tipo} {anio}: {total_filas:,} filas")
    return total_filas


# PASO 4: cargar TODOS los archivos
def run():
    for tipo, archivos_por_anio in ARCHIVOS.items():
        for anio, nombre_archivo in archivos_por_anio.items():
            ingestar_archivo(tipo, anio, nombre_archivo)


if __name__ == "__main__":
    run()