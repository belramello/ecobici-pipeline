"""Reportes finales: se arman con las tablas de gold y se guardan en CSV."""

from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

carpeta_proyecto = Path(__file__).resolve().parents[1]
carpeta_bronze = carpeta_proyecto / "data" / "bronze"
carpeta_silver = carpeta_proyecto / "data" / "silver"
carpeta_gold = carpeta_proyecto / "data" / "gold"
carpeta_reportes = carpeta_gold / "reportes"

ANIOS = [2016, 2019, 2024]

# Que los textos ocupen poca memoria
pd.set_option("mode.string_storage", "pyarrow")


# =====================================================================
# Funciones de ayuda
# =====================================================================
def leer_gold(nombre, columnas=None):
    """Lee una tabla de gold. 'fact_viajes' es una carpeta con un archivo por año."""
    if nombre == "fact_viajes":
        ruta = carpeta_gold / "fact_viajes"
    else:
        ruta = carpeta_gold / f"{nombre}.parquet"
    return pd.read_parquet(ruta, columns=columnas, dtype_backend="numpy_nullable")


def contar_filas(ruta):
    """Cuántas filas tiene un Parquet (leyendo solo su 'etiqueta')."""
    return pq.read_metadata(ruta).num_rows


def guardar_reporte(df, nombre_archivo):
    carpeta_reportes.mkdir(parents=True, exist_ok=True)
    df.to_csv(carpeta_reportes / nombre_archivo, index=False)
    print(f"Reporte | {nombre_archivo}: {len(df)} filas")


# =====================================================================
# Reporte 1: viajes por año y mes
# =====================================================================
def reporte_viajes_por_mes(viajes):
    reporte = (
        viajes.groupby(["anio", "mes"])
        .size()
        .reset_index(name="cantidad_viajes")
    )
    guardar_reporte(reporte, "viajes_por_mes.csv")


# =====================================================================
# Reporte 2: top 10 estaciones de origen por año
# =====================================================================
def reporte_top10_estaciones(viajes, dim_estacion):
    conteo = (
        viajes.groupby(["anio", "id_estacion_origen"])
        .size()
        .reset_index(name="cantidad_viajes")
    )
    # Ordenar de más viajes a menos, dentro de cada año
    conteo = conteo.sort_values(["anio", "cantidad_viajes"], ascending=[True, False])
    # Numerar 1, 2, 3... dentro de cada año y quedarse con los primeros 10
    conteo["ranking"] = conteo.groupby("anio").cumcount() + 1
    top10 = conteo[conteo["ranking"] <= 10]

    # Traer el nombre de la estación desde dim_estacion
    top10 = top10.merge(
        dim_estacion[["id_estacion", "nombre_estacion"]],
        left_on="id_estacion_origen", right_on="id_estacion", how="left",
    )
    reporte = top10[["anio", "ranking", "nombre_estacion", "cantidad_viajes"]]
    guardar_reporte(reporte, "top10_estaciones_por_anio.csv")


# =====================================================================
# Reporte 3: duración promedio por rango etario y género
# =====================================================================
def reporte_duracion_por_rango_y_genero(viajes, dim_usuario):
    # Solo los viajes cuyo usuario está en dim_usuario (inner join)
    con_usuario = viajes[["id_usuario", "duracion_min"]].merge(
        dim_usuario[["id_usuario", "rango_etario", "genero"]],
        on="id_usuario", how="inner",
    )
    reporte = (
        con_usuario.groupby(["rango_etario", "genero"])
        .agg(cantidad_viajes=("duracion_min", "size"),
             duracion_promedio_min=("duracion_min", "mean"))
        .reset_index()
    )
    reporte["duracion_promedio_min"] = reporte["duracion_promedio_min"].round(1)
    guardar_reporte(reporte, "duracion_por_rango_y_genero.csv")


# =====================================================================
# Reporte 4: porcentaje de viajes circulares por año
# =====================================================================
def reporte_viajes_circulares(viajes):
    reporte = (
        viajes.groupby("anio")
        .agg(total_viajes=("es_circular", "size"),
             viajes_circulares=("es_circular", "sum"))
        .reset_index()
    )
    reporte["porcentaje_circulares"] = (
        100 * reporte["viajes_circulares"] / reporte["total_viajes"]
    ).round(2)
    guardar_reporte(reporte, "viajes_circulares.csv")


# =====================================================================
# Reporte 5: calidad por año (la excepción: usa bronze y silver)
# =====================================================================
def reporte_calidad_por_anio():
    filas = []
    for anio in ANIOS:
        filas_bronze = contar_filas(carpeta_bronze / "recorridos" / f"anio={anio}" / "data.parquet")
        filas_silver = contar_filas(carpeta_silver / "viajes" / f"viajes_{anio}.parquet")
        filas_cuarentena = contar_filas(
            carpeta_silver / "viajes_cuarentena" / f"viajes_cuarentena_{anio}.parquet"
        )
        filas.append({
            "anio": anio,
            "filas_bronze": filas_bronze,
            "filas_silver": filas_silver,
            "filas_cuarentena": filas_cuarentena,
            "porcentaje_cuarentena": round(100 * filas_cuarentena / filas_bronze, 2),
        })
    reporte = pd.DataFrame(filas)
    guardar_reporte(reporte, "calidad_por_anio.csv")


# =====================================================================
def run():
    # Leer gold una sola vez
    dim_fecha = leer_gold("dim_fecha", ["fecha_key", "anio", "mes"])
    dim_estacion = leer_gold("dim_estacion")
    dim_usuario = leer_gold("dim_usuario")
    viajes = leer_gold("fact_viajes", [
        "fecha_key", "id_estacion_origen", "id_usuario", "duracion_min", "es_circular",
    ])

    # A cada viaje le agregamos año y mes desde dim_fecha (así se usa la estrella)
    viajes = viajes.merge(dim_fecha, on="fecha_key", how="left")

    reporte_viajes_por_mes(viajes)
    reporte_top10_estaciones(viajes, dim_estacion)
    reporte_duracion_por_rango_y_genero(viajes, dim_usuario)
    reporte_viajes_circulares(viajes)
    reporte_calidad_por_anio()


if __name__ == "__main__":
    run()