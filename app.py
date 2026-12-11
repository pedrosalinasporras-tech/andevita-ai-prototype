import streamlit as st
import pandas as pd
from src.ai_engine import generar_formulacion
from src.iot_simulator import simular_telemetria_lote
from src.rpa_exporter import guardar_en_historial, cargar_historial, generar_ficha_tecnica_txt


st.set_page_config(page_title="AndeVita AI | I+D Inteligente", page_icon="🌿", layout="wide")

st.title("🌿 AndeVita AI — Plataforma Inteligente de Formulación")
st.caption("AndeVita Foods S.A.C. | Optimización de I+D con IA Generativa, Prompt Engineering, IoT y RPA")


if "formula_actual" not in st.session_state:
    st.session_state.formula_actual = None
if "datos_iot" not in st.session_state:
    st.session_state.datos_iot = None


tab1, tab2, tab3 = st.tabs([
    "1. Co-creación de Fórmulas (IA)",
    "2. Monitoreo de Lote Piloto (IoT)",
    "3. Trazabilidad y Reportes (RPA)"
])


with tab1:
    st.subheader("Definición de Requerimientos del Producto")
    col1, col2 = st.columns([1, 2])

    with col1:
        with st.form("form_requerimientos"):
            formato = st.selectbox("Formato del producto", ["Barra proteica energética", "Mezcla instantánea en polvo", "Snack extruido saludable", "Bebida funcional"])
            objetivo = st.text_input("Objetivo nutricional / funcional", value="Alto en proteína (>18g) y energía sostenida")
            costo_max = st.slider("Costo máximo permitido por kg (S/)", min_value=10.0, max_value=35.0, value=22.0, step=0.5)
            restricciones = st.text_input("Restricciones alimentarias", value="Sin leguminosas, 100% vegano")
            submitted = st.form_submit_button("✨ Generar Formulación con IA", use_container_width=True)

        if submitted:
            with st.spinner("Analizando inventario de superalimentos andinos y optimizando proporciones..."):
                try:
                    resultado = generar_formulacion(objetivo, formato, costo_max, restricciones)
                    st.session_state.formula_actual = resultado
                    st.session_state.datos_iot = None  
                    st.success("¡Formulación óptima generada!")
                except Exception as e:
                    st.error(f"Error al conectar con la API de IA: {e}")

    with col2:
        formula = st.session_state.formula_actual
        if formula:
            st.markdown(f"### {formula['nombre_producto']}")
            st.write(formula["descripcion_comercial"])


            m1, m2, m3 = st.columns(3)
            m1.metric("Costo por kg", f"S/ {formula['costo_total_kg_soles']:.2f}")
            m2.metric("Proteína (100g)", f"{formula['proteina_total_100g']} g")
            m3.metric("Calorías (100g)", f"{formula['calorias_total_100g']} kcal")

            
            df_ing = pd.DataFrame(formula["ingredientes"])
            df_ing.columns = ["Superalimento", "Proporción (%)", "Aporte Costo (S/)"]
            st.dataframe(df_ing, use_container_width=True, hide_index=True)

            st.info(f"**Justificación técnica I+D:** {formula['justificacion_tecnica']}")
        else:
            st.info("👈 Configura los requerimientos a la izquierda y presiona **Generar Formulación con IA**.")


with tab2:
    st.subheader("Telemetría en Tiempo Real — Planta Piloto")
    formula = st.session_state.formula_actual

    if not formula:
        st.warning("⚠️ Primero genera una formulación en la Pestaña 1 para cargar los parámetros objetivo en los sensores.")
    else:
        iot_params = formula["parametros_planta_iot"]
        c1, c2, c3 = st.columns(3)
        c1.metric("Temp. Objetivo (IA)", f"{iot_params['temperatura_objetivo_c']} °C")
        c2.metric("Humedad Máx. Permitida", f"{iot_params['humedad_maxima_pct']} %")
        c3.metric("Tiempo de Proceso", f"{iot_params['tiempo_proceso_min']} min")

        if st.button("📡 Iniciar Simulación de Sensores IoT en Lote Piloto"):
            st.session_state.datos_iot = simular_telemetria_lote(
                iot_params["temperatura_objetivo_c"],
                iot_params["humedad_maxima_pct"]
            )

        if st.session_state.datos_iot is not None:
            df_iot = st.session_state.datos_iot
            st.line_chart(df_iot.set_index("Minuto")[["Temperatura (°C)", "Humedad (%)"]])
            
            alertas = df_iot[df_iot["Estado Sensor"] != "Óptimo"]
            if len(alertas) == 0:
                st.success("✅ Lote piloto validado: Todos los parámetros se mantuvieron dentro del rango óptimo.")
            else:
                st.warning(f"⚠️ Se detectaron {len(alertas)} picos fuera de rango durante la prueba piloto.")
            
            st.dataframe(df_iot, use_container_width=True, hide_index=True)


with tab3:
    st.subheader("Registro Centralizado y Generación Automática de Reportes")
    formula = st.session_state.formula_actual

    if formula:
        col_a, col_b = st.columns(2)
        with col_a:
            estado_lote = st.selectbox("Dictamen de Control de Calidad", ["Aprobado para Producción", "Aprobado con Observaciones"])
            if st.button("🤖 Ejecutar Flujo RPA: Guardar y Archivar Fórmula", use_container_width=True):
                guardar_en_historial(formula, estado_lote)
                st.success("Fórmula almacenada en la base de datos centralizada.")

        with col_b:
            ficha_txt = generar_ficha_tecnica_txt(formula)
            st.download_button(
                label="📄 Descargar Ficha Técnica Automática (.txt)",
                data=ficha_txt,
                file_name=f"Ficha_{formula['nombre_producto'].replace(' ', '_')}.txt",
                mime="text/plain",
                use_container_width=True
            )

    st.divider()
    st.markdown("#### Historial Centralizado de Formulaciones (Base de Datos)")
    historial = cargar_historial()
    if historial:
        df_hist = pd.DataFrame(historial)[["fecha_aprobacion", "producto", "costo_kg_soles", "proteina_100g", "estado_piloto"]]
        df_hist.columns = ["Fecha", "Producto", "Costo/kg (S/)", "Proteína (100g)", "Estado"]
        st.dataframe(df_hist, use_container_width=True, hide_index=True)
    else:
        st.caption("Aún no hay formulaciones archivadas. Genera una fórmula y ejecútala en el flujo RPA.")