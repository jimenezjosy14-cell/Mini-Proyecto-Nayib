import streamlit as st
import pandas as pd


def calcular_resumen(df):
    return {
        "ventas": round(df["Ventas"].sum(), 2),
        "ganancia": round(df["Ganancia"].sum(), 2),
        "ordenes": df["ID_Orden"].nunique(),
    }


def ventas_por_mes(df):
    df = df.copy()
    df["Año_Mes"] = pd.to_datetime(df["Fecha_Orden"]).dt.to_period("M").astype(str)
    return (
        df.groupby("Año_Mes")["Ventas"].sum()
        .reset_index().sort_values("Año_Mes")
        .round(2)
    )


def ventas_por_categoria(df):
    return (
        df.groupby("Categoria")["Ventas"].sum()
        .reset_index().sort_values("Ventas", ascending=False)
        .round(2)
    )


def ventas_por_region(df):
    return (
        df.groupby("Region")["Ventas"].sum()
        .reset_index().sort_values("Ventas", ascending=False)
        .round(2)
    )


def filtrar_datos(df, años=None, categorias=None, regiones=None):
    resultado = df.copy()
    if años:
        resultado = resultado[resultado["Año"].isin(años)]
    if categorias:
        resultado = resultado[resultado["Categoria"].isin(categorias)]
    if regiones:
        resultado = resultado[resultado["Region"].isin(regiones)]
    return resultado


def obtener_opciones(df):
    return {
        "años": sorted(df["Año"].unique().tolist()),
        "categorias": sorted(df["Categoria"].unique().tolist()),
        "regiones": sorted(df["Region"].unique().tolist()),
    }


st.set_page_config(page_title="Dashboard Supertienda CR", layout="wide")

df = pd.read_csv("supertienda_cr.csv")

df["Fecha_Orden"] = pd.to_datetime(df["Fecha_Orden"])
df["Año"] = df["Fecha_Orden"].dt.year

st.write(df.head())

opciones = obtener_opciones(df)

años_sel = st.sidebar.multiselect("Año", opciones["años"])
cats_sel = st.sidebar.multiselect("Categoria", opciones["categorias"])
regs_sel = st.sidebar.multiselect("Region", opciones["regiones"])

df_filtrado = filtrar_datos(
    df,
    años=años_sel if años_sel else None,
    categorias=cats_sel if cats_sel else None,
    regiones=regs_sel if regs_sel else None,
)

st.title("Dashboard de Ventas - Supertienda CR")

resumen = calcular_resumen(df_filtrado)

col1, col2, col3 = st.columns(3)

col1.metric("Ventas Totales", f"${resumen['ventas']:,.0f}")
col2.metric("Ganancia Total", f"${resumen['ganancia']:,.0f}")
col3.metric("Órdenes", resumen["ordenes"])

st.subheader("Ventas por Mes")

datos_mes = ventas_por_mes(df_filtrado)
st.line_chart(datos_mes, x="Año_Mes", y="Ventas")

izq, der = st.columns(2)

with izq:
    st.subheader("Ventas por Categoría")
    datos_cat = ventas_por_categoria(df_filtrado)
    st.bar_chart(datos_cat, x="Categoria", y="Ventas")

with der:
    st.subheader("Ventas por Región")
    datos_reg = ventas_por_region(df_filtrado)
    st.bar_chart(datos_reg, x="Region", y="Ventas")

st.subheader("Datos Detallados")
st.dataframe(df_filtrado, use_container_width=True, hide_index=True)