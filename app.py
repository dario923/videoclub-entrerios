import streamlit as st
import pandas as pd

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(page_title="Videoclub Entre Ríos", page_icon="🎬", layout="wide")

# --- ESTILO CSS REFORZADO (Sin errores de color) ---
st.markdown("""
    <style>
    .movie-card {
        background-color: rgba(128, 128, 128, 0.1);
        padding: 20px;
        border-radius: 12px;
        border: 1px solid rgba(128, 128, 128, 0.3);
        margin-bottom: 10px;
        min-height: 180px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .movie-title {
        color: red;
        font-size: 1.15rem !important;
        font-weight: bold;
        margin-bottom: 8px;
    }
    .movie-info {
        font-size: 0.95rem;
        line-height: 1.4;
    }
    .btn-ver-final {
        display: block;
        text-align: center;
        background-color: #FF4B4B;
        color: white !important;
        padding: 10px;
        border-radius: 8px;
        text-decoration: none !important;
        font-weight: bold;
        width: 100%;
        box-sizing: border-box;
    }
    .btn-ver-final:hover {
        background-color: #CC0000;
    }
    </style>
    """, unsafe_allow_html=True)

# --- CARGA DE DATOS ---
@st.cache_data(ttl=600)
def cargar_datos(url_compartir):
    csv_url = url_compartir.replace('/edit?usp=sharing', '/export?format=csv')
    df = pd.read_csv(csv_url)
    df.columns = df.columns.str.strip()
    df['Año'] = pd.to_numeric(df['Año'], errors='coerce').fillna(0).astype(int)
    df['Director'] = df['Director'].astype(str).str.strip()
    return df

VINCULO_SHEET = "https://docs.google.com/spreadsheets/d/12T-8YFhnvfLNmNWrvb-kZQIAgCRjCmVKEKeWrNM8IvU/edit?usp=sharing"

try:
    df = cargar_datos(VINCULO_SHEET)
except Exception as e:
    st.error(f"⚠️ Error: {e}")
    st.stop()

# --- SIDEBAR (Filtros) ---
st.sidebar.title("🎬 Cineclub Digital")
busqueda = st.sidebar.text_input("🔍 Buscar por título:", placeholder="Ej: Tiempo de revancha...")

# --- LÓGICA DE FILTRADO ---
df_filtrado = df.copy()
if busqueda:
    df_filtrado = df_filtrado[df_filtrado['Titulo'].str.contains(busqueda, case=False, na=False)]

# --- PAGINACIÓN ---
items_por_pagina = 9
paginas_totales = max((len(df_filtrado) // items_por_pagina) + 1, 1)
pagina_actual = st.sidebar.number_input("Página", min_value=1, max_value=paginas_totales, step=1)
inicio = (pagina_actual - 1) * items_por_pagina
df_a_mostrar = df_filtrado.iloc[inicio:inicio + items_por_pagina]

# --- CUERPO PRINCIPAL ---
st.title("🎥 Videoclub Digital Entre Ríos")

cols = st.columns(3)
for i, (idx, row) in enumerate(df_a_mostrar.iterrows()):
    with cols[i % 3]:
        with st.container():
            st.markdown(f"""
                <div class="movie-card">
                    <div>
                        <div class="movie-title">{row['Titulo']}</div>
                        <div class="movie-info">
                            <b>🎬 Director:</b> {row['Director']}<br>
                            <b>📅 Año:</b> {row['Año']}
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            c1, c2 = st.columns(2)
            with c1:
                st.link_button("ℹ️ Info", str(row['Link_Info']), use_container_width=True)
            with c2:
                # ENLACE LIMPIO PARA EVITAR BLOQUEO DE NAVEGADOR
                st.markdown(f'<a href="{row["Link_Video"]}" target="_blank" rel="noopener noreferrer" class="btn-ver-final">▶️ Ver</a>', unsafe_allow_html=True)

st.divider()
st.markdown(f"<p style='text-align: center; color: gray;'>© 2026 Archivo Digital de Cine - Dario Sanabria</p>", unsafe_allow_html=True)

if __name__ == "__main__":
    pass # Streamlit maneja la ejecución