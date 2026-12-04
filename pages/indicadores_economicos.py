import plotly.express as px
import streamlit as st

from utils.datos import cargar_economia

st.title("📈 Indicadores económicos")
st.write(
    "Inflación anual (precios al consumidor) y crecimiento anual del PIB real "
    "de Estados Unidos, según el Banco Mundial."
)

df = cargar_economia()
ultimo = df.iloc[-1]
anterior = df.iloc[-2]

col1, col2 = st.columns(2)
col1.metric(
    f"Inflación {int(ultimo['anio'])}",
    f"{ultimo['inflacion_pct']:.2f}%",
    f"{ultimo['inflacion_pct'] - anterior['inflacion_pct']:.2f} pts vs {int(anterior['anio'])}",
    delta_color="inverse",
)
col2.metric(
    f"Crecimiento del PIB {int(ultimo['anio'])}",
    f"{ultimo['crecimiento_pib_pct']:.2f}%",
    f"{ultimo['crecimiento_pib_pct'] - anterior['crecimiento_pib_pct']:.2f} pts vs {int(anterior['anio'])}",
)

grafica = df.rename(columns={
    "inflacion_pct": "Inflación",
    "crecimiento_pib_pct": "Crecimiento del PIB",
})

fig = px.line(
    grafica, x="anio", y=["Inflación", "Crecimiento del PIB"], markers=True,
    title="Inflación y crecimiento económico de EE. UU.",
    labels={"anio": "Año", "value": "Variación anual (%)", "variable": ""},
)
fig.add_hline(y=0, line_color="black", line_width=0.8)
st.plotly_chart(fig, width="stretch")

col1, col2 = st.columns(2)

with col1:
    st.write("**Datos**")
    st.dataframe(
        df, hide_index=True, width="stretch",
        column_config={
            "anio": st.column_config.NumberColumn("Año", format="%d"),
            "inflacion_pct": st.column_config.NumberColumn("Inflación (%)", format="%.2f"),
            "crecimiento_pib_pct": st.column_config.NumberColumn("PIB (%)", format="%.2f"),
        },
    )

with col2:
    st.write("**Estadísticas**")
    st.dataframe(df.drop(columns="anio").describe().round(2), width="stretch")

st.warning(
    "Los indicadores económicos son **anuales** y los precios de componentes son "
    "**semanales y diarios** de 2026. Por eso se muestran por separado: no se puede "
    "afirmar que la inflación o el PIB causen los cambios en el precio del hardware."
)
