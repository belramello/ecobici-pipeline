import zipfile
from pathlib import Path

import pandas as pd

#se sube dos niveles de exploración para llegar a la carpeta del proyecto y luego se accede a la carpeta data/raw donde se encuentran los datos
carpeta_proyecto = Path(__file__).resolve().parents[1]
carpeta_raw = carpeta_proyecto / "data" / "raw"


def abrir_archivo(ruta_archivo):
    if ruta_archivo.suffix == ".zip":
        archivo_zip = zipfile.ZipFile(ruta_archivo)
        nombre_csv_interno = archivo_zip.namelist()[0]
        print("Archivo dentro del ZIP:", nombre_csv_interno)
        return archivo_zip.open(nombre_csv_interno)
    return open(ruta_archivo, "rb")

def explorar_archivo(ruta_archivo):
    print("=" * 70)
    print("ARCHIVO:", ruta_archivo.name)

    # 3.a) Leer solo las primeras 1000 filas, todo como texto
    with abrir_archivo(ruta_archivo) as archivo:
        muestra = pd.read_csv(archivo, nrows=1000, dtype=str, encoding="utf-8-sig")

    # 3.b) Mostrar los nombres de las columnas
    print("Columnas:", list(muestra.columns))

    # 3.c) Mostrar 3 filas de ejemplo
    print(muestra.head(3).T)

    # 3.d) Contar el total de filas, leyendo de a pedazos
    total_filas = 0
    with abrir_archivo(ruta_archivo) as archivo:
        for pedazo in pd.read_csv(archivo, dtype=str, usecols=[0],
                                  chunksize=500_000, encoding="utf-8-sig"):
            total_filas += len(pedazo)
    print("Total de filas:", total_filas)

def run():
    for ruta_archivo in sorted(carpeta_raw.iterdir()):
        explorar_archivo(ruta_archivo)


# PASO 5: si ejecuto este archivo directamente, que arranque
if __name__ == "__main__":
    run()