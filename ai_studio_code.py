import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import time

# Configuración de página
st.set_page_config(page_title="Turnera Digital - Dirección de Transporte Público MyT Morelos", layout="wide")

# Estilos CSS para simular Turnera de Banco
st.markdown("""
    <style>
    .atendiendo { background-color: #d4edda; color: #155724; padding: 10px; border-radius: 5px; font-weight: bold; }
    .espera { background-color: #fff3cd; color: #856404; padding: 10px; border-radius: 5px; }
    .libre { color: #d1d1d1; font-style: italic; }
    .stButton>button { width: 100%; background-color: #007bff; color: white; }
    </style>
    """, unsafe_allow_html=True)

# --- LÓGICA DE DATOS ---
if 'db' not in st.session_state:
    st.session_state.db = pd.DataFrame(columns=['Folio', 'Nombre', 'Hora', 'Trámite', 'Ventanilla', 'Perito'])

def generar_slots():
    slots = []
    start = datetime.strptime("08:30", "%H:%M")
    end = datetime.strptime("14:30", "%H:%M")
    while start <= end:
        slots.append(start.strftime("%H:%M"))
        start += timedelta(minutes=15)
    return slots

# --- SIDEBAR: GESTIÓN ---
st.sidebar.header("🕹️ Panel de Control")
archivo_subido = st.sidebar.file_uploader("Subir Base de Datos (Excel)", type=["xlsx"])

if archivo_subido:
    df_upload = pd.read_excel(archivo_subido)
    # Aquí podrías normalizar columnas según el PDF
    st.session_state.db = df_upload
    st.sidebar.success("Base de datos cargada")

st.sidebar.divider()
st.sidebar.subheader("🆕 Asignar Nueva Cita")
with st.sidebar.form("nueva_cita"):
    nombre = st.text_input("Nombre del Solicitante")
    tramite = st.selectbox("Tipo de Trámite", ["Refrendo Anual", "Alta", "Baja", "Baja y Alta"])
    ventanilla = st.selectbox("Asignar Ventanilla", [f"Ventanilla {i}" for i in range(1, 8)])
    perito = st.text_input("Perito Responsable")
    hora_cita = st.selectbox("Hora", generar_slots())
    submit = st.form_submit_button("Generar Turno")
    
    if submit:
        nuevo_folio = f"TK-{int(time.time())}"
        nueva_fila = pd.DataFrame([[nuevo_folio, nombre, hora_cita, tramite, ventanilla, perito]], 
                                 columns=['Folio', 'Nombre', 'Hora', 'Trámite', 'Ventanilla', 'Perito'])
        st.session_state.db = pd.concat([st.session_state.db, nueva_fila], ignore_index=True)
        st.success(f"Turno Generado: {nuevo_folio}")

# --- CUERPO PRINCIPAL: PANEL DIGITAL ---
st.title("🏛️ Sistema de Turnos y Citas - Dirección de Transporte Público MyT Morelos")
st.subheader(f"📅 Fecha: {datetime.now().strftime('%d/%m/%Y')} | 🕒 Hora Actual: {datetime.now().strftime('%H:%M')}")

ventanillas = [
    ("V1", "ELVIA MORALES"), ("V2", "JAQUELINE MIRANDA"), 
    ("V3", "MARIANA ENRÍQUEZ"), ("V4", "JUAN ALDANA"),
    ("V5", "ARIADNA URIOSTEGUI"), ("V6", "JAVIER LÓPEZ"), ("V7", "JANET GONZÁLEZ")
]

slots_tiempo = generar_slots()
cols = st.columns(len(ventanillas))

# Dibujar Ventanillas
for i, (v_id, perito_nom) in enumerate(ventanillas):
    with cols[i]:
        st.markdown(f"### {v_id}")
        st.caption(f"👤 {perito_nom}")
        st.divider()
        
        for slot in slots_tiempo:
            # Buscar si hay cita en este slot para esta ventanilla
            # Nota: En una app real, la lógica de búsqueda sería más robusta (regex de hora)
            cita = st.session_state.db[
                (st.session_state.db['Hora'].astype(str).str.contains(slot)) & 
                (st.session_state.db['Ventanilla'].str.contains(v_id if 'Ventanilla' in st.session_state.db.columns else v_id))
            ]
            
            if not cita.empty:
                nombre_cita = cita.iloc[0]['Nombre']
                t_tipo = cita.iloc[0]['Trámite']
                duracion = 30 if "Alta" in t_tipo else 15
                
                # Lógica de Alerta de Tiempo
                hora_dt = datetime.strptime(slot, "%H:%M")
                ahora_dt = datetime.strptime(datetime.now().strftime("%H:%M"), "%H:%M")
                
                if hora_dt <= ahora_dt < (hora_dt + timedelta(minutes=duracion)):
                    st.markdown(f"""<div class='atendiendo'>🔔 {slot}<br>{nombre_cita[:15]}...<br><small>{t_tipo}</small></div>""", unsafe_allow_html=True)
                else:
                    st.markdown(f"""<div class='espera'>⏳ {slot}<br>{nombre_cita[:15]}...</div>""", unsafe_allow_html=True)
            else:
                st.markdown(f"<span class='libre'>{slot} - Disponible</span>", unsafe_allow_html=True)

# --- NOTIFICACIONES ---
st.divider()
if st.button("🔊 Simular Llamada de Turno"):
    st.toast("Llamando al siguiente usuario...", icon="📢")
    # Aquí se podría integrar un motor Text-to-Speech
