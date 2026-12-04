import plotly.express as px
import streamlit as st

from utils import analisis
from utils.datos import cargar_componentes, cargar_indices

st.title("📊 Análisis de precios")

df = cargar_componentes()
df_indices = cargar_indices()

tab1, tab2, tab3 = st.tabs(["Estadísticas", "Variaciones semanales", "Tendencias"])

# ---------------------------------------------------------------
with tab1:
    st.subheader("Estadísticas por categoría")

    resumen = analisis.resumen_precios(df)
    st.dataframe(
        resumen,
        width="stretch",
        column_config={
            "productos": "Productos",
            "promedio": st.column_config.NumberColumn("Promedio", format="$%.2f"),
            "mediana": st.column_config.NumberColumn("Mediana", format="$%.2f"),
            "minimo": st.column_config.NumberColumn("Mínimo", format="$%.2f"),
            "maximo": st.column_config.NumberColumn("Máximo", format="$%.2f"),
            "desviacion": st.column_config.NumberColumn("Desv. estándar", format="$%.2f"),
            "cambio_semanal": st.column_config.NumberColumn("Cambio semanal (mediana)", format="%.1f%%"),
        },
    )

    st.caption(
        "El promedio es mucho mayor que la mediana en GPU y CPU: unos pocos productos "
        "de gama muy alta (estaciones de trabajo y servidores) elevan el promedio. "
        "La mediana representa mejor el precio típico."
    )

    fig = px.bar(
        resumen.reset_index(), x="categoria", y="mediana",
        text_auto="$.2f", title="Precio mediano por categoría",
        labels={"categoria": "Componente", "mediana": "Precio (USD)"},
    )
    st.plotly_chart(fig, width="stretch")

    fig = px.box(
        df, x="categoria", y="precio_usd", points="outliers", log_y=True,
        title="Distribución de precios (escala logarítmica)",
        labels={"categoria": "Componente", "precio_usd": "Precio (USD)"},
        hover_data=["producto"],
    )
    st.plotly_chart(fig, width="stretch")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**10 productos más económicos**")
        st.dataframe(analisis.mas_economicos(df), hide_index=True, width="stretch")

    with col2:
        st.write("**10 productos más costosos**")
        st.dataframe(analisis.mas_costosos(df), hide_index=True, width="stretch")

# ---------------------------------------------------------------
with tab2:
    st.subheader("Mayores variaciones semanales")

    mayores = analisis.mayores_variaciones(df)

    if mayores.empty:
        st.info("No hay variaciones semanales disponibles.")
    else:
        mayores = mayores.assign(
            nombre=mayores["producto"].str.slice(0, 40),
            direccion=mayores["variacion_semanal_pct"].apply(
                lambda v: "Subió" if v > 0 else "Bajó"
            ),
        )

        fig = px.bar(
            mayores, x="variacion_semanal_pct", y="nombre", orientation="h",
            color="direccion",
            color_discrete_map={"Subió": "#d62728", "Bajó": "#2ca02c"},
            labels={"variacion_semanal_pct": "Variación (%)", "nombre": "", "direccion": ""},
            hover_data=["producto", "precio_anterior_usd", "precio_usd"],
        )
        st.plotly_chart(fig, width="stretch")

        st.dataframe(
            mayores.drop(columns=["nombre", "direccion"]),
            hide_index=True, width="stretch",
        )

    subieron = (df["variacion_semanal_pct"] > 0).sum()
    bajaron = (df["variacion_semanal_pct"] < 0).sum()
    iguales = (df["variacion_semanal_pct"] == 0).sum()

    col1, col2, col3 = st.columns(3)
    col1.metric("Subieron", int(subieron))
    col2.metric("Bajaron", int(bajaron))
    col3.metric("Sin cambio", int(iguales))

# ---------------------------------------------------------------
with tab3:
    st.subheader("Evolución de precios de GPU, CPU y RAM")
    st.write(
        "Índices diarios de Pricify con base 100: un valor de 110 significa que "
        "los precios subieron 10% desde el primer día de la serie."
    )

    series = analisis.series_tendencias(df_indices)

    fig = px.line(
        series, labels={"fecha": "Fecha", "value": "Índice (base 100)", "componente": "Componente"},
    )
    fig.add_hline(y=100, line_dash="dot", line_color="gray")
    st.plotly_chart(fig, width="stretch")

    tendencias = analisis.resumen_tendencias(df_indices)
    columnas = st.columns(len(tendencias))

    for columna, (componente, fila) in zip(columnas, tendencias.iterrows()):
        columna.metric(
            componente,
            f"{fila['final']:.2f}",
            f"{fila['variacion_pct']:.2f}%",
            delta_color="inverse",
        )

    inicio, fin = analisis.periodo(df_indices)
    st.caption(f"Período: {inicio} a {fin}. Rojo = el precio subió, verde = bajó.")
