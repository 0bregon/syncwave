import streamlit as st

from utils import analisis
from utils.datos import cargar_componentes, cargar_indices

df = cargar_componentes()
df_indices = cargar_indices()

# encabezado
st.title("💻 MarketTech AI")
st.subheader("Análisis del mercado tecnológico")

st.write(
    "Plataforma de análisis de precios de componentes informáticos "
    "(GPU, CPU y RAM) del mercado estadounidense y de su contexto económico "
    "(inflación y crecimiento del PIB)."
)

semana = df["semana"].iloc[0]
fecha = df["fecha_cierre"].max().date()
st.caption(f"Datos de precios: semana {semana} (cierre {fecha})")

st.divider()

# indicadores principales
st.subheader("Resumen por categoría")

resumen = analisis.resumen_precios(df)
tendencias = analisis.resumen_tendencias(df_indices)

# relacion categoria -> indice de tendencia
indice_de = {"CPU": "CPU", "GPU": "GPU", "RAM": "RAM DDR5"}

columnas = st.columns(len(resumen) + 1)

with columnas[0]:
    st.metric("Productos analizados", len(df))

for columna, (categoria, fila) in zip(columnas[1:], resumen.iterrows()):
    with columna:
        variacion = None
        if indice_de.get(categoria) in tendencias.index:
            variacion = f"{tendencias.loc[indice_de[categoria], 'variacion_pct']:.2f}%"

        st.metric(
            label=f"{categoria} · precio mediano",
            value=f"${fila['mediana']:,.2f}",
            delta=variacion,
            delta_color="inverse",
            help="La flecha muestra la variación del índice de precios en el período "
                 "(para RAM se usa el índice DDR5). Rojo = subió, verde = bajó.",
        )

inicio, fin = analisis.periodo(df_indices)
st.caption(f"Variación de índices: {inicio} a {fin}.")

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.subheader("¿Qué puedes hacer?")
    st.markdown(
        "- **Datos del mercado:** consultar y buscar los precios de cada componente.\n"
        "- **Análisis de precios:** estadísticas, extremos de precio y tendencias.\n"
        "- **Indicadores económicos:** inflación y PIB de EE. UU.\n"
        "- **Interpretación con IA:** informe explicado por Gemini."
    )

with col2:
    st.subheader("Valor UNESCO")
    st.info(
        "**Libertad de expresión y ética tecnológica.** El proyecto promueve el "
        "acceso a información confiable y el uso responsable de la IA: identifica "
        "sus fuentes, presenta resultados verificables y evita conclusiones engañosas."
    )
