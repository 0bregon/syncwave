import streamlit as st

from utils import analisis, ia
from utils.datos import cargar_componentes, cargar_economia, cargar_indices

st.title("🤖 Interpretación con inteligencia artificial")

st.write(
    "MarketTech AI usa **Google Gemini** para explicar en lenguaje sencillo "
    "los resultados calculados con Pandas."
)

with st.expander("Uso ético de la IA"):
    st.markdown(
        "- Todos los cálculos los hacen Python y Pandas; Gemini solo recibe los resultados.\n"
        "- Se le indica no inventar cifras ni fuentes.\n"
        "- No debe afirmar causalidad sin evidencia.\n"
        "- Debe diferenciar hechos de interpretaciones y reconocer las limitaciones."
    )

# datos que se envian a Gemini
resumen_precios = analisis.resumen_precios(cargar_componentes())
resumen_tendencias = analisis.resumen_tendencias(cargar_indices())
df_economia = cargar_economia()

prompt = ia.construir_prompt(resumen_precios, resumen_tendencias, df_economia)

with st.expander("Ver los datos que recibe Gemini"):
    st.code(prompt, language="text")

api_key = ia.obtener_api_key()

if not api_key:
    st.warning(
        "No se encontró la API key de Gemini. Crea un archivo `.env` en la carpeta "
        "del proyecto con la línea `GEMINI_API_KEY=tu_clave` y vuelve a cargar la página."
    )

if st.button("Generar informe", type="primary", disabled=not api_key):
    with st.spinner("Gemini está analizando los resultados..."):
        try:
            st.session_state["informe_ia"] = ia.generar_informe(prompt, api_key)
        except Exception as error:
            st.error(f"No fue posible generar el informe. {error}")

informe = st.session_state.get("informe_ia")

if informe:
    st.divider()
    st.markdown(informe)
    st.download_button(
        "⬇️ Descargar informe (.md)",
        informe.encode("utf-8"),
        file_name="informe_ia.md",
        mime="text/markdown",
    )
    st.caption(f"Generado con {ia.MODELO}. Verifica las cifras con las otras secciones.")
