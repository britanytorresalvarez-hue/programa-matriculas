from datetime import date
import streamlit as st
from pymongo import MongoClient

# Configuración de la página
st.set_page_config(
    page_title="Sistema de Matrículas - CTP Rosario de Naranjo",
    page_icon="📚",
    layout="wide",
)

# Conexión a MongoDB Atlas (usando st.cache_resource para optimizar la conexión)


@st.cache_resource
def init_connection():
  uri = "mongodb+srv://danaumanzor611_db_user:YEmEvxBluvWXVdS1@cluster0.maomwv2.mongodb.net/?retryWrites=true&w=majority"
  cliente = MongoClient(uri, tls=True, tlsAllowInvalidCertificates=True)
  return cliente


cliente = init_connection()
db = cliente["matriculas_2026"]
col = db["estudiantes"]

# Título principal
st.title("🎓 Sistema de Matrículas - CTP Rosario de Naranjo")

# Menú lateral de navegación
menu = st.sidebar.selectbox(
    "Navegación",
    [
        "Inicio",
        "Registrar Matrícula",
        "Ver Estudiantes",
        "Buscar Registro",
        "Estadísticas",
    ],
)

# ----------------- 1. INICIO -----------------
if menu == "Inicio":
  st.subheader("¡Bienvenido al sistema de matrículas!")
  st.write(
      "Utiliza el menú de la izquierda para navegar entre las opciones de"
      " registro, consulta y estadísticas de los estudiantes."
  )

# ----------------- 2. REGISTRAR MATRÍCULA -----------------
elif menu == "Registrar Matrícula":
  st.subheader("Formulario de Nueva Matrícula")

  with st.form("form_matricula"):
    nombre = st.text_input("Nombre completo *")
    cedula = st.text_input("Cédula *")
    especialidad = st.selectbox(
        "Especialidad *",
        [
            "Informática",
            "Contabilidad",
            "Secretariado",
            "Electrónica",
            "Agroindustria",
        ],
    )
    nivel = st.selectbox("Nivel *", ["Décimo", "Undécimo", "Duodécimo"])
    correo = st.text_input("Correo electrónico *")

    submit_button = st.form_submit_button(label="Guardar Matrícula")

    if submit_button:
      if not all([nombre, cedula, especialidad, nivel, correo]):
        st.warning("Por favor, complete todos los campos obligatorios.")
      elif col.find_one({"cedula": cedula}):
        st.error("Error: Esta cédula ya se encuentra registrada.")
      else:
        col.insert_one({
            "nombre": nombre,
            "cedula": cedula,
            "especialidad": especialidad,
            "nivel": nivel,
            "correo": correo,
            "activo": True,
            "fecha_reg": str(date.today()),
        })
        st.success(f"¡Estudiante {nombre} registrado exitosamente!")

# ----------------- 3. VER ESTUDIANTES -----------------
elif menu == "Ver Estudiantes":
  st.subheader("Lista de Estudiantes Matriculados")
  estudiantes = list(
      col.find({}, {"_id": 0})
  )  # Ocultamos el _id de mongo para mostrarlo prolijo

  if estudiantes:
    st.dataframe(estudiantes, use_container_width=True)
  else:
    st.info("No hay estudiantes registrados todavía.")

# ----------------- 4. BUSCAR REGISTRO -----------------
elif menu == "Buscar Registro":
  st.subheader("Buscador de Estudiantes por Nombre")
  busqueda = st.text_input("Escribe el nombre a buscar:")

  if busqueda:
    resultados = list(
        col.find(
            {"nombre": {"$regex": busqueda, "$options": "i"}}, {"_id": 0}
        )
    )
    if resultados:
      st.dataframe(resultados, use_container_width=True)
    else:
      st.warning("No se encontraron coincidencias.")

# ----------------- 5. ESTADÍSTICAS -----------------
elif menu == "Estadísticas":
  st.subheader("Métricas del Sistema")
  total = col.count_documents({})
  st.metric(label="Total de Matrículas Procesadas", value=total)

  st.write("### Distribución por Especialidad")
  res = list(
      col.aggregate([{"$group": {"_id": "$especialidad", "total": {"$sum": 1}}}])
  )
  for r in res:
    st.write(f"- **{r['_id']}**: {r['total']} estudiantes")
