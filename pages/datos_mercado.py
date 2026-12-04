import streamlit as st

from utils.datos import (
    actualizar_datos,
    buscar_componentes,
    cargar_componentes,
    revisar_calidad,
)

st.title("🗂️ Datos del mercado")
st.write(
    "Precios semanales de componentes en tiendas de Estados Unidos, "
    "obtenidos de Pricify (rtx.live, vga.live, cpu.live y rams.live)."
)

df = cargar_componentes()

# filtros
col1, col2, col3 = st.columns([2, 2, 3])

with col1:
    categorias = st.multiselect(
        "Categoría", sorted(df["categoria"].unique()),
        default=sorted(df["categoria"].unique()),
    )

with col2:
    fabricantes = st.multiselect(
        "Fabricante", sorted(df["fabricante"].dropna().unique()),
        placeholder="Todos",
    )

with col3:
    texto = st.text_input("Buscar producto", placeholder="Ej.: Ryzen, RTX 5070, DDR5")

precio_min, precio_max = float(df["precio_usd"].min()), float(df["precio_usd"].max())
rango = st.slider(
    "Rango de precio (USD)", precio_min, precio_max, (precio_min, precio_max)
)

# aplicar filtros
filtrado = df[df["categoria"].isin(categorias)]

if fabricantes:
    filtrado = filtrado[filtrado["fabricante"].isin(fabricantes)]

if texto:
    filtrado = buscar_componentes(filtrado, texto)

filtrado = filtrado[filtrado["precio_usd"].between(*rango)]

st.write(f"**{len(filtrado)}** de {len(df)} productos")

st.dataframe(
    filtrado[[
        "categoria", "producto", "fabricante", "precio_usd",
        "precio_anterior_usd", "variacion_semanal_pct", "fuente",
    ]],
    hide_index=True,
    width="stretch",
    column_config={
        "categoria": "Categoría",
        "producto": "Producto",
        "fabricante": "Fabricante",
        "precio_usd": st.column_config.NumberColumn("Precio (USD)", format="$%.2f"),
        "precio_anterior_usd": st.column_config.NumberColumn("Semana anterior", format="$%.2f"),
        "variacion_semanal_pct": st.column_config.NumberColumn("Variación", format="%.1f%%"),
        "fuente": "Fuente",
    },
)

st.download_button(
    "⬇️ Descargar selección (CSV)",
    filtrado.to_csv(index=False).encode("utf-8"),
    file_name="componentes_filtrados.csv",
    mime="text/csv",
)

st.divider()

# calidad de los datos
with st.expander("🔍 Calidad de los datos"):
    st.write(
        "Al descargar los datos se eliminan duplicados, productos sin nombre "
        "y precios inválidos (vacíos o menores o iguales a 0)."
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Registros", len(df))
    col2.metric("Duplicados", int(df.duplicated(subset=["fuente", "id_producto"]).sum()))
    col3.metric("Semanas distintas", df["semana"].nunique())

    st.write("Valores faltantes por columna:")
    st.dataframe(revisar_calidad(df), width="stretch")
    st.caption(
        "Los productos nuevos no tienen precio de la semana anterior, "
        "por eso pueden aparecer vacíos en esas columnas."
    )

    if df["semana"].nunique() > 1:
        st.warning("Algunas fuentes corresponden a semanas distintas.")

# actualizar
with st.expander("🔄 Actualizar datos desde las fuentes"):
    st.write(
        "Descarga de nuevo los precios (Pricify), los índices y los indicadores "
        "económicos (Banco Mundial) y reemplaza los archivos de la carpeta `datos/`."
    )

    if st.button("Actualizar ahora"):
        with st.spinner("Descargando..."):
            st.session_state["resultado_actualizacion"] = actualizar_datos()
        st.rerun()  # recargar la pagina con los datos nuevos

    for archivo, estado in st.session_state.get("resultado_actualizacion", {}).items():
        if estado == "ok":
            st.success(f"{archivo}: actualizado")
        else:
            st.error(f"{archivo}: no se pudo actualizar ({estado}). Se conserva el anterior.")
