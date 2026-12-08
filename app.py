import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd

st.set_page_config(
    page_title="Amigo Secreto Familiar 🎁",
    page_icon="🎄",
    layout="centered"
)

st.title("🎄 Lista de Deseos - Amigo Secreto")
st.markdown(
    "Busca tu nombre en la tabla, haz doble clic en las celdas para escribir "
    "qué te gustaría recibir y presiona **Guardar cambios**."
)

# Conexión a Google Sheets
conn = st.connection("gsheets", type=GSheetsConnection)

# Leer datos actuales (ttl=0 evita que muestre datos viejos en caché)
df = conn.read(worksheet="Regalos", ttl=0)

# Limpiar filas completamente vacías si las hay
df = df.dropna(how="all")

# Convertir valores vacíos (NaN/float) a texto vacío para evitar el error de tipo
df = df.fillna("").astype(str)

# Tabla editable en línea
edited_df = st.data_editor(
    df,
    num_rows="fixed",          # Evita que agreguen o borren filas por error
    use_container_width=True,
    hide_index=True,
    column_config={
        "Participante": st.column_config.TextColumn(
            "Participante",
            disabled=True,     # Bloquea la columna de nombres para que nadie la borre
        ),
        "Idea de Regalo 1": st.column_config.TextColumn(
            "Idea de Regalo 1 🎁",
            width="medium",
        ),
        "Idea de Regalo 2": st.column_config.TextColumn(
            "Idea de Regalo 2 🎁",
            width="medium",
        ),
                "Idea de Regalo 3": st.column_config.TextColumn(
            "Idea de Regalo 3 🎁",
            width="medium",
        ),
                "Idea de Regalo 4": st.column_config.TextColumn(
            "Idea de Regalo 4 🎁",
            width="medium",
        ),
        "Talla / Notas": st.column_config.TextColumn(
            "Talla / Color / Link",
            width="medium",
        ),
    },
)

if st.button("💾 Guardar cambios", type="primary"):
    conn.update(worksheet="Regalos", data=edited_df)
    st.success("¡Tus ideas de regalo se guardaron correctamente!")
    st.balloons()