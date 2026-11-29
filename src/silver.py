"""Capa Silver: datos limpios, con un esquema único y controles de calidad."""

from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

carpeta_proyecto = Path(__file__).resolve().parents[1]
carpeta_bronze = carpeta_proyecto / "data" / "bronze"
carpeta_silver = carpeta_proyecto / "data" / "silver"

ANIOS = [2016, 2019, 2024]

# Tipo "texto" que ocupa poca memoria (sigue mostrándose como "string")
TEXTO = "string[pyarrow]"



# PASO 1: el esquema canónico (cómo TIENEN que quedar las tablas)

ESQUEMA_VIAJES = {
    "id_viaje": "string",
    "fecha_hora_inicio": "datetime64[ns]",
    "fecha_hora_fin": "datetime64[ns]",
    "duracion_seg": "Int64",
    "id_estacion_origen": "Int64",
    "nombre_estacion_origen": "string",
    "id_estacion_destino": "Int64",
    "nombre_estacion_destino": "string",
    "id_usuario": "string",
    "anio_fuente": "Int64",
}
ESQUEMA_VIAJES_CUARENTENA = {**ESQUEMA_VIAJES, "motivo": "string"}

ESQUEMA_USUARIOS = {
    "id_usuario": "string",
    "genero": "string",
    "edad": "Int64",
    "fecha_alta": "datetime64[ns]",
    "anio_fuente": "Int64",
}
ESQUEMA_USUARIOS_CUARENTENA = {**ESQUEMA_USUARIOS, "motivo": "string"}



# PASO 2: el mapeo de columnas (nombre original -> nombre canónico)

MAPEO_VIAJES = {
    2016: {
        # 2016 no trae id de viaje, id de usuario ni duración en segundos
        "fecha_origen_recorrido": "fecha_hora_inicio",
        "fecha_destino_recorrido": "fecha_hora_fin",
        "id_estacion_origen": "id_estacion_origen",
        "nombre_estacion_origen": "nombre_estacion_origen",
        "id_estacion_destino": "id_estacion_destino",
        "nombre_estacion_destino": "nombre_estacion_destino",
    },
    2019: {
        "Id_recorrido": "id_viaje",
        "fecha_origen_recorrido": "fecha_hora_inicio",
        "fecha_destino_recorrido": "fecha_hora_fin",
        "duracion_recorrido": "duracion_seg",
        "id_estacion_origen": "id_estacion_origen",
        "nombre_estacion_origen": "nombre_estacion_origen",
        "id_estacion_destino": "id_estacion_destino",
        "nombre_estacion_destino": "nombre_estacion_destino",
        "id_usuario": "id_usuario",
    },
    2024: {
        "id_recorrido": "id_viaje",
        "fecha_origen_recorrido": "fecha_hora_inicio",
        "fecha_destino_recorrido": "fecha_hora_fin",
        "duracion_recorrido": "duracion_seg",
        "id_estacion_origen": "id_estacion_origen",
        "nombre_estacion_origen": "nombre_estacion_origen",
        "id_estacion_destino": "id_estacion_destino",
        "nombre_estacion_destino": "nombre_estacion_destino",
        "id_usuario": "id_usuario",
    },
}

MAPEO_USUARIOS = {
    2016: {
        "id_usuario": "id_usuario",
        "genero_usuario": "genero",
        "edad_usuario": "edad",
        "fecha_alta": "fecha_alta",
        "hora_alta": "hora_alta",
    },
    2019: {
        "ID_usuario": "id_usuario",
        "genero_usuario": "genero",
        "edad_usuario": "edad",
        "fecha_alta": "fecha_alta",
        "hora_alta": "hora_alta",
    },
    2024: {
        "id_usuario": "id_usuario",
        "genero_usuario": "genero",
        "edad_usuario": "edad",
        "fecha_alta": "fecha_alta",
        "hora_alta": "hora_alta",
    },
}

# Formato de las fechas de cada año
FORMATO_FECHA_VIAJES = "%Y-%m-%d %H:%M:%S"  # igual en los 3 años
FORMATO_FECHA_ALTA = {
    2016: "%d-%m-%y %I:%M:%S %p",  # ej: "01-01-16 3:45:19 AM"
    2019: "%Y-%m-%d %H:%M:%S",     # ej: "2019-12-31 10:46:10"
    2024: "%Y-%m-%d %H:%M:%S",
}

# Valores de género que aparecen en los datos -> valor en silver
MAPEO_GENERO = {
    "F": "F",
    "FEMALE": "F",
    "M": "M",
    "MALE": "M",
    "OTHER": "OTRO",
}


def leer_bronze(tipo, anio, columnas):
    """Lee solo las columnas necesarias de un año de bronze."""
    ruta = carpeta_bronze / tipo / f"anio={anio}" / "data.parquet"
    df = pd.read_parquet(ruta, columns=columnas, dtype_backend="pyarrow") 
    return df.astype(TEXTO)


def contar_filas_bronze(tipo, anio):
    ruta = carpeta_bronze / tipo / f"anio={anio}" / "data.parquet"
    return pq.read_metadata(ruta).num_rows


def limpiar_id(serie):
    """'9379BAEcobici' -> '9379'   |   '992557.0' -> '992557'   |   '' -> nulo"""
    serie = serie.str.replace("BAEcobici", "", regex=False)
    serie = serie.str.replace(r"\.0$", "", regex=True)
    serie = serie.str.strip()
    return serie.mask(serie == "")


def a_entero(serie):
    """Texto -> número entero (Int64). Lo que no se puede convertir queda nulo."""
    return pd.to_numeric(serie, errors="coerce").astype("Int64")


def normalizar_nombre(serie):
    """'  Plaza   Italia ' -> 'PLAZA ITALIA'"""
    serie = serie.str.strip()
    serie = serie.str.upper()
    serie = serie.str.replace(r"\s+", " ", regex=True)
    return serie


def aplicar_reglas(df, reglas):
    """Devuelve (validos, cuarentena). Cada fila guarda solo el PRIMER motivo que falla."""
    motivo = pd.Series(pd.NA, index=df.index, dtype=TEXTO)
    for nombre, condicion in reglas:
        condicion = condicion.fillna(False).astype(bool)
        motivo = motivo.mask(motivo.isna() & condicion, nombre)

    validos = df[motivo.isna()]
    cuarentena = df[motivo.notna()].assign(motivo=motivo[motivo.notna()])
    return validos, cuarentena


def validar_esquema(df, esquema):
    """Corta el programa si las columnas o los tipos no son los esperados."""
    if list(df.columns) != list(esquema):
        raise ValueError(f"Columnas incorrectas: {list(df.columns)}")
    for columna, tipo_esperado in esquema.items():
        tipo_real = str(df[columna].dtype)
        if tipo_real != tipo_esperado:
            raise TypeError(f"{columna}: se esperaba {tipo_esperado} y es {tipo_real}")


def guardar(df, carpeta, nombre_archivo):
    carpeta.mkdir(parents=True, exist_ok=True)
    df.to_parquet(carpeta / nombre_archivo, index=False)


# =====================================================================
# VIAJES
# =====================================================================
def transformar_viajes(anio):
    """Pasos 2, 3 y 4 para los viajes de un año."""
    # Paso 2: leer y renombrar
    mapeo = MAPEO_VIAJES[anio]
    df = leer_bronze("recorridos", anio, list(mapeo.keys()))
    df = df.rename(columns=mapeo)

    # Paso 3: convertir tipos y calcular lo que falta
    # id_viaje: si el año no lo trae (2016), lo armamos con año + número de fila
    if "id_viaje" in df.columns:
        df["id_viaje"] = limpiar_id(df["id_viaje"])
    else:
        numero_fila = pd.Series(range(len(df)), index=df.index).astype(str)
        df["id_viaje"] = (f"{anio}-" + numero_fila).astype(TEXTO)

    df["fecha_hora_inicio"] = pd.to_datetime(
        df["fecha_hora_inicio"], format=FORMATO_FECHA_VIAJES, errors="coerce"
    )
    df["fecha_hora_fin"] = pd.to_datetime(
        df["fecha_hora_fin"], format=FORMATO_FECHA_VIAJES, errors="coerce"
    )

    # duracion: 2019 y 2024 traen segundos (2019 con coma de miles: "2,814").
    # 2016 la trae en otro formato, así que la calculamos con las fechas.
    if "duracion_seg" in df.columns:
        df["duracion_seg"] = a_entero(df["duracion_seg"].str.replace(",", "", regex=False))
    else:
        segundos = (df["fecha_hora_fin"] - df["fecha_hora_inicio"]).dt.total_seconds()
        df["duracion_seg"] = segundos.round().astype("Int64")

    df["id_estacion_origen"] = a_entero(limpiar_id(df["id_estacion_origen"]))
    df["id_estacion_destino"] = a_entero(limpiar_id(df["id_estacion_destino"]))

    if "id_usuario" in df.columns:
        df["id_usuario"] = limpiar_id(df["id_usuario"])
    else:
        df["id_usuario"] = pd.Series(pd.NA, index=df.index, dtype=TEXTO)

    df["anio_fuente"] = pd.Series(anio, index=df.index, dtype="Int64")

    # Paso 4: normalizar nombres de estación
    df["nombre_estacion_origen"] = normalizar_nombre(df["nombre_estacion_origen"])
    df["nombre_estacion_destino"] = normalizar_nombre(df["nombre_estacion_destino"])

    # Dejar las columnas en el orden del esquema
    return df[list(ESQUEMA_VIAJES)]


def calidad_viajes(df):
    """Paso 5: reglas de calidad de viajes, en el orden del enunciado."""
    reglas = [
        ("FECHA_INVALIDA",
         df["fecha_hora_inicio"].isna() | df["fecha_hora_fin"].isna()),
        ("ESTACION_NULA",
         df["id_estacion_origen"].isna() | df["id_estacion_destino"].isna()),
        ("FIN_ANTERIOR_A_INICIO",
         df["fecha_hora_fin"] < df["fecha_hora_inicio"]),
        ("DURACION_MAYOR_24H",
         df["duracion_seg"] > 86_400),
        ("DUPLICADO",
         df["id_viaje"].duplicated()),
    ]
    return aplicar_reglas(df, reglas)


def procesar_viajes():
    for anio in ANIOS:
        df = transformar_viajes(anio)
        validos, cuarentena = calidad_viajes(df)

        # Paso 6: verificar y guardar
        validar_esquema(validos, ESQUEMA_VIAJES)
        validar_esquema(cuarentena, ESQUEMA_VIAJES_CUARENTENA)

        filas_bronze = contar_filas_bronze("recorridos", anio)
        if filas_bronze != len(validos) + len(cuarentena):
            raise ValueError(f"Viajes {anio}: se perdieron filas en silver")

        guardar(validos, carpeta_silver / "viajes", f"viajes_{anio}.parquet")
        guardar(cuarentena, carpeta_silver / "viajes_cuarentena", f"viajes_cuarentena_{anio}.parquet")

        print(f"Silver | viajes {anio}: bronze={filas_bronze:,} "
              f"validos={len(validos):,} cuarentena={len(cuarentena):,}")
        print(cuarentena["motivo"].value_counts().to_string())

    # id_viaje tiene que ser único entre TODOS los años
    ids = pd.read_parquet(carpeta_silver / "viajes", columns=["id_viaje"], dtype_backend="pyarrow")
    if not ids["id_viaje"].is_unique:
        raise ValueError("Hay id_viaje repetidos entre años")


# =====================================================================
# USUARIOS
# =====================================================================
def transformar_usuarios(anio):
    mapeo = MAPEO_USUARIOS[anio]
    df = leer_bronze("usuarios", anio, list(mapeo.keys()))
    df = df.rename(columns=mapeo)

    df["id_usuario"] = limpiar_id(df["id_usuario"])

    genero = df["genero"].str.strip().str.upper().map(MAPEO_GENERO)
    df["genero"] = genero.fillna("DESCONOCIDO").astype(TEXTO)

    # Edades fuera de 16-90: no se rechaza el usuario, solo se borra la edad
    edad = a_entero(df["edad"])
    fuera_de_rango = ((edad < 16) | (edad > 90)).fillna(False).astype(bool)
    df["edad"] = edad.mask(fuera_de_rango)

    # fecha y hora vienen separadas: las juntamos
    df["fecha_alta"] = pd.to_datetime(
        df["fecha_alta"] + " " + df["hora_alta"],
        format=FORMATO_FECHA_ALTA[anio],
        errors="coerce",
    )

    df["anio_fuente"] = pd.Series(anio, index=df.index, dtype="Int64")
    return df[list(ESQUEMA_USUARIOS)]


def calidad_usuarios(df):
    # Para quedarnos con el alta MÁS RECIENTE: ordenamos de más nueva a más vieja,
    # y marcamos como duplicado todo lo que aparece después de la primera vez.
    ordenado = df.sort_values("fecha_alta", ascending=False, na_position="last")
    es_duplicado = ordenado["id_usuario"].duplicated().sort_index()

    reglas = [
        ("ID_NULO", df["id_usuario"].isna()),
        ("DUPLICADO", es_duplicado),
    ]
    return aplicar_reglas(df, reglas)


def procesar_usuarios():
    partes = [transformar_usuarios(anio) for anio in ANIOS]
    usuarios = pd.concat(partes, ignore_index=True)

    validos, cuarentena = calidad_usuarios(usuarios)

    validar_esquema(validos, ESQUEMA_USUARIOS)
    validar_esquema(cuarentena, ESQUEMA_USUARIOS_CUARENTENA)

    guardar(validos, carpeta_silver / "usuarios", "usuarios.parquet")
    guardar(cuarentena, carpeta_silver / "usuarios_cuarentena", "usuarios_cuarentena.parquet")

    print(f"Silver | usuarios: validos={len(validos):,} cuarentena={len(cuarentena):,}")
    print(validos["genero"].value_counts().to_string())


# =====================================================================
def run():
    procesar_viajes()
    procesar_usuarios()


if __name__ == "__main__":
    run()