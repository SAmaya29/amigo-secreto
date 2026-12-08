import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd

st.set_page_config(
    page_title="Amigo Secreto Familiar 🎁",
    page_icon="🎄",
    layout="centered"
)

st.title("🎄 Lista de Deseos - Amigo Secreto")

# Conexión a Google Sheets
conn = st.connection("gsheets", type=GSheetsConnection)

# Leer datos actuales (ttl=0 evita que muestre datos viejos en caché)
df = conn.read(worksheet="Regalos", ttl=0)

# Limpiar filas completamente vacías si las hay y convertir a texto
df = df.dropna(how="all").fillna("").astype(str)

# Separar en dos pestañas claras
tab_ver, tab_editar = st.tabs(["🎁 Ver lista de regalos", "✏️ Anotar mis regalos"])

# --- PESTAÑA 1: SOLO LECTURA ---
with tab_ver:
    st.subheader("¿Qué quiere cada integrante?")
    st.caption("Consulta aquí las ideas de regalo de la persona que te tocó.")
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Participante": st.column_config.TextColumn("Participante"),
            "Idea de Regalo 1": st.column_config.TextColumn("Idea de Regalo 1 🎁"),
            "Idea de Regalo 2": st.column_config.TextColumn("Idea de Regalo 2 🎁"),
            "Idea de Regalo 3": st.column_config.TextColumn("Idea de Regalo 3 🎁"),
            "Idea de Regalo 4": st.column_config.TextColumn("Idea de Regalo 4 🎁"),
            "Talla / Notas": st.column_config.TextColumn("Talla / Color / Link"),
        },
    )

# --- PESTAÑA 2: FORMULARIO INDIVIDUAL ---
with tab_editar:
    st.subheader("Escribe lo que te gustaría recibir")

    opciones = ["-- Elige tu nombre --"] + df["Participante"].tolist()
    seleccionado = st.selectbox("¿Quién eres?", opciones)

    if seleccionado != "-- Elige tu nombre --":
        # Cargar datos actuales de esa persona por si entra a modificar algo después
        fila_actual = df[df["Participante"] == seleccionado].iloc[0]

        with st.form("form_deseos"):
            st.info(f"Editando las opciones de: **{seleccionado}**")
            regalo_1 = st.text_input("Idea de Regalo 1 🎁", value=fila_actual["Idea de Regalo 1"])
            regalo_2 = st.text_input("Idea de Regalo 2 🎁", value=fila_actual["Idea de Regalo 2"])
            regalo_3 = st.text_input("Idea de Regalo 3 🎁", value=fila_actual["Idea de Regalo 3"])
            regalo_4 = st.text_input("Idea de Regalo 4 🎁", value=fila_actual["Idea de Regalo 4"])
            notas = st.text_input("Talla / Color / Link", value=fila_actual["Talla / Notas"])

            guardado = st.form_submit_button("💾 Guardar cambios", type="primary")

            if guardado:
                idx = df.index[df["Participante"] == seleccionado][0]
                df.at[idx, "Idea de Regalo 1"] = regalo_1
                df.at[idx, "Idea de Regalo 2"] = regalo_2
                df.at[idx, "Idea de Regalo 3"] = regalo_3
                df.at[idx, "Idea de Regalo 4"] = regalo_4
                df.at[idx, "Talla / Notas"] = notas

                conn.update(worksheet="Regalos", data=df)
                st.success(f"¡Listo, {seleccionado}! Tus ideas de regalo se guardaron correctamente.")
                st.balloons()
    else:
        st.warning("👆 Selecciona tu nombre arriba para abrir tu formulario.")
