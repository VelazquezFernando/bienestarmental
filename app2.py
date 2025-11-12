import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

# ===============================
# CONFIGURACIÓN INICIAL
# ===============================
st.set_page_config(
    page_title="Dashboard Bienestar Mental",
    page_icon="🧘‍♀️",
    layout="wide"
)

# ===============================
# CARGAR DATASET
# ===============================
@st.cache_data
def cargar_datos():
    df = pd.read_csv("datos_paciente.csv", parse_dates=['date'])
    df['date'] = pd.to_datetime(df['date'])
    return df

df = cargar_datos()

# ===============================
# SIDEBAR: SELECCIÓN DE SECCIÓN Y USUARIO
# ===============================
st.sidebar.title("Configuración")

seccion = st.sidebar.radio(
    "Selecciona la sección a visualizar:",
    ["Dashboard", "HU04: Registro diario de emociones",
     "HU05: Resumen semanal del estado de ánimo",
     "HU06: Guía de respiración",
     "HU08: Personalización y ejercicio"]
)

user_type = st.sidebar.selectbox("Tipo de usuario:", ["Paciente", "Psicólogo"])

# ===============================
# SECCIÓN DASHBOARD PRINCIPAL
# ===============================
if seccion == "Dashboard":
    if user_type == "Paciente":
        st.title("🌿 Panel Personal de Bienestar")
        st.write("Monitorea tu salud física y mental basada en los datos recolectados por tu pulsera de actividad.")
    else:
        st.title("👩‍⚕️ Panel del Psicólogo")
        st.write("Visualiza el estado y evolución de tus pacientes mediante datos biométricos y emocionales.")

    # KPIs principales
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("💓 Frecuencia cardiaca promedio", f"{df['heart_rate'].mean():.1f} bpm")
    col2.metric("🕒 Sueño promedio", f"{df['sleep_duration'].mean():.1f} hrs")
    col3.metric("⚡ Nivel de estrés promedio", f"{df['stress_level'].mean():.1f}/100")
    col4.metric("🌈 Índice de bienestar", f"{df['wellbeing_score'].mean():.1f}/100")

    # Gráficos
    st.subheader("📊 Evolución del Bienestar General")
    fig_wellbeing = px.line(df, x="date", y="wellbeing_score", markers=True, title="Tendencia del bienestar general")
    st.plotly_chart(fig_wellbeing, use_container_width=True)

    colA, colB = st.columns(2)
    with colA:
        st.subheader("😴 Calidad del sueño")
        fig_sleep = px.bar(df, x="date", y="sleep_quality", color="sleep_quality", color_continuous_scale="purples")
        st.plotly_chart(fig_sleep, use_container_width=True)
    with colB:
        st.subheader("💢 Nivel de estrés diario")
        fig_stress = px.area(df, x="date", y="stress_level", color_discrete_sequence=["#FF6B6B"])
        st.plotly_chart(fig_stress, use_container_width=True)

    st.subheader("😊 Estado emocional predominante")
    mood_counts = df['mood'].value_counts().reset_index()
    mood_counts.columns = ['mood', 'count']
    fig_mood = px.pie(mood_counts, values='count', names='mood', title='Distribución emocional')
    st.plotly_chart(fig_mood, use_container_width=True)

    if user_type == "Psicólogo":
        st.markdown("---")
        st.subheader("🔍 Análisis y observaciones clínicas")
        alertas = df[df['stress_level'] > 80]
        if not alertas.empty:
            st.warning(f"⚠️ {len(alertas)} días con nivel de estrés alto detectados.")
        else:
            st.success("✅ No se detectaron días con estrés crítico.")
        df_numerico = df.select_dtypes(include=['number'])
        st.dataframe(df_numerico.describe().T.style.highlight_max(axis=0))

# ===============================
# HU04: Registro diario de emociones y ansiedad
# ===============================
elif seccion == "HU04: Registro diario de emociones":
    st.title("📝 HU04 - Registro diario de emociones y ansiedad")
    
    mood_hoy = st.selectbox("¿Cómo te sientes hoy?", ['Feliz', 'Neutro', 'Ansioso', 'Triste'])
    ansiedad_hoy = st.slider("Nivel de ansiedad hoy", 0, 10, 5)
    
    st.write(f"Hoy te sientes: **{mood_hoy}** con ansiedad nivel **{ansiedad_hoy}**")

    # Guardar registro temporal en DataFrame (opcional)
    if st.button("Guardar registro"):
        nuevo_registro = pd.DataFrame({
            'date': [datetime.today().date()],
            'mood': [mood_hoy],
            'stress_level': [ansiedad_hoy*10]
        })
        df = pd.concat([df, nuevo_registro], ignore_index=True)
        st.success("✅ Registro guardado (temporal).")

# ===============================
# HU05: Resumen semanal del estado de ánimo - MEJORADO (Opción 1)
# ===============================
elif seccion == "HU05: Resumen semanal del estado de ánimo":
    st.title("📅 HU05 - Resumen semanal del estado de ánimo")

    # Asegurarse de que 'date' sea datetime
    df['date'] = pd.to_datetime(df['date'])
    df['week'] = df['date'].dt.isocalendar().week

    # 1️⃣ Emociones por semana - conteo
    resumen_semana = df.groupby(['week','mood']).size().reset_index(name='count')

    # Pivotar para gráfico de líneas
    pivot_emociones = resumen_semana.pivot(index='week', columns='mood', values='count').fillna(0)

    st.subheader("📈 Tendencia de emociones por semana")
    fig_line = px.line(pivot_emociones, x=pivot_emociones.index, y=pivot_emociones.columns,
                       markers=True, labels={'value':'Cantidad de días', 'week':'Semana'},
                       title="Cantidad de días por emoción en cada semana")
    st.plotly_chart(fig_line, use_container_width=True)

    # 2️⃣ Promedio de estrés por semana
    stress_semana = df.groupby('week')['stress_level'].mean().reset_index()
    st.subheader("⚡ Promedio de estrés semanal")

    # Columnas dinámicas según cantidad de semanas
    cols = st.columns(len(stress_semana))
    for idx, row in stress_semana.iterrows():
        cols[idx].metric(label=f"Semana {int(row['week'])}", value=f"{row['stress_level']:.1f}/100")

    fig_stress_line = px.line(stress_semana, x='week', y='stress_level', markers=True,
                              title="Evolución promedio de estrés por semana",
                              labels={'stress_level':'Nivel de estrés'})
    st.plotly_chart(fig_stress_line, use_container_width=True)

    # 3️⃣ Emoción dominante por semana
    st.subheader("🏆 Emoción dominante de cada semana")
    dominant_emocion = df.groupby('week')['mood'].agg(lambda x: x.value_counts().idxmax()).reset_index()
    dominant_emocion.columns = ['Semana', 'Emoción dominante']
    st.table(dominant_emocion)

    # 4️⃣ Heatmap opcional: intensidad de emociones por semana
    st.subheader("🌈 Mapa de calor de emociones por semana")
    import plotly.figure_factory as ff
    # Crear matriz: filas=semana, columnas=emociones
    heatmap_data = pivot_emociones.values
    fig_heatmap = ff.create_annotated_heatmap(
        z=heatmap_data,
        x=pivot_emociones.columns.tolist(),
        y=[f"Semana {w}" for w in pivot_emociones.index],
        colorscale='Viridis',
        showscale=True
    )
    st.plotly_chart(fig_heatmap, use_container_width=True)


# ===============================
# HU06: Guía de respiración interactiva (sin sonidos)
# ===============================
elif seccion == "HU06: Guía de respiración":
    import time
    import streamlit as st

    st.title("🌬️ HU06 - Guía de respiración interactiva")

    # ===============================
    # Selección de técnica y repeticiones
    # ===============================
    tecnica = st.selectbox("Selecciona la técnica de respiración:",
                           ["4-7-8", "Box Breathing (4-4-4-4)", "Respiración abdominal (4-4)"])
    repeticiones = st.slider("Número de repeticiones:", min_value=1, max_value=10, value=4)

    # Espacio dinámico para mostrar fase y barra
    fase_placeholder = st.empty()
    barra = st.progress(0)

    # Función para temporizador gráfico
    def temporizador(segundos, fase_texto, color):
        for i in range(1, segundos + 1):
            # Mostrar fase y contador de segundos
            fase_placeholder.markdown(
                f"<h2 style='color:{color}; text-align:center;'>{fase_texto} ({i}/{segundos})</h2>",
                unsafe_allow_html=True
            )
            # Barra de progreso
            barra.progress(i / segundos)
            time.sleep(1)
        barra.progress(0)

    # Definir fases según técnica
    if tecnica == "4-7-8":
        fases = [("Inhala", 4, "green"), ("Mantén", 7, "orange"), ("Exhala", 8, "red")]
    elif tecnica == "Box Breathing (4-4-4-4)":
        fases = [("Inhala", 4, "green"), ("Mantén", 4, "orange"),
                 ("Exhala", 4, "red"), ("Mantén", 4, "blue")]
    elif tecnica == "Respiración abdominal (4-4)":
        fases = [("Inhala", 4, "green"), ("Exhala", 4, "red")]

    # Botón para iniciar sesión
    if st.button("Iniciar sesión de respiración"):
        st.success("✅ Sesión iniciada. Sigue las instrucciones y respira con calma.")

        # Ejecutar las rondas
        for r in range(1, repeticiones + 1):
            st.info(f"🔁 Ronda {r} de {repeticiones}")
            for texto, segundos, color in fases:
                temporizador(segundos, texto, color)

        # Feedback final
        fase_placeholder.markdown(
            "<h2 style='color:purple; text-align:center;'>✅ ¡Sesión completada! Respira profundo y relájate. 🌿</h2>",
            unsafe_allow_html=True
        )
        st.balloons()  # Animación divertida al final

# ===============================
# HU08: Personalización y ejercicios
# ===============================
elif seccion == "HU08: Personalización y ejercicio":
    import streamlit as st
    import pandas as pd
    import plotly.express as px
    import time

    st.title("🏋️ HU08 - Personalización de ejercicios")

    # ===============================
    # Selección de modo de ejercicio
    # ===============================
    modo = st.radio("Selecciona el modo de ejercicio:",
                    ["Recomendación automática", "Elegir manualmente"])

    # ===============================
    # Análisis de datos del paciente
    # ===============================
    # Últimos registros del dataset
    df['date'] = pd.to_datetime(df['date'])
    ultimo_dia = df['date'].max()
    ultimo_dia_data = df[df['date'] == ultimo_dia].iloc[-1]

    stress = ultimo_dia_data['stress_level']
    mood = ultimo_dia_data['mood']
    sleep = ultimo_dia_data['sleep_quality']

    # ===============================
    # Recomendación automática basada en reglas simples
    # ===============================
    if modo == "Recomendación automática":
        if stress > 70 or ultimo_dia_data['heart_rate'] > 90:
            ejercicio = "Guía de respiración intensa (HU06)"
            duracion = 5  # minutos
        elif mood in ["Triste", "Ansioso", "Enojado"]:
            ejercicio = "Visualización positiva + Gratitud"
            duracion = 7
        elif sleep < 50:
            ejercicio = "Relajación guiada antes de dormir"
            duracion = 10
        else:
            ejercicio = "Ejercicio de respiración ligera"
            duracion = 5

        st.subheader("💡 Ejercicio recomendado automáticamente")
        st.write(f"Ejercicio: **{ejercicio}**")
        st.write(f"Duración aproximada: **{duracion} minutos**")
    else:
        # ===============================
        # Selección manual de ejercicios
        # ===============================
        opciones = ["Guía de respiración intensa (HU06)", 
                    "Visualización positiva + Gratitud", 
                    "Relajación guiada antes de dormir",
                    "Ejercicio de respiración ligera"]
        ejercicio = st.selectbox("Elige tu ejercicio:", opciones)
        duracion = st.slider("Duración en minutos:", min_value=3, max_value=15, value=5)

    # ===============================
    # Mostrar métricas previas del paciente
    # ===============================
    st.subheader("📊 Estado actual del paciente")
    col1, col2, col3 = st.columns(3)
    col1.metric("Nivel de estrés", f"{stress}/100")
    col2.metric("Ánimo", mood)
    col3.metric("Calidad de sueño", f"{sleep}/100")

    # ===============================
    # Botón para iniciar ejercicio
    # ===============================
    if st.button("Iniciar ejercicio"):
        st.info(f"Comenzando sesión: {ejercicio} ({duracion} minutos)")
        
        # Barra de progreso simulando duración
        barra = st.progress(0)
        for i in range(duracion * 10):
            barra.progress((i + 1)/(duracion*10))
            time.sleep(0.1)  # cada paso = 6 segundos aprox

        st.success("✅ Sesión completada. ¡Bien hecho!")
        st.balloons()

    # ===============================
    # Gráfico comparativo (opcional)
    # ===============================
    st.subheader("📈 Comparación de métricas antes y después de la sesión (simulada)")
    df_metrica = pd.DataFrame({
        "Métrica": ["Estrés", "Calidad de sueño", "Ánimo"],
        "Antes": [stress, sleep, 0 if mood in ["Triste","Ansioso","Enojado"] else 100],
        "Después": [stress-10 if stress>10 else stress, sleep+5 if sleep<100 else sleep, 100]
    })
    fig = px.bar(df_metrica, x="Métrica", y=["Antes","Después"], barmode="group", 
                 text_auto=True, title="Impacto estimado del ejercicio")
    st.plotly_chart(fig, use_container_width=True)

# ===============================
# PIE DE PÁGINA
# ===============================
st.markdown("---")
st.caption("Desarrollado por Fernando Velazquez Velasco | Proyecto de Bienestar Mental con IA 🧠")
