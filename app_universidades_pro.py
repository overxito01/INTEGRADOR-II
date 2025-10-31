
# app.py
# UniCost Perú — Single-file Streamlit app (localhost)
# apertura Terminal
# ejecutaesto: cd ~/Desktop/Python-PG
# yluego las 2 lineas siguientes juntas
# pip3 install streamlit
# streamlit run app_universidades_pro.py
# Ejecuta:  streamlit run app.py

from __future__ import annotations
import math
import random
from datetime import datetime
from io import StringIO
from typing import Tuple

import numpy as np
import pandas as pd
import streamlit as st

# ----------------------------
# Configuración de página
# ----------------------------
st.set_page_config(
    page_title="UniCost Perú",
    page_icon="🎓",
    layout="wide",
)

# ----------------------------
# Fronted
# ----------------------------
CUSTOM_CSS = """
<style>
:root{
  --primary:#3b82f6;
  --bg:#f9fafb;
  --surface:#ffffff;
  --text:#1f2937;
  --muted:#6b7280;
  --border:#e5e7eb;
}
html, body, [data-testid="stAppViewContainer"]{
  background:var(--bg);
  color:var(--text);
  font-family: 'Manrope', system-ui, -apple-system, Segoe UI, Roboto, Ubuntu, Cantarell, 'Noto Sans', sans-serif;
}
header[data-testid="stHeader"]{ background:transparent; }
.block-container{ padding-top:1rem; padding-bottom:3rem; }
.uc-card{
  background:var(--surface);
  border: 1px solid var(--border);
  border-radius: .75rem;
  box-shadow: 0 1px 2px rgba(0,0,0,.04);
  padding: 1.25rem;
}
.uc-kpi .uc-label{ color:var(--muted); font-size:.9rem; font-weight:600; }
.uc-kpi .uc-value{ font-size:1.8rem; font-weight:800; margin-top:.25rem; }
.uc-footer{
  margin-top:3rem;
  padding:1rem 0;
  border-top:1px solid var(--border);
  color:var(--muted);
  text-align:center;
  background:var(--surface);
  border-radius:.75rem;
}
.uc-title{
  font-size:1.75rem; font-weight:800; margin: .25rem 0 1rem 0;
}
.uc-table thead tr th{
  text-transform: uppercase;
  letter-spacing:.03em;
  font-size:.72rem;
  color:var(--muted);
  background:#f5f6f8;
  border-bottom:1px solid var(--border);
}
.uc-table tbody tr td{
  font-size:.92rem;
  border-bottom:1px solid var(--border);
}
.uc-em{ font-weight:700; color:var(--text); }
.uc-muted{ color:var(--muted); }
.uc-badge{
  display:inline-block; padding:.15rem .5rem; border-radius:.5rem;
  font-weight:600; font-size:.75rem; background:#edf2ff; color:#1d4ed8;
  border:1px solid #dbeafe;
}
.sidebar .sidebar-content{ background:var(--surface); }
[data-testid="stSidebar"]{
  border-right:1px solid var(--border);
}
input[type="range"]{ accent-color: var(--primary); }
.uc-topbar{
  height:64px; display:flex; align-items:center; border-bottom:1px solid var(--border);
  position:sticky; top:0; z-index:10; background:rgba(249,250,251,.8); backdrop-filter:saturate(120%) blur(6px);
  padding:0 12px;
}
.uc-logo{ color:var(--primary); display:flex; align-items:center; gap:.5rem; }
.uc-logo svg{ width:28px; height:28px; }
.uc-titlebar{ font-weight:800; font-size:1.05rem; margin-left:.25rem; }
.uc-table-container{
  border:1px solid var(--border); border-radius:.75rem; overflow:hidden; background:var(--surface);
}
.uc-pagination{
  display:flex; justify-content:space-between; align-items:center; gap:.75rem; padding:.75rem 1rem; border-top:1px solid var(--border);
  background:var(--surface);
}
.uc-btn{
  border:1px solid var(--border); background:var(--surface); padding:.4rem .7rem; border-radius:.5rem; font-weight:600;
}
.uc-btn:disabled{ opacity:.5; }
.uc-help{ color:var(--muted); font-size:.85rem; }
</style>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;700;800&display=swap" rel="stylesheet">
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ----------------------------
# Base de datos
# ----------------------------
def format_money(v: float, currency: str = "PEN") -> str:
    """Formatea moneda sin dependencia externa."""
    if v is None or (isinstance(v, float) and (math.isnan(v) or math.isinf(v))):
        return "—"
    symbol = "S/" if currency == "PEN" else "US$"
    # sin decimales para matrícula/mensualidad a demanda; aquí 0 decimales por consistencia visual
    return f"{symbol} {abs(v):,.0f}".replace(",", "X").replace(".", ",").replace("X", ".")

@st.cache_data(show_spinner=False)
def simulate_data(seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    universidades = [
        # LIMA – PRINCIPALES
        ("Pontificia Universidad Católica del Perú (PUCP)", "Lima (sede principal)", "Privada"),
        ("Universidad Nacional Mayor de San Marcos (UNMSM)", "Lima", "Pública"),
        ("Universidad Nacional de Ingeniería (UNI)", "Lima", "Pública"),
        ("Universidad Nacional Agraria La Molina (UNALM)", "Lima", "Pública"),
        ("Universidad de Lima (ULima)", "Lima", "Privada"),
        ("Universidad Peruana Cayetano Heredia (UPCH)", "Lima", "Privada"),
        ("Universidad Peruana de Ciencias Aplicadas (UPC)", "Lima – Monterrico / San Isidro / Villa / San Miguel", "Privada"),
        ("Universidad San Martín de Porres (USMP)", "Lima – Santa Anita / La Molina / Chiclayo", "Privada"),
        ("Universidad Ricardo Palma (URP)", "Lima – Surco", "Privada"),
        ("Universidad San Ignacio de Loyola (USIL)", "Lima – La Molina / Magdalena / Pachacamac", "Privada"),
        ("Universidad Científica del Sur (UCSUR)", "Lima – Villa", "Privada"),
        ("Universidad Nacional Federico Villarreal (UNFV)", "Lima (varios locales)", "Pública"),

        # MULTI-SEDE GRANDES
        ("Universidad Tecnológica del Perú (UTP)", "Múltiples sedes: Lima (varias), Arequipa, Chiclayo, Trujillo, Piura, Huancayo, Chimbote, Ica", "Privada"),
        ("Universidad César Vallejo (UCV)", "Trujillo, Lima Norte, Lima Este, Piura, Chiclayo, Chimbote, Tarapoto, Moyobamba, Arequipa", "Privada"),
        ("Universidad Privada del Norte (UPN)", "Trujillo, Cajamarca, Chiclayo, Piura, Lima Norte, Lima Este, Comas, Los Olivos", "Privada"),
        ("Universidad Continental (UC)", "Huancayo (principal), Lima, Arequipa, Cusco", "Privada"),

        # NORTE
        ("Universidad de Piura (UDEP)", "Piura / Lima", "Privada"),
        ("Universidad Nacional Pedro Ruiz Gallo (UNPRG)", "Lambayeque – Chiclayo", "Pública"),
        ("Universidad Nacional de Trujillo (UNT)", "La Libertad – Trujillo", "Pública"),
        ("Universidad Privada Antenor Orrego (UPAO)", "Trujillo / Piura", "Privada"),
        ("Universidad Católica Los Ángeles de Chimbote (ULADECH)", "Áncash – Chimbote / sedes académicas", "Privada"),

        # SUR
        ("Universidad Nacional de San Agustín (UNSA)", "Arequipa", "Pública"),
        ("Universidad Católica de Santa María (UCSM)", "Arequipa", "Privada"),
        ("Universidad Nacional del Altiplano (UNA)", "Puno", "Pública"),
        ("Universidad Andina del Cusco (UAC)", "Cusco", "Privada"),

        # SELVA / ORIENTE
        ("Universidad Nacional de la Amazonía Peruana (UNAP)", "Loreto – Iquitos", "Pública"),

        # CENTRO
        ("Universidad Nacional Daniel Alcides Carrión (UNDAC)", "Pasco / Cerro de Pasco / sedes en la sierra central", "Pública"),
        ("Universidad Nacional José Faustino Sánchez Carrión (UNJFSC)", "Lima – Huacho", "Pública"),
        ("Universidad Nacional de Cajamarca (UNC)", "Cajamarca", "Pública"),
    ]
    carreras = ["Ingeniería", "Administración", "Derecho", "Economía", "Arquitectura", "Turismo", "Medicina"]
    anios = [2023, 2024, 2025]

    rows = []
    for uni, ciudad, tipo in universidades:
        # rangos por tipo
        if tipo == "Pública":
            base_mat = 400
            base_men = 350
        else:
            # privada estrato alto (PUCP, UPC, ULima, UPCH)
            if any(x in uni for x in ["Católica del Perú", "PUCP", "Ciencias Aplicadas (UPC)", "de Lima (ULima)", "Cayetano Heredia"]):
                base_mat = 1800
                base_men = 1600
            else:
                # privada accesible / multi-sede (UTP, UCV, UPN, Continental, USIL, UPAO)
                base_mat = 500
                base_men = 650
        for carrera in carreras:
            # no todas las combinaciones (muestra 30-100 filas)
            if rng.random() < 0.55:
                for anio in anios:
                    # pequeñas variaciones año a año
                    factor = (1 + 0.05 * (anio - 2023))
                    matricula = rng.normal(base_mat, base_mat * 0.12) * factor
                    mensualidad = rng.normal(base_men, base_men * 0.10) * factor
                    matricula = max(300, float(matricula))
                    mensualidad = max(250, float(mensualidad))
                    costo_anual = matricula + (mensualidad * 10)
                    rows.append(
                        dict(
                            Universidad=uni,
                            Ciudad=ciudad,
                            Tipo=tipo,
                            Carrera=carrera,
                            Año=anio,
                            Matricula=round(matricula, 2),
                            Mensualidad=round(mensualidad, 2),
                            Costo_Anual=round(costo_anual, 2),
                        )
                    )
    df = pd.DataFrame(rows)
    # Aseguramos tamaño razonable
    if len(df) < 30:
        # fuerza algunas filas extra
        while len(df) < 40:
            df = pd.concat([df, df.sample(1, replace=True, random_state=random.randint(0, 10000))], ignore_index=True)
    return df

def apply_filters(
    df: pd.DataFrame,
    q: str,
    tipo: str,
    ciudad: str,
    carrera: str,
    uni_especifica: str,
    presupuesto_on: bool,
    presupuesto: float,
) -> pd.DataFrame:
    out = df.copy()
    if q:
        out = out[out["Universidad"].str.contains(q, case=False, na=False)]
    if tipo != "Todas":
        out = out[out["Tipo"] == tipo]
    if ciudad != "Todas":
        out = out[out["Ciudad"] == ciudad]
    if carrera != "Todas":
        out = out[out["Carrera"] == carrera]
    if uni_especifica != "Todas":
        out = out[out["Universidad"] == uni_especifica]
    if presupuesto_on:
        out = out[out["Mensualidad"] <= float(presupuesto)]
    return out

def convert_currency(df: pd.DataFrame, moneda: str, tc: float) -> Tuple[pd.DataFrame, str]:
    if moneda == "USD":
        conv = df.copy()
        conv[["Matricula", "Mensualidad", "Costo_Anual"]] = conv[["Matricula", "Mensualidad", "Costo_Anual"]] / max(tc, 0.0001)
        return conv, "USD"
    return df, "PEN"

def kpis(df: pd.DataFrame) -> Tuple[int, float, float, float]:
    if df.empty:
        return 0, 0.0, 0.0, 0.0
    return (
        df["Universidad"].nunique(),
        float(df["Costo_Anual"].mean()),
        float(df["Costo_Anual"].max()),
        float(df["Costo_Anual"].min()),
    )

# ----------------------------
# Top bar (igual al Fronted)
# ----------------------------
topbar_cols = st.columns([1, 8, 3], vertical_alignment="center")
with topbar_cols[0]:
    st.markdown(
        """
<div class="uc-topbar">
  <div class="uc-logo">
    <svg viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg"><path d="M4 42.4379C4 42.4379 14.0962 36.0744 24 41.1692C35.0664 46.8624 44 42.2078 44 42.2078L44 7.01134C44 7.01134 35.068 11.6577 24.0031 5.96913C14.0971 0.876274 4 7.27094 4 7.27094L4 42.4379Z" fill="currentColor"></path></svg>
    <span class="uc-titlebar">UniCost Perú</span>
  </div>
</div>
        """,
        unsafe_allow_html=True,
    )
with topbar_cols[1]:
    st.write("")  # espacio
with topbar_cols[2]:
    st.write("")

st.write("")  # separación visual

# ----------------------------
# Carga de datos
# ----------------------------
df_raw = simulate_data()

# ----------------------------
# Sidebar – Filtros - backend
# ----------------------------
with st.sidebar:
    st.markdown("### Filtros")
    q = st.text_input("Buscar universidad…", key="q", help="Escribe parte del nombre de la universidad.")
    tipos = ["Todas"] + sorted(df_raw["Tipo"].unique().tolist())
    tipo = st.selectbox("Tipo de Institución", tipos, index=0)
    c1, c2 = st.columns(2)
    with c1:
        moneda = st.selectbox("Moneda", ["Soles", "USD"], index=0)
    with c2:
        tc = st.number_input("Tipo de Cambio", min_value=0.0001, value=3.75, step=0.01, help="Usado al mostrar en USD.")
    ciudades = ["Todas"] + sorted(df_raw["Ciudad"].unique().tolist())
    ciudad = st.selectbox("Ciudad", ciudades, index=0)
    carreras = ["Todas"] + sorted(df_raw["Carrera"].unique().tolist())
    carrera = st.selectbox("Carrera", carreras, index=0)
    unis = ["Todas"] + sorted(df_raw["Universidad"].unique().tolist())
    uni_especifica = st.selectbox("Universidad Específica", unis, index=0)

    presupuesto_on = st.checkbox("Aplicar Presupuesto Mensual", value=False)
    presupuesto = st.slider("Presupuesto Mensual", 0, 10000, 5000, 100, disabled=(not presupuesto_on))
    st.caption("S/ 0 — S/ 10,000")

    anios_acad = st.selectbox("Años Académicos", [1,2,3,4,5,6,7], index=4, help="Configuración para futuras pantallas.")

    colb1, colb2 = st.columns(2)
    with colb1:
        if st.button("Reset filtros", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()
    with colb2:
        st.write("")  # ocupado por el botón de export en el cuerpo

# ----------------------------
# Filtrado y conversión
# ----------------------------
filtered = apply_filters(
    df_raw, q, tipo, ciudad, carrera, uni_especifica, presupuesto_on, presupuesto
)
moneda_code = "PEN" if moneda == "Soles" else "USD"
df_view, code = convert_currency(filtered, moneda_code if moneda_code == "USD" else "PEN", tc)

# ----------------------------
# KPIs
# ----------------------------
st.markdown("#### Indicadores Clave de Rendimiento (KPIs)")
k_uni, k_avg, k_max, k_min = kpis(df_view)

kc1, kc2, kc3, kc4 = st.columns(4)
for col, label, val in [
    (kc1, "Número de universidades", f"{k_uni}"),
    (kc2, "Costo promedio anual", format_money(k_avg, "USD" if code == "USD" else "PEN")),
    (kc3, "Más costosa", format_money(k_max, "USD" if code == "USD" else "PEN")),
    (kc4, "Menos costosa", format_money(k_min, "USD" if code == "USD" else "PEN")),
]:
    with col:
        st.markdown(f"""
<div class="uc-card uc-kpi">
  <div class="uc-label">{label}</div>
  <div class="uc-value">{val}</div>
</div>
""", unsafe_allow_html=True)

st.write("")

# ----------------------------
# Tabla comparativa (paginada)
# ----------------------------
st.markdown("#### Tabla Comparativa de Costos")

# Orden por universidad/carrera/año como en el mock
df_show = df_view.sort_values(["Universidad","Carrera","Año"]).reset_index(drop=True)

# Formateo de columnas monetarias
cur = "USD" if code == "USD" else "PEN"
fmt_cols = ["Matricula", "Mensualidad", "Costo_Anual"]
df_fmt = df_show.copy()
for c in fmt_cols:
    df_fmt[c] = df_fmt[c].apply(lambda x: format_money(x, cur))

# Paginación simple
rows_per_page = 10
total_pages = max(1, math.ceil(len(df_fmt) / rows_per_page))
page = st.session_state.get("page", 1)
colp1, colp2, colp3 = st.columns([1,6,1], vertical_alignment="center")
with colp1:
    prev = st.button("‹ Anterior", disabled=(page <= 1), key="prev")
with colp3:
    nxt = st.button("Siguiente ›", disabled=(page >= total_pages), key="next")
if prev and page > 1:
    page -= 1
if nxt and page < total_pages:
    page += 1
st.session_state["page"] = page

start = (page - 1) * rows_per_page
end = start + rows_per_page
page_df = df_fmt.iloc[start:end].reset_index(drop=True)

# Render tabla
st.markdown('<div class="uc-table-container">', unsafe_allow_html=True)
st.write(
    page_df.rename(columns={
        "Universidad": "UNIVERSIDAD",
        "Ciudad": "CIUDAD",
        "Tipo": "TIPO",
        "Carrera": "CARRERA",
        "Año": "AÑO",
        "Matricula": "MATRÍCULA",
        "Mensualidad": "MENSUALIDAD",
        "Costo_Anual": "COSTO ANUAL"
    }),
)

# Footer
st.markdown(f"""
<div class="uc-footer">
  © {datetime.now().year} UniCost Perú. Todos los derechos reservados.<br>
  <span style="font-weight:600;">Grupo-4 Curso Integrador II</span>
</div>
""", unsafe_allow_html=True)
