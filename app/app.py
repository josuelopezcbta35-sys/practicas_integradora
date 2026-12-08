from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------------------------------------------------
# CONFIGURACIÓN DE PÁGINA
# ---------------------------------------------------------
st.set_page_config(
    page_title="Analítica de Talento y Compensaciones",
    page_icon="📊",
    layout="wide",
)

# ---------------------------------------------------------
# RUTAS Y CARGA DE RECURSOS (CON MODO DEGRADADO)
# ---------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
RUTA_CSV = BASE_DIR / "data" / "empleados_analitica.csv"
RUTA_MOD_SALARIO = BASE_DIR / "models" / "modelo_salario_v1.joblib"
RUTA_MOD_ROTACION = BASE_DIR / "models" / "modelo_rotacion_v1.joblib"


@st.cache_data
def cargar_datos():
    if RUTA_CSV.exists():
        return pd.read_csv(RUTA_CSV), False
    # Modo degradado: dataset sintético de respaldo si no se encuentra el CSV
    rng = np.random.default_rng(42)
    df_respaldo = pd.DataFrame({
        "ciudad": rng.choice(["CDMX", "Monterrey", "Guadalajara"], 100),
        "departamento": rng.choice(["Tecnología", "Ventas", "Operaciones", "RRHH"], 100),
        "nivel_puesto": rng.choice(["Junior", "Semi-Senior", "Senior", "Gerencia"], 100),
        "modalidad": rng.choice(["Híbrido", "Remoto", "Presencial"], 100),
        "edad": rng.integers(22, 55, 100),
        "experiencia_anios": rng.integers(1, 20, 100),
        "antiguedad_empresa_anios": rng.integers(0, 10, 100),
        "salario_mensual_mxn": rng.normal(28000, 8500, 100).clip(10000, 80000),
        "horas_semanales": rng.integers(38, 52, 100),
        "evaluacion_desempeno": rng.uniform(2.5, 5.0, 100).round(1),
        "satisfaccion_laboral": rng.uniform(1.5, 5.0, 100).round(1),
        "capacitaciones_anuales": rng.integers(0, 6, 100),
        "rotacion": rng.choice(["No", "Sí"], 100, p=[0.8, 0.2]),
    })
    return df_respaldo, True


@st.cache_resource
def cargar_modelos():
    mod_sal = joblib.load(RUTA_MOD_SALARIO) if RUTA_MOD_SALARIO.exists() else None
    mod_rot = joblib.load(RUTA_MOD_ROTACION) if RUTA_MOD_ROTACION.exists() else None
    return mod_sal, mod_rot


df, modo_degradado_datos = cargar_datos()
modelo_salario, modelo_rotacion = cargar_modelos()

# ---------------------------------------------------------
# BARRA LATERAL: FILTROS GLOBALES
# ---------------------------------------------------------
st.sidebar.header("🔍 Filtros Globales")

deptos_disp = sorted(df["departamento"].dropna().unique().tolist())
ciudades_disp = sorted(df["ciudad"].dropna().unique().tolist())
modalidades_disp = sorted(df["modalidad"].dropna().unique().tolist())

sel_deptos = st.sidebar.multiselect("Departamento", deptos_disp, default=deptos_disp)
sel_ciudades = st.sidebar.multiselect("Ciudad", ciudades_disp, default=ciudades_disp)
sel_modalidad = st.sidebar.multiselect("Modalidad", modalidades_disp, default=modalidades_disp)

df_filtrado = df[
    (df["departamento"].isin(sel_deptos))
    & (df["ciudad"].isin(sel_ciudades))
    & (df["modalidad"].isin(sel_modalidad))
].copy()

# ---------------------------------------------------------
# ENCABEZADO Y AVISOS DE ESTADO
# ---------------------------------------------------------
st.title("📊 Sistema de Analítica de Recursos Humanos y Compensaciones")
st.markdown(
    "Integración de limpieza de datos (Entregable 1), exploración estadística (Entregable 2) "
    "y modelos predictivos validados (Entregable 3)."
)

if modo_degradado_datos:
    st.warning("⚠️ Modo degradado activo: No se encontró `data/empleados_analitica.csv`. Mostrando datos de respaldo.")

if df_filtrado.empty:
    st.error("No hay registros que coincidan con los filtros seleccionados. Ajusta la barra lateral.")
    st.stop()

# ---------------------------------------------------------
# PESTAÑAS PRINCIPALES
# ---------------------------------------------------------
tab_eda, tab_pred, tab_notas = st.tabs([
    "📈 Exploración y KPIs",
    "🤖 Simulador Predictivo (ML)",
    "ℹ️ Metodología y Limitaciones",
])

# === TAB 1: KPIs Y VISUALIZACIONES INTERACTIVAS ===
with tab_eda:
    st.subheader("Indicadores Clave del Segmento Seleccionado")

    rot_bin = df_filtrado["rotacion"].astype(str).str.strip().isin(["Sí", "Si", "1", "Yes"])
    tasa_rotacion = rot_bin.mean() * 100

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Empleados", f"{len(df_filtrado):,}")
    c2.metric("Mediana Salarial", f"${df_filtrado['salario_mensual_mxn'].median():,.0f} MXN")
    c3.metric("Promedio Salarial", f"${df_filtrado['salario_mensual_mxn'].mean():,.0f} MXN")
    c4.metric("Tasa de Rotación", f"{tasa_rotacion:.1f}%")

    st.divider()

    col_g1, col_g2 = st.columns(2)

    with col_g1:
        fig_box = px.box(
            df_filtrado,
            x="departamento",
            y="salario_mensual_mxn",
            color="departamento",
            title="Distribución Salarial por Departamento",
            labels={"salario_mensual_mxn": "Salario Mensual (MXN)", "departamento": "Departamento"},
            template="plotly_white",
        )
        fig_box.update_layout(showlegend=False)
        st.plotly_chart(fig_box, use_container_width=True)

    with col_g2:
        fig_scatter = px.scatter(
            df_filtrado,
            x="experiencia_anios",
            y="salario_mensual_mxn",
            color="nivel_puesto",
            hover_data=["ciudad", "departamento", "satisfaccion_laboral"],
            title="Experiencia vs. Salario por Nivel de Puesto",
            labels={
                "experiencia_anios": "Años de Experiencia",
                "salario_mensual_mxn": "Salario Mensual (MXN)",
                "nivel_puesto": "Nivel",
            },
            template="plotly_white",
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

    df_rot_depto = (
        df_filtrado.assign(es_rotacion=rot_bin.astype(int))
        .groupby(["departamento", "modalidad"], as_index=False)["es_rotacion"]
        .mean()
    )
    df_rot_depto["porcentaje_rotacion"] = (df_rot_depto["es_rotacion"] * 100).round(1)

    fig_bar = px.bar(
        df_rot_depto,
        x="departamento",
        y="porcentaje_rotacion",
        color="modalidad",
        barmode="group",
        title="Tasa de Rotación (%) por Departamento y Modalidad de Trabajo",
        labels={
            "porcentaje_rotacion": "Rotación (%)",
            "departamento": "Departamento",
            "modalidad": "Modalidad",
        },
        template="plotly_white",
    )
    st.plotly_chart(fig_bar, use_container_width=True)

# === TAB 2: SIMULADOR PREDICTIVO ===
with tab_pred:
    st.subheader("Simulador de Compensación y Riesgo de Rotación")
    st.write("Ingresa las características del perfil para estimar su banda salarial y probabilidad de salida.")

    with st.form("form_prediccion"):
        col_f1, col_f2, col_f3 = st.columns(3)

        with col_f1:
            in_depto = st.selectbox("Departamento", deptos_disp)
            in_ciudad = st.selectbox("Ciudad", ciudades_disp)
            in_nivel = st.selectbox("Nivel de Puesto", sorted(df["nivel_puesto"].dropna().unique()))
            in_modalidad = st.selectbox("Modalidad", modalidades_disp)

        with col_f2:
            in_edad = st.slider("Edad", 18, 65, 32)
            in_exp = st.slider("Años de Experiencia Total", 0, 40, 5)
            in_antig = st.slider("Antigüedad en la Empresa (años)", 0, 30, 2)
            in_horas = st.slider("Horas Semanales", 30, 65, 42)

        with col_f3:
            in_desemp = st.slider("Evaluación de Desempeño (1-5)", 1.0, 5.0, 4.0, step=0.1)
            in_satisf = st.slider("Satisfacción Laboral (1-5)", 1.0, 5.0, 3.8, step=0.1)
            in_capacit = st.number_input("Capacitaciones Anuales", min_value=0, max_value=20, value=2)

        submit = st.form_submit_button("Calcular Predicción", type="primary")

    if submit:
        entrada = pd.DataFrame([{
            "edad": in_edad,
            "experiencia_anios": in_exp,
            "antiguedad_empresa_anios": in_antig,
            "horas_semanales": in_horas,
            "evaluacion_desempeno": in_desemp,
            "satisfaccion_laboral": in_satisf,
            "capacitaciones_anuales": in_capacit,
            "ciudad": in_ciudad,
            "departamento": in_depto,
            "nivel_puesto": in_nivel,
            "modalidad": in_modalidad,
        }])

        col_res1, col_res2 = st.columns(2)

        with col_res1:
            if modelo_salario is not None:
                sal_pred = modelo_salario.predict(entrada)[0]
                st.success(f"### 💰 Salario Estimado: ${sal_pred:,.2f} MXN/mes")
                mediana_depto = df[df["departamento"] == in_depto]["salario_mensual_mxn"].median()
                diff_pct = ((sal_pred - mediana_depto) / mediana_depto) * 100
                st.info(
                    f"Comparación interna: Este monto se ubica **{diff_pct:+.1f}%** respecto a la "
                    f"mediana actual del área de **{in_depto}** (${mediana_depto:,.0f} MXN)."
                )
            else:
                sal_pred = df[df["departamento"] == in_depto]["salario_mensual_mxn"].median()
                st.warning(f"⚠️ Modelo de salario no encontrado. Estimación de respaldo (mediana): ${sal_pred:,.2f} MXN")

        with col_res2:
            if modelo_rotacion is not None:
                entrada_clf = entrada.copy()
                entrada_clf["salario_mensual_mxn"] = sal_pred
                prob_rot = modelo_rotacion.predict_proba(entrada_clf)[0][1]

                if prob_rot >= 0.60:
                    st.error(f"### 🚨 Riesgo de Rotación Alto: {prob_rot:.1%}")
                    st.write("Sugerencia: Revisar carga horaria, esquema salarial y plan de desarrollo.")
                elif prob_rot >= 0.35:
                    st.warning(f"### ⚠️ Riesgo de Rotación Moderado: {prob_rot:.1%}")
                    st.write("Sugerencia: Monitorear satisfacción laboral en el próximo trimestre.")
                else:
                    st.success(f"### ✅ Riesgo de Rotación Bajo: {prob_rot:.1%}")
                    st.write("Perfil con indicadores estables de retención.")
            else:
                st.info("ℹ️ Modelo secundario de rotación (`modelo_rotacion_v1.joblib`) no cargado.")

# === TAB 3: LIMITACIONES Y NOTAS TÉCNICAS ===
with tab_notas:
    st.subheader("Alcance, Limitaciones y Gobierno del Modelo")
    st.markdown("""
    - **Naturaleza observacional:** Las estimaciones reflejan patrones históricos de la organización y deben usarse como referencia de apoyo para Recursos Humanos, no como regla automática.
    - **Variables no capturadas:** Factores externos como inflación regional, certificaciones técnicas específicas o habilidades blandas no están incluidos en el dataset actual.
    - **Mantenimiento:** Se recomienda reentrenar los artefactos `.joblib` cada semestre o tras ajustes tabulares generales.
    """)