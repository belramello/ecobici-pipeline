# Decisiones del proyecto

## 1. Exploración de los archivos (Tarea 1)

Archivos leídos con `pd.read_csv(..., nrows=1000, dtype=str)` desde `src/exploracion.py`.
La cantidad total de filas se contó leyendo el archivo completo por partes.

### Recorridos

| Aspecto a revisar | 2016 | 2019 | 2024 |
|---|---|---|---|
| Archivo ZIP | `recorridos-realizados-2016.zip` | `recorridos-realizados-2019.zip` | `recorridos-realizados-2024.zip` |
| Nombre del archivo dentro del ZIP | `recorridos-realizados-2016.csv` | `trips_2019.csv` | `badata_ecobici_recorridos_realizados_2024.csv` |
| Separador de columnas | `,` | `,` | `,` (UTF-8 con BOM) |
| Nombres de las columnas | `periodo`, `genero_usuario`, `fecha_origen_recorrido`, `id_estacion_origen`, `nombre_estacion_origen`, `long_estacion_origen`, `lat_estacion_origen`, `domicilio_estacion_origen`, `duracion_recorrido`, `fecha_destino_recorrido`, `id_estacion_destino`, `nombre_estacion_destino`, `long_estacion_destino`, `lat_estacion_destino`, `domicilio_estacion_destino` | `""` (índice sin nombre), `Id_recorrido`, `duracion_recorrido`, `fecha_origen_recorrido`, `id_estacion_origen`, `nombre_estacion_origen`, `direccion_estacion_origen`, `long_estacion_origen`, `lat_estacion_origen`, `fecha_destino_recorrido`, `id_estacion_destino`, `nombre_estacion_destino`, `direccion_estacion_destino`, `long_estacion_destino`, `lat_estacion_destino`, `id_usuario`, `modelo_bicicleta`, `género` | `id_recorrido`, `duracion_recorrido`, `fecha_origen_recorrido`, `id_estacion_origen`, `nombre_estacion_origen`, `direccion_estacion_origen`, `long_estacion_origen`, `lat_estacion_origen`, `fecha_destino_recorrido`, `id_estacion_destino`, `nombre_estacion_destino`, `direccion_estacion_destino`, `long_estacion_destino`, `lat_estacion_destino`, `id_usuario`, `modelo_bicicleta`, `genero` |
| Formato de fecha y hora | `2016-01-01 02:21:41` (`%Y-%m-%d %H:%M:%S`) | `2019-02-27 19:44:42` (`%Y-%m-%d %H:%M:%S`) | `2024-01-23 18:36:00` (`%Y-%m-%d %H:%M:%S`) |
| ¿Trae la duración? ¿En qué unidad? | Sí, pero como texto timedelta (`0 days 00:16:29.000000000`) y **no coincide** con la diferencia entre fechas | Sí, en segundos, con coma de miles (`2,814`) | Sí, en segundos (`568`) |
| ¿Trae id de viaje? | **No** | Sí, con sufijo (`9379BAEcobici`) | Sí (`20428222`) |
| ¿Trae id de usuario? | **No** (solo `genero_usuario`) | Sí, con sufijo (`6243BAEcobici`) | Sí, como decimal (`992557.0`) |
| Ids de estación | Número (`11`) | Con sufijo (`5BAEcobici`) | Número (`513`) |
| Cantidad total de filas | 596.807 | 6.217.004 | 3.559.284 |

### Usuarios

| Aspecto a revisar | 2016 | 2019 | 2024 |
|---|---|---|---|
| Nombre del archivo | `usuarios-ecobici-2016.csv` | `usuarios_ecobici_2019.csv` | `usuarios_ecobici_2024.csv` |
| Separador de columnas | `,` | `,` (valores entre comillas) | `,` (UTF-8 con BOM) |
| Nombres de las columnas | `id_usuario`, `genero_usuario`, `edad_usuario`, `fecha_alta`, `hora_alta` | `ID_usuario` (en mayúsculas), `genero_usuario`, `edad_usuario`, `fecha_alta`, `hora_alta` | `id_usuario`, `genero_usuario`, `edad_usuario`, `fecha_alta`, `hora_alta` |
| Formato de fecha y hora | `01-01-16` + `3:45:19 AM` (día-mes-año de 2 dígitos, reloj de 12 h) | `2019-12-31` + `10:46:10` | `2024-01-18` + `09:21:02` |
| Valores de género | `M`, `F` | `MALE`, `FEMALE`, `OTHER`, vacío | `MALE`, `FEMALE`, `OTHER` |
| Particularidades | — | 765 edades escritas como `NA`; 857 géneros vacíos | — |
| Cantidad total de filas | 39.481 | 83.600 | 197.077 |

## 2. Mapeo de columnas (Tarea 3, paso 2)

Definido en `src/silver.py` (`MAPEO_VIAJES` y `MAPEO_USUARIOS`).

### Viajes

| Columna canónica | 2016 | 2019 | 2024 |
|---|---|---|---|
| `id_viaje` | *(no existe: se genera)* | `Id_recorrido` | `id_recorrido` |
| `fecha_hora_inicio` | `fecha_origen_recorrido` | `fecha_origen_recorrido` | `fecha_origen_recorrido` |
| `fecha_hora_fin` | `fecha_destino_recorrido` | `fecha_destino_recorrido` | `fecha_destino_recorrido` |
| `duracion_seg` | *(se calcula con las fechas)* | `duracion_recorrido` | `duracion_recorrido` |
| `id_estacion_origen` | `id_estacion_origen` | `id_estacion_origen` | `id_estacion_origen` |
| `nombre_estacion_origen` | `nombre_estacion_origen` | `nombre_estacion_origen` | `nombre_estacion_origen` |
| `id_estacion_destino` | `id_estacion_destino` | `id_estacion_destino` | `id_estacion_destino` |
| `nombre_estacion_destino` | `nombre_estacion_destino` | `nombre_estacion_destino` | `nombre_estacion_destino` |
| `id_usuario` | *(no existe: queda nulo)* | `id_usuario` | `id_usuario` |
| `anio_fuente` | *(se agrega: 2016)* | *(se agrega: 2019)* | *(se agrega: 2024)* |

### Usuarios

| Columna canónica | 2016 | 2019 | 2024 |
|---|---|---|---|
| `id_usuario` | `id_usuario` | `ID_usuario` | `id_usuario` |
| `genero` | `genero_usuario` | `genero_usuario` | `genero_usuario` |
| `edad` | `edad_usuario` | `edad_usuario` | `edad_usuario` |
| `fecha_alta` | `fecha_alta` + `hora_alta` | `fecha_alta` + `hora_alta` | `fecha_alta` + `hora_alta` |
| `anio_fuente` | *(se agrega)* | *(se agrega)* | *(se agrega)* |

### Mapeo de género

| Valor original | Valor en silver |
|---|---|
| `F`, `FEMALE` | `F` |
| `M`, `MALE` | `M` |
| `OTHER` | `OTRO` |
| vacío, nulo o cualquier otro valor | `DESCONOCIDO` |

Resultado en silver/usuarios: M 148.538 · F 119.069 · OTRO 46.463 · DESCONOCIDO 857.

## 3. Decisiones tomadas (no indicadas en el enunciado)

### Bronze

- **Lectura por partes (`chunksize=500_000`) y escritura con `pyarrow.ParquetWriter`.** El archivo de 2019 tiene más de 6 millones de filas y no entra en memoria de una sola vez (la PC tiene 8 GB de RAM).
- **No se usó `zipfile` para elegir el archivo.** Cada ZIP contiene un solo CSV, así que `pd.read_csv(..., compression="zip")` lo lee directamente.
- **`keep_default_na=False`.** Para que bronze guarde los textos tal cual vienen (por ejemplo `"NA"` o vacío) y no los convierta en nulos.
- **`encoding="utf-8-sig"`.** Los archivos de 2024 tienen BOM; sin esto la primera columna se llamaría `﻿id_recorrido`.
- **La columna sin nombre de 2019 se conserva** (pandas la llama `Unnamed: 0`), porque bronze no elimina columnas.

### Silver: viajes

- **`id_viaje` de 2016 se genera como `"2016-<número de fila>"`.** El archivo no trae id y el esquema canónico lo pide. El prefijo del año evita que choque con los ids de otros años.
- **La duración de 2016 se recalcula con `fecha_hora_fin - fecha_hora_inicio`.** La columna original no coincide con las fechas (ejemplo: 02:21:41 → 02:48:05 son 26 min, pero dice 16 min 29 s).
- **En 2019 se quita la coma de miles de la duración** (`"2,814"` → `2814`).
- **Limpieza de ids:** se quita el sufijo `BAEcobici` (2019) y el `.0` final (`992557.0` en 2024), así los ids de usuario coinciden con los de la tabla de usuarios y los de estación se pueden pasar a número.
- **Las fechas de inicio y fin se leen con el mismo formato en los 3 años** (`%Y-%m-%d %H:%M:%S`), porque así vienen.
- **Duplicados:** se considera duplicado a partir de la segunda aparición del mismo `id_viaje`; la primera se queda en silver.
- **Se guarda un archivo por año** (`silver/viajes/viajes_2016.parquet`, etc.) para procesar cada año por separado y no llenar la memoria. Juntos forman la tabla única de viajes.
- **Se verifica que `id_viaje` sea único entre los 3 años**, además de dentro de cada año.

### Silver: usuarios

- **Edades menores a 16 o mayores a 90 se reemplazan por nulo** (no se rechaza la fila). Son edades poco creíbles para usar el sistema, pero el resto de los datos del usuario sigue siendo útil.
- **Las edades `"NA"` de 2019 quedan nulas** al convertir a número con `errors="coerce"`.
- **`fecha_alta` se arma uniendo `fecha_alta` + `hora_alta`**, porque vienen en columnas separadas y el esquema pide fecha y hora.
- **En 2016 el formato es `%d-%m-%y %I:%M:%S %p`.** Se verificó que el primer número es el día (aparecen valores mayores a 12 en esa posición).
- **Usuarios duplicados:** se ordena por `fecha_alta` de más nueva a más vieja y se queda la primera. Las demás apariciones van a `silver/usuarios_cuarentena` con motivo `DUPLICADO` (no se borran).
- **Se agregó una cuarentena de usuarios**, igual que la de viajes, para no perder registros.

### Resultados de calidad en silver

| Año | Bronze | Silver | Cuarentena | Motivos |
|---|---|---|---|---|
| 2016 | 596.807 | 503.252 | 93.555 | FECHA_INVALIDA 93.555 (fecha de fin vacía) |
| 2019 | 6.217.004 | 6.207.851 | 9.153 | DURACION_MAYOR_24H 7.393 · ESTACION_NULA 1.760 |
| 2024 | 3.559.284 | 3.555.217 | 4.067 | FECHA_INVALIDA 3.379 · DURACION_MAYOR_24H 687 · DUPLICADO 1 |
| Usuarios | 320.158 | 314.927 | 5.231 | DUPLICADO 5.231 |

En todos los casos se cumple bronze = silver + cuarentena.

### Gold

- **`dim_fecha` cubre del primer al último día con viajes** (2016-01-01 a 2024-12-31, 3.288 días), incluidos los años sin datos (2017, 2018, 2020 a 2023), para que el calendario no tenga huecos.
- **Nombre de estación:** se usa el del año más reciente (regla del enunciado). Si en ese año la estación aparece con más de un nombre, se elige el más frecuente.
- **Rangos etarios:** 16-25, 26-35, 36-50, 51+. Edad nula → `DESCONOCIDO`.
- **`duracion_min`** = `duracion_seg / 60`, redondeado a 1 decimal.
- **`fact_viajes` se guarda en un archivo por año** dentro de la carpeta `gold/fact_viajes/`.

### Viajes con `id_usuario` que no está en `dim_usuario`

| Año | Viajes en fact | Sin id_usuario | Con id_usuario que no está en dim_usuario |
|---|---|---|---|
| 2016 | 503.252 | 503.252 (el archivo no trae usuario) | 0 |
| 2019 | 6.207.851 | 0 | 4.410.500 (71 %) — 328.513 usuarios distintos |
| 2024 | 3.555.217 | 0 | 1.710.135 (48 %) — 97.704 usuarios distintos |

**Posible explicación:** cada archivo de usuarios trae solo las **altas de ese año**. Un viaje de 2019 puede ser de alguien que se registró en 2017 o 2018, y un viaje de 2024 de alguien que se registró entre 2020 y 2023, pero esos años no se descargaron. No es un error del pipeline: esos viajes se mantienen en `fact_viajes`, solo que no tienen datos de género y edad.

### Reportes

- **Reporte 3 (duración por rango y género) usa *inner join* con `dim_usuario`.** Solo incluye viajes cuyo usuario existe en la dimensión: quedan afuera todos los de 2016 y los usuarios no encontrados de la tabla anterior.
- **Reporte 2: se cuenta por id de estación** y después se trae el nombre desde `dim_estacion`.

## 4. Observaciones sobre los resultados

- **`viajes_por_mes.csv` tiene 35 filas y no 36:** el archivo de 2019 empieza el 27/02/2019, así que no hay viajes en enero de ese año.
- **¿Cambian las estaciones del top 10 de un año a otro? Sí.**
  - PACIFICO, CONGRESO y PLAZA ITALIA están en los 3 años.
  - CONSTITUCIÓN es la n.º 1 en 2019 y 2024, pero no aparece en 2016 (en 2016 la n.º 1 es PARQUE LAS HERAS).
  - En 2024 aparecen estaciones nuevas como PLAZA DE LA SHOÁ y JULIETA LANTERI.
  - El volumen crece mucho: la n.º 1 de 2016 tiene 19.754 viajes y la de 2019, 86.798.
- **Nombres raros en el top 10 de 2016 (`ERRONEA`, `KP1808000368`):** es efecto de la regla "nombre del año más reciente". Para esos ids, el nombre más nuevo es un valor inválido del origen. Indica que los ids de estación no son 100 % estables entre años.
- **Cuarentena 2016 (15,68 %)** es mucho más alta que 2019 (0,15 %) y 2024 (0,11 %): casi todo son viajes sin fecha de fin.
- **Duración por género:** en todos los rangos de edad, los viajes de M son algo más cortos (22–23 min) que los de F y OTRO (23–26 min).
- **Viajes circulares:** entre 10 % y 13,5 % según el año.

## 5. Arquitectura y ejecución

- `data/raw/`: archivos descargados originales; no se modifican ni se descomprimen.
- `data/bronze/`: copia fiel en Parquet, todo como texto + metadatos de ingesta.
- `data/silver/`: datos limpios, tipados y validados; cuarentenas aparte.
- `data/gold/`: modelo estrella (`dim_fecha`, `dim_estacion`, `dim_usuario`, `fact_viajes`).
- `data/gold/reportes/`: los 5 reportes en CSV.

Cada capa está en su propio módulo dentro de `src/` y `main.py` las ejecuta en orden: Bronze, Silver, Gold y Reportes. `src/exploracion.py` es solo para la Tarea 1 y no forma parte del pipeline.

**Idempotencia:** cada capa escribe siempre en el mismo archivo y lo reemplaza; nunca agrega datos al final de uno existente. Ejecutar el pipeline dos veces da el mismo resultado.
