import streamlit as st

# configuracion de la pagina
st.set_page_config(
    page_title="MarketTech AI",
    page_icon="💻",
    layout="wide"
)

# navegacion: cada seccion esta en su propio archivo dentro de pages/
navegacion = st.navigation([
    st.Page("pages/inicio.py", title="Inicio", icon="🏠", default=True),
    st.Page("pages/datos_mercado.py", title="Datos del mercado", icon="🗂️"),
    st.Page("pages/analisis_precios.py", title="Análisis de precios", icon="📊"),
    st.Page("pages/indicadores_economicos.py", title="Indicadores económicos", icon="📈"),
    st.Page("pages/interpretacion_ia.py", title="Interpretación con IA", icon="🤖"),
])

st.sidebar.caption(
    "Fuentes: Pricify (CC BY 4.0) y Banco Mundial. "
    "Interpretación: Google Gemini."
)

navegacion.run()
