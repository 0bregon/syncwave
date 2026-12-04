"""
Obtención, limpieza y carga de datos de MarketTech AI.

Fuentes:
- Pricify (precios de componentes en EE. UU.):
  https://github.com/pricify-ai/pc-hardware-prices  (CC BY 4.0)
- Banco Mundial (inflación y PIB): https://data.worldbank.org/
"""

from io import StringIO
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

CARPETA_DATOS = Path(__file__).resolve().parent.parent / "datos"

ARCHIVO_COMPONENTES = CARPETA_DATOS / "componentes.csv"
ARCHIVO_INDICES = CARPETA_DATOS / "indices_hardware.csv"
ARCHIVO_ECONOMIA = CARPETA_DATOS / "economia_usa.csv"

PRICIFY = "https://raw.githubusercontent.com/pricify-ai/pc-hardware-prices/main/"
TIEMPO_ESPERA = 40

FUENTES = {
    "rtx.live": "GPU",
    "vga.live": "GPU",
    "cpu.live": "CPU",
    "rams.live": "RAM",
}

INDICES = {
    "gpu": "GPU",
    "cpu": "CPU",
    "ddr4": "RAM DDR4",
    "ddr5": "RAM DDR5",
}


# ---------------------------------------------------------------
# Carga de los CSV (con caché para que la app sea rápida)
# ---------------------------------------------------------------

@st.cache_data
def cargar_componentes():
    df = pd.read_csv(ARCHIVO_COMPONENTES)
    df["fecha_cierre"] = pd.to_datetime(df["fecha_cierre"], errors="coerce")
    return df


@st.cache_data
def cargar_indices():
    df = pd.read_csv(ARCHIVO_INDICES)
    df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
    return df.sort_values("fecha")


@st.cache_data
def cargar_economia():
    return pd.read_csv(ARCHIVO_ECONOMIA)


def revisar_calidad(df):
    """Resumen de valores faltantes por columna."""
    return pd.DataFrame({
        "faltantes": df.isnull().sum(),
        "porcentaje": (df.isnull().mean() * 100).round(1),
    })


def buscar_componentes(df, texto, categoria=None):
    """Busca productos por nombre (sin distinguir mayúsculas)."""
    resultados = df[
        df["producto"].str.contains(texto, case=False, na=False, regex=False)
    ]

    if categoria is not None:
        resultados = resultados[resultados["categoria"] == categoria]

    return resultados.sort_values("precio_usd")


# ---------------------------------------------------------------
# Descarga y limpieza (mismo proceso del notebook)
# ---------------------------------------------------------------

def descargar_componentes():
    """Descarga y limpia los precios semanales de Pricify."""
    tablas = []

    for fuente, categoria in FUENTES.items():
        respuesta = requests.get(
            f"{PRICIFY}latest/json/{fuente}.json", timeout=TIEMPO_ESPERA
        )
        respuesta.raise_for_status()
        datos = respuesta.json()

        if not datos.get("products"):
            raise ValueError(f"Sin productos en {fuente}")

        temporal = pd.json_normalize(datos["products"]).reindex(columns=[
            "product_id", "name", "maker", "week_close",
            "prev_week_close", "change_vs_prev_week_pct",
        ])
        temporal["categoria"] = categoria
        temporal["fuente"] = fuente
        temporal["semana"] = datos["week"]
        temporal["fecha_cierre"] = datos["to"]
        tablas.append(temporal)

    df = pd.concat(tablas, ignore_index=True).rename(columns={
        "product_id": "id_producto",
        "name": "producto",
        "maker": "fabricante",
        "week_close": "precio_usd",
        "prev_week_close": "precio_anterior_usd",
        "change_vs_prev_week_pct": "variacion_semanal_pct",
    })

    for columna in ["precio_usd", "precio_anterior_usd", "variacion_semanal_pct"]:
        df[columna] = pd.to_numeric(df[columna], errors="coerce")

    # Eliminar duplicados, productos sin nombre y precios inválidos
    df = df.drop_duplicates(subset=["fuente", "id_producto"])
    df = df.dropna(subset=["producto", "precio_usd"])
    df = df[df["precio_usd"] > 0].copy()

    if df.empty:
        raise ValueError("No se encontraron precios válidos.")

    return df


def descargar_indices():
    """Descarga los índices diarios de precios de hardware."""
    respuesta = requests.get(
        f"{PRICIFY}indices/pricify-indices.csv", timeout=TIEMPO_ESPERA
    )
    respuesta.raise_for_status()

    df = pd.read_csv(StringIO(respuesta.text))
    df = df[df["index"].isin(INDICES)].copy()

    df["fecha"] = pd.to_datetime(df["day"], errors="coerce")
    df["indice_precio"] = pd.to_numeric(df["value"], errors="coerce")
    df["componente"] = df["index"].map(INDICES)

    df = df.dropna(subset=["fecha", "indice_precio"]).sort_values("fecha")

    if df.empty:
        raise ValueError("No se encontraron índices válidos.")

    return df


def _indicador_banco_mundial(codigo, nombre, pais="USA"):
    respuesta = requests.get(
        f"https://api.worldbank.org/v2/country/{pais}/indicator/{codigo}",
        params={"format": "json", "per_page": 200},
        timeout=TIEMPO_ESPERA,
    )
    respuesta.raise_for_status()
    datos = respuesta.json()

    if not isinstance(datos, list) or len(datos) < 2:
        raise ValueError("Respuesta inválida del Banco Mundial.")

    return pd.DataFrame([
        {"anio": int(x["date"]), nombre: float(x["value"])}
        for x in datos[1]
        if x["value"] is not None
    ])


def descargar_economia(anios=12):
    """Inflación y crecimiento del PIB de EE. UU. (últimos años completos)."""
    inflacion = _indicador_banco_mundial("FP.CPI.TOTL.ZG", "inflacion_pct")
    pib = _indicador_banco_mundial("NY.GDP.MKTP.KD.ZG", "crecimiento_pib_pct")

    df = (
        pd.merge(inflacion, pib, on="anio")
        .dropna()
        .sort_values("anio")
        .tail(anios)
        .reset_index(drop=True)
    )

    if df.empty:
        raise ValueError("No se encontraron indicadores económicos.")

    return df


def actualizar_datos():
    """
    Descarga todas las fuentes y reemplaza los CSV.
    Devuelve un diccionario {archivo: "ok" o mensaje de error}.
    Si una fuente falla, se conserva su CSV anterior.
    """
    tareas = {
        ARCHIVO_COMPONENTES: descargar_componentes,
        ARCHIVO_INDICES: descargar_indices,
        ARCHIVO_ECONOMIA: descargar_economia,
    }
    resultado = {}

    for archivo, descargar in tareas.items():
        try:
            descargar().to_csv(archivo, index=False)
            resultado[archivo.name] = "ok"
        except Exception as error:
            resultado[archivo.name] = f"{type(error).__name__}: {str(error)[:150]}"

    st.cache_data.clear()
    return resultado
