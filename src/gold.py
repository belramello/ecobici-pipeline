"""Capa Gold: modelo estrella (dimensiones + tabla de hechos) a partir de silver."""

from pathlib import Path

import pandas as pd

carpeta_proyecto = Path(__file__).resolve().parents[1]
carpeta_silver = carpeta_proyecto / "data" / "silver"
carpeta_gold = carpeta_proyecto / "data" / "gold"

ANIOS = [2016, 2019, 2024]

# Que los textos leídos de silver ocupen poca memoria
pd.set_option("mode.string_storage", "pyarrow")

DIAS_SEMANA = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


# =====================================================================
# Funciones de ayuda
# =====================================================================
def leer_viajes_silver(anio, columnas):
    """Lee solo algunas columnas de los viajes válidos de un año."""
    ruta = carpeta_silver / "viajes" / f"viajes_{anio}.parquet"
    return pd.read_parquet(ruta, columns=columnas, dtype_backend="numpy_nullable")


def a_fecha_key(fechas):
    """2019-03-15 08:42:10 -> 20190315 (número entero AAAAMMDD)."""
    return (fechas.dt.year * 10000 + fechas.dt.month * 100 + fechas.dt.day).astype("Int64")


def guardar(df, carpeta, nombre_archivo):
    carpeta.mkdir(parents=True, exist_ok=True)
    df.to_parquet(carpeta / nombre_archivo, index=False)


# =====================================================================
# dim_fecha: un día por fila
# =====================================================================
def construir_dim_fecha():
    # Buscar el primer y el último día con viajes (mirando los 3 años)
    primeros, ultimos = [], []
    for anio in ANIOS:
        inicio = leer_viajes_silver(anio, ["fecha_hora_inicio"])["fecha_hora_inicio"]
        primeros.append(inicio.min())
        ultimos.append(inicio.max())

    # Todos los días entre el primero y el último
    dias = pd.date_range(min(primeros).normalize(), max(ultimos).normalize(), freq="D")

    dim = pd.DataFrame({"fecha": dias})
    dim["fecha_key"] = a_fecha_key(dim["fecha"])
    dim["anio"] = dim["fecha"].dt.year.astype("Int64")
    dim["mes"] = dim["fecha"].dt.month.astype("Int64")
    dim["dia"] = dim["fecha"].dt.day.astype("Int64")
    numero_dia = dim["fecha"].dt.dayofweek          # 0 = lunes ... 6 = domingo
    dim["dia_semana"] = numero_dia.map(lambda n: DIAS_SEMANA[n])
    dim["es_fin_de_semana"] = numero_dia >= 5       # 5 = sábado, 6 = domingo

    return dim[["fecha_key", "fecha", "anio", "mes", "dia", "dia_semana", "es_fin_de_semana"]]


# =====================================================================
# dim_estacion: una estación por fila
# =====================================================================
def construir_dim_estacion():
    partes = []
    for anio in ANIOS:
        df = leer_viajes_silver(anio, [
            "id_estacion_origen", "nombre_estacion_origen",
            "id_estacion_destino", "nombre_estacion_destino",
        ])
        # Las estaciones de origen y las de destino, con los mismos nombres de columna
        origen = df[["id_estacion_origen", "nombre_estacion_origen"]]
        origen.columns = ["id_estacion", "nombre_estacion"]
        destino = df[["id_estacion_destino", "nombre_estacion_destino"]]
        destino.columns = ["id_estacion", "nombre_estacion"]

        # Una fila por cada combinación (id, nombre) de ese año, con cuántas veces aparece
        conteo = pd.concat([origen, destino]).value_counts().reset_index(name="cantidad")
        conteo["anio"] = anio
        partes.append(conteo)

    todas = pd.concat(partes, ignore_index=True)

    # Nombre: el del año más reciente (si ese año tuvo varios, el más usado)
    nombres = (
        todas.sort_values(["anio", "cantidad"], ascending=[False, False])
        .drop_duplicates("id_estacion")
        [["id_estacion", "nombre_estacion"]]
    )

    # Primer y último año en que aparece cada estación
    anios = (
        todas.groupby("id_estacion")["anio"]
        .agg(primer_anio="min", ultimo_anio="max")
        .reset_index()
    )

    dim = nombres.merge(anios, on="id_estacion").sort_values("id_estacion")
    dim["primer_anio"] = dim["primer_anio"].astype("Int64")
    dim["ultimo_anio"] = dim["ultimo_anio"].astype("Int64")
    return dim.reset_index(drop=True)


# =====================================================================
# dim_usuario: un usuario por fila
# =====================================================================
def construir_dim_usuario():
    ruta = carpeta_silver / "usuarios" / "usuarios.parquet"
    usuarios = pd.read_parquet(ruta, dtype_backend="numpy_nullable")

    rango = pd.cut(
        usuarios["edad"],
        bins=[15, 25, 35, 50, 200],            # (15-25], (25-35], (35-50], (50-200]
        labels=["16-25", "26-35", "36-50", "51+"],
    )
    usuarios["rango_etario"] = rango.astype("string").fillna("DESCONOCIDO")
    usuarios["anio_alta"] = usuarios["fecha_alta"].dt.year.astype("Int64")

    return usuarios[["id_usuario", "genero", "edad", "rango_etario", "anio_alta"]]


# =====================================================================
# fact_viajes: un viaje válido por fila
# =====================================================================
def construir_fact_viajes(anio):
    df = leer_viajes_silver(anio, [
        "id_viaje", "fecha_hora_inicio", "id_estacion_origen",
        "id_estacion_destino", "id_usuario", "duracion_seg",
    ])

    fact = pd.DataFrame({
        "id_viaje": df["id_viaje"],
        "fecha_key": a_fecha_key(df["fecha_hora_inicio"]),
        "hora_inicio": df["fecha_hora_inicio"].dt.hour.astype("Int64"),
        "id_estacion_origen": df["id_estacion_origen"],
        "id_estacion_destino": df["id_estacion_destino"],
        "id_usuario": df["id_usuario"],
        "duracion_min": (df["duracion_seg"] / 60).round(1),
        "es_circular": df["id_estacion_origen"] == df["id_estacion_destino"],
    })
    return fact


# =====================================================================
# Verificaciones
# =====================================================================
def verificar_fact(fact, anio, dim_fecha, dim_estacion, dim_usuario):
    filas_silver = len(leer_viajes_silver(anio, ["id_viaje"]))
    if len(fact) != filas_silver:
        raise ValueError(f"fact_viajes {anio}: tiene {len(fact):,} filas y silver {filas_silver:,}")

    if not fact["fecha_key"].isin(dim_fecha["fecha_key"]).all():
        raise ValueError(f"fact_viajes {anio}: hay fecha_key que no están en dim_fecha")

    ids_estaciones = dim_estacion["id_estacion"]
    if not (fact["id_estacion_origen"].isin(ids_estaciones).all()
            and fact["id_estacion_destino"].isin(ids_estaciones).all()):
        raise ValueError(f"fact_viajes {anio}: hay estaciones que no están en dim_estacion")

    # No es error: solo contamos
    sin_usuario = fact["id_usuario"].isna().sum()
    usuario_desconocido = (fact["id_usuario"].notna()
                           & ~fact["id_usuario"].isin(dim_usuario["id_usuario"])).sum()
    print(f"Gold | fact_viajes {anio}: {len(fact):,} viajes | "
          f"sin id_usuario: {sin_usuario:,} | "
          f"id_usuario que no está en dim_usuario: {usuario_desconocido:,}")


# =====================================================================
def run():
    dim_fecha = construir_dim_fecha()
    guardar(dim_fecha, carpeta_gold, "dim_fecha.parquet")
    print(f"Gold | dim_fecha: {len(dim_fecha):,} días")

    dim_estacion = construir_dim_estacion()
    guardar(dim_estacion, carpeta_gold, "dim_estacion.parquet")
    print(f"Gold | dim_estacion: {len(dim_estacion):,} estaciones")

    dim_usuario = construir_dim_usuario()
    guardar(dim_usuario, carpeta_gold, "dim_usuario.parquet")
    print(f"Gold | dim_usuario: {len(dim_usuario):,} usuarios")

    for anio in ANIOS:
        fact = construir_fact_viajes(anio)
        verificar_fact(fact, anio, dim_fecha, dim_estacion, dim_usuario)
        guardar(fact, carpeta_gold / "fact_viajes", f"fact_viajes_{anio}.parquet")


if __name__ == "__main__":
    run()