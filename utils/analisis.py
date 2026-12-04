"""
Cálculos estadísticos de MarketTech AI (Pandas).
"""

import pandas as pd


def resumen_precios(df):
    """Estadísticas descriptivas por categoría."""
    return df.groupby("categoria").agg(
        productos=("id_producto", "count"),
        promedio=("precio_usd", "mean"),
        mediana=("precio_usd", "median"),
        minimo=("precio_usd", "min"),
        maximo=("precio_usd", "max"),
        desviacion=("precio_usd", "std"),
        cambio_semanal=("variacion_semanal_pct", "median"),
    ).round(2)


def mas_economicos(df, n=10):
    return df.nsmallest(n, "precio_usd")[["categoria", "producto", "precio_usd"]]


def mas_costosos(df, n=10):
    return df.nlargest(n, "precio_usd")[["categoria", "producto", "precio_usd"]]


def mayores_variaciones(df, n=10):
    """Productos con el mayor cambio semanal (subidas o bajadas)."""
    variaciones = df.dropna(subset=["variacion_semanal_pct"]).copy()
    variaciones["cambio_absoluto"] = variaciones["variacion_semanal_pct"].abs()

    return (
        variaciones.nlargest(n, "cambio_absoluto")
        .sort_values("variacion_semanal_pct")
        [["categoria", "producto", "precio_anterior_usd", "precio_usd", "variacion_semanal_pct"]]
    )


def series_tendencias(df_indices):
    """Tabla fecha x componente con el índice de precios."""
    return df_indices.pivot_table(
        index="fecha",
        columns="componente",
        values="indice_precio",
        aggfunc="last",
    )


def resumen_tendencias(df_indices):
    """Variación acumulada de cada índice en el período."""
    resumen = df_indices.groupby("componente")["indice_precio"].agg(
        inicial="first", final="last"
    )
    resumen["variacion_pct"] = (resumen["final"] / resumen["inicial"] - 1) * 100
    return resumen.round(2)


def periodo(df_indices):
    return df_indices["fecha"].min().date(), df_indices["fecha"].max().date()
