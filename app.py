import streamlit as st
import pandas as pd

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(page_title="Videoclub Entre Ríos", page_icon="🎬", layout="wide")

# --- ESTILO CSS ADAPTABLE ---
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
        color: #ff4b4b;
        font-size: 1.15rem !important;
        font-weight: bold;
        margin-bottom: 8px;
    }
    .movie-info {
        font-size: 0.95rem;
        line-height: 1.4;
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
    # Limpiamos nombres de directores por si tienen espacios
    df['Director'] = df['Director'].astype(str).str.strip()
    return df

VINCULO_SHEET = "https://docs.google.com/spreadsheets/d/12T-8YFhnvfLNmNWrvb-kZQIAgCRjCmVKEKeWrNM8IvU/edit?usp=sharing"

try:
    df = cargar_datos(VINCULO_SHEET)
except Exception as e:
    st.error(f"⚠️ Error: {e}")
    st.stop()

# --- SIDEBAR (Filtros Avanzados) ---
st.sidebar.title("🎬 Cineclub Digital")

# 1. Buscador por Título
busqueda = st.sidebar.text_input("🔍 Buscar por título:", placeholder="Ej: Tiempo de revancha...")

# 2. Filtro por Director (Lista Desplegable)
directores_lista = sorted(df['Director'].unique())
# Creamos etiquetas con la cantidad de pelis: "Nombre (5)"
opciones_director = ["Todos"] + [f"{d} ({len(df[df['Director']==d])})" for d in directores_lista]

director_seleccionado = st.sidebar.selectbox("👤 Seleccioná un Director:", opciones_director)

# 3. Filtro por Año (Slider)
anios_validos = df[df['Año'] > 0]['Año']
min_year, max_year = int(anios_validos.min()), int(anios_validos.max())
rango_años = st.sidebar.slider("📅 Rango de años:", min_year, max_year, (min_year, max_year))

st.sidebar.divider()

# --- LÓGICA DE FILTRADO COMBINADA ---
df_filtrado = df.copy()

# Filtro Director
if director_seleccionado != "Todos":
    # Extraemos solo el nombre del director antes del paréntesis
    nombre_dir = director_seleccionado.split(" (")[0]
    df_filtrado = df_filtrado[df_filtrado['Director'] == nombre_dir]

# Filtro Título
if busqueda:
    df_filtrado = df_filtrado[df_filtrado['Titulo'].str.contains(busqueda, case=False, na=False)]

# Filtro Año
df_filtrado = df_filtrado[(df_filtrado['Año'] >= rango_años[0]) & (df_filtrado['Año'] <= rango_años[1])]

# --- PAGINACIÓN ---
items_por_pagina = 9
total_resultados = len(df_filtrado)
paginas_totales = max((total_resultados // items_por_pagina) + (1 if total_resultados % items_por_pagina > 0 else 0), 1)

pagina_actual = st.sidebar.number_input("Página", min_value=1, max_value=paginas_totales, step=1)
st.sidebar.write(f"Mostrando **{total_resultados}** películas")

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
                info_val = str(row['Link_Info']).strip()
                if info_val != "" and info_val.lower() != "no hay info" and info_val.lower() != "nan":
                    st.link_button("ℹ️ Info", info_val, use_container_width=True)
                else:
                    st.button("Sin Info", disabled=True, use_container_width=True, key=f"btn_{idx}")
            with c2:
                st.link_button("▶️ Ver", row['Link_Video'], type="primary", use_container_width=True)
            st.write(" ")

st.divider()
st.markdown(f"<p style='text-align: center; color: gray;'>© 2026 Archivo Digital de Cine - Dario Sanabria | Página {pagina_actual} de {paginas_totales}</p>", unsafe_allow_html=True)

if __name__ == "__main__":
    pass # Streamlit maneja la ejecución