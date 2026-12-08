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

# Limpiar filas vacías, convertir a texto y quitar espacios ocultos en encabezados
df = df.dropna(how="all").fillna("").astype(str)
df.columns = df.columns.str.strip()

# Separar en dos pestañas claras
tab_ver, tab_editar = st.tabs(["🎁 Ver lista de regalos", "✏️ Anotar mis regalos"])

# --- PESTAÑA 1: SOLO LECTURA (OPTIMIZADA PARA CELULAR) ---
with tab_ver:
    st.subheader("¿Qué quiere cada integrante?")
    st.caption("Toca el nombre de la persona que te tocó para ver sus ideas completas.")

    filtro = st.selectbox(
        "Buscar persona:",
        ["Mostrar todos"] + df["Participante"].tolist(),
        key="filtro_ver"
    )

    df_mostrar = df if filtro == "Mostrar todos" else df[df["Participante"] == filtro]

    for _, fila in df_mostrar.iterrows():
        nombre = fila["Participante"]
        regalos = [
            fila["Idea de Regalo 1"],
            fila["Idea de Regalo 2"],
            fila["Idea de Regalo 3"],
            fila["Idea de Regalo 4"],
        ]
        regalos_llenos = [r for r in regalos if r.strip() != ""]
        notas = fila["Talla / Notas"].strip()

        estado = f"✅ ({len(regalos_llenos)} ideas)" if regalos_llenos or notas else "⏳ Pendiente"
        expandir = (filtro != "Mostrar todos")

        with st.expander(f"🎁 **{nombre}** — {estado}", expanded=expandir):
            if regalos_llenos:
                for i, regalo in enumerate(regalos_llenos, start=1):
                    st.markdown(f"**{i}.** {regalo}")
            else:
                st.write("_Aún no ha agregado ideas de regalo._")

            if notas:
                st.info(f"📝 **Talla / Color / Link:** {notas}")

# --- PESTAÑA 2: FORMULARIO INDIVIDUAL ---
with tab_editar:
    st.subheader("Escribe lo que te gustaría recibir")

    opciones = ["-- Elige tu nombre --"] + df["Participante"].tolist()
    seleccionado = st.selectbox("¿Quién eres?", opciones)

    if seleccionado != "-- Elige tu nombre --":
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
