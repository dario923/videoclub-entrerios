import streamlit as st
import pandas as pd

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(page_title="Videoclub Entre Ríos", page_icon="🎬", layout="wide")

# --- ESTILO CSS REFORZADO (Modo Dark Friendly) ---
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
        color: #FF4B4B; /* Rojo vibrante para resaltar en modo oscuro */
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
    df['Titulo'] = df['Titulo'].astype(str).str.strip()
    return df

VINCULO_SHEET = "https://docs.google.com/spreadsheets/d/12T-8YFhnvfLNmNWrvb-kZQIAgCRjCmVKEKeWrNM8IvU/edit?usp=sharing"

try:
    df = cargar_datos(VINCULO_SHEET)
except Exception as e:
    st.error(f"⚠️ Error: {e}")
    st.stop()

# --- SIDEBAR (Filtros Avanzados) ---
st.sidebar.title("🎬 Cineclub Digital")

# 1. Filtro por Texto (Título)
busqueda = st.sidebar.text_input("🔍 Buscar por título:", placeholder="Ej: Tiempo de revancha...")

# 2. Filtro por Director (Desplegable)
directores_unicos = sorted(df['Director'].unique().tolist())
if "nan" in directores_unicos: directores_unicos.remove("nan")
opciones_director = ["Todos los directores"] + directores_unicos

director_seleccionado = st.sidebar.selectbox(
    "🎥 Filtrar por Director:",
    options=opciones_director
)

# --- LÓGICA DE FILTRADO COMBINADA ---
df_filtrado = df.copy()

if busqueda:
    df_filtrado = df_filtrado[df_filtrado['Titulo'].str.contains(busqueda, case=False, na=False)]

if director_seleccionado != "Todos los directores":
    df_filtrado = df_filtrado[df_filtrado['Director'] == director_seleccionado]

# --- PAGINACIÓN ---
items_por_pagina = 9
# Calculamos las páginas según el resultado del filtro
total_resultados = len(df_filtrado)
paginas_totales = max((total_resultados // items_por_pagina) + (1 if total_resultados % items_por_pagina > 0 else 0), 1)

pagina_actual = st.sidebar.number_input("Página", min_value=1, max_value=paginas_totales, step=1)
st.sidebar.write(f"🎞️ Mostrando {total_resultados} películas")

inicio = (pagina_actual - 1) * items_por_pagina
df_a_mostrar = df_filtrado.iloc[inicio:inicio + items_por_pagina]

# --- CUERPO PRINCIPAL ---
st.title("🎥 Videoclub Digital Entre Ríos")

if total_resultados == 0:
    st.warning("No se encontraron películas con esos filtros.")
else:
    cols = st.columns(3)
    for i, (idx, row) in enumerate(df_a_mostrar.iterrows()):
        with cols[i % 3]:
            # Contenedor visual de la película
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
            
            # Botones de Acción
            c1, c2 = st.columns(2)
            with c1:
                st.link_button("ℹ️ Info", str(row['Link_Info']), use_container_width=True)
            with c2:
                st.markdown(f'<a href="{row["Link_Video"]}" target="_blank" rel="noopener noreferrer" class="btn-ver-final">▶️ Ver</a>', unsafe_allow_html=True)

st.divider()
st.markdown(f"<p style='text-align: center; color: gray;'>© 2026 Archivo Digital de Cine </p>", unsafe_allow_html=True)

if __name__ == "__main__":
    pass