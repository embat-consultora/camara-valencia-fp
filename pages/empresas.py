import streamlit as st
import pandas as pd
import os
from modules.data_base import get, getEquals, update, upsert,upsertCustome, getCiclosYAreas, updateTutores
from modules.oferta_form import nueva_oferta, nueva_oferta_abierta, abrir_nueva_oferta, acciones_oferta, _si_no, mostrar_info_adicional
from modules.empresa_campos import campos_empresa, campos_responsable, tipo_documento_empresa_input, empresas_para_excel, campos_importacion, ayuda_valores_importacion
from page_utils import apply_page_config
from pathlib import Path
from navigation import make_sidebar
from modules.forms_helper import leer_csv, selector_provincia_localidad
from variables import tipo_documento, empresasTabla, necesidadFP, estados, aniosList,bodyEmailsEmpresa, tutoresTabla,usuariosTabla,localidades
from datetime import datetime
from modules.emailSender import send_email,send_welcome_email
import re
import tempfile
import random

apply_page_config()
make_sidebar()

st.set_page_config(page_title="Empresas", page_icon="🏢")
st.markdown(
    "<h2 style='text-align: center;'>EMPRESAS</h2>",
    unsafe_allow_html=True
)

base_url = st.secrets["urls"]["URL"] 
if "form_registro_key" not in st.session_state:
    st.session_state.form_registro_key = 0
# --- Traer todas las empresas ---
empresas = get(empresasTabla)

COLUMNAS = [
    "CIF","created_at",'nombre', 'direccion', 'localidad', 'telefono', 'email_empresa'
]
df_empresas = pd.DataFrame(empresas) if empresas else pd.DataFrame(columns=COLUMNAS)

df_empresas = df_empresas[df_empresas["CIF"] != "00000000"]
# --- Tabs principales ---
tab1, tab2, tab3 = st.tabs(["🏢 Buscar/Visualizar", "➕ Nueva Empresa", "📨 Formularios & Contacto"])

# -------------------------------------------------------------------
# TAB 1: Buscar y visualizar empresas
# -------------------------------------------------------------------

# obtener la carpeta temporal correcta (Windows, Linux o Mac)

with tab1:
    col1, col2, col3,col4= st.columns([3, 2,2,2])
    with col1:
        search = st.text_input("🔍 Buscar por nombre de empresa", placeholder="Buscar Empresa (presiona enter para aplicar)")
    with col2:
        st.metric("Total Empresas", len(df_empresas))
    with col3:
        tipo = st.radio(
            "Descarga por",
            ["Fecha", "Alfabético"]
        )
    with col4:
        temp_dir = Path(tempfile.gettempdir())
        temp_path = temp_dir / f"empresas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

        if tipo == "Fecha":
            df_empresas.sort_values(by="created_at", ascending=False, inplace=True)
        else: 
            df_empresas.sort_values(by="nombre", ascending=True, inplace=True)
        empresas_para_excel(df_empresas).to_excel(temp_path, index=False)
        with open(temp_path, "rb") as f:
            st.download_button(
                label="⬇️ Descargar empresas (.xlsx)",
                data=f,
                file_name=temp_path.name,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
    if search:
        df_empresas = df_empresas[df_empresas["nombre"].str.contains(search, case=False, na=False)]

    df_empresas["created_at"] = pd.to_datetime(df_empresas["created_at"], errors="coerce")
    df_empresas = df_empresas.sort_values("created_at", ascending=False)
    df_empresas["created_at_fmt"] = df_empresas["created_at"].dt.strftime("%d/%m/%Y")
    cols_map = {
        "created_at_fmt":"Creada",
        "CIF": "CIF",
        "nombre": "Nombre",
        "tipo_empresa": "Tipo",
        "sectorEmpresa": "Sector",
        "direccion": "Dirección fiscal o social",
        "localidad": "Localidad",
        "telefono": "Teléfono",
        "email_empresa": "Email"
    }
    # reindex: older rows (or a DB without the new columns) show them empty instead of failing
    df_view = df_empresas.reindex(columns=list(cols_map.keys())).rename(columns=cols_map)

    # --- HIGHLIGHT A LA FILA MÁS RECIENTE ---
    ultima_fecha = df_empresas["created_at"].max().date()

    def highlight_last_row(row):
        if pd.to_datetime(row["Creada"]).date() == ultima_fecha:
            return ["background-color: #fff3b0"] * len(row)  # amarillo suave
        return [""] * len(row)

    df_styled = df_view.style.apply(highlight_last_row, axis=1)

    st.dataframe(
        df_styled,
        hide_index=True,
        width='stretch'
    )

    if not df_empresas.empty:
        empresa_options = {row["nombre"]: row["id"] for _, row in df_empresas.iterrows()}
        col1, col2 = st.columns([2, 4])
        with col1:
            selected_name = st.selectbox("Seleccionar empresa", list(empresa_options.keys()))
        empresa_id = empresa_options[selected_name]
        empresa = df_empresas[df_empresas["id"] == empresa_id].iloc[0].to_dict()
        tabEditar, tabOfertas, tabTutoresEmp = st.tabs(["✏️ Editar Empresa", "📄 Formaciones Presentadas", "👤 Tutores"])
        tutores_empresa = getEquals(tutoresTabla, {"cif_empresa": empresa["CIF"]}) or []
        with tabEditar:
            st.subheader(f"Editar Empresa: {empresa.get('nombre', '')}")
            new_nombre = st.text_input("Nombre", empresa.get("nombre", ""))
            new_direccion = st.text_input("Dirección fiscal o social", empresa.get("direccion", ""))
            new_provincia, new_localidad = selector_provincia_localidad(
                f"emp_{empresa_id}", empresa.get("provincia"), empresa.get("localidad"),
            )
            col_tipo, col_doc = st.columns([1, 2])
            with col_tipo:
                tipo_doc = tipo_documento_empresa_input(f"emp_{empresa_id}", empresa)
            with col_doc:
                new_cif = st.text_input("Documento", empresa.get("CIF", ""), disabled=True)
            new_telefono = st.text_input("Teléfono", empresa.get("telefono", ""))
            new_email = st.text_input("Email", empresa.get("email_empresa", ""))
            datos_empresa = campos_empresa(f"emp_{empresa_id}", empresa)
            datos_responsable = campos_responsable(f"emp_{empresa_id}", empresa)

            if st.button("💾 Actualizar empresa"):
                update(
                    empresasTabla,
                    {
                        "nombre": new_nombre,
                        "direccion": new_direccion,
                        "provincia": new_provincia,
                        "localidad": new_localidad,
                        "CIF": new_cif,
                        "telefono": new_telefono,
                        "email_empresa": new_email,
                        "tipo_documento": tipo_doc,
                        **datos_empresa,
                        **datos_responsable,
                    },{
                    "id":empresa_id
                    }

                )
                new_pass = f"{new_cif}{random.randint(10, 99)}"
                usuario, usuario_creado  = upsertCustome(usuariosTabla, {
                    "email": new_cif.strip(),
                    "password": new_pass,
                    "rol": "empresa",
                }, keys=["email"], return_created=True)
                if usuario_creado and new_cif:
                    send_welcome_email(new_email, new_cif.strip(),new_pass, new_nombre)
                st.toast("Empresa actualizado correctamente", icon="✅")             
                st.rerun()

        # --- Mostrar FP asociadas ---
        with tabOfertas:
            anioFiltro = aniosList[st.session_state.get("index_academic", 0)]
            fps = getEquals(necesidadFP, {"empresa": empresa["CIF"], "anio": anioFiltro})
            ciclos_lista, areas_map = getCiclosYAreas()
            st.subheader(f"Formaciones Presentadas - {empresa['nombre']} - Curso Académico: {anioFiltro}")

            if not nueva_oferta_abierta(empresa["CIF"]):
                if st.button("➕ Agregar oferta", type="primary", key=f"btn_agregar_oferta_{empresa_id}"):
                    abrir_nueva_oferta(empresa["CIF"])
                    st.rerun()
            else:
                nueva_oferta(empresa, ciclos_lista, areas_map, tutores_empresa, anioFiltro)

            if fps:
                for i, fp in enumerate(fps, start=1):
                    estado_actual = fp.get("estado") or estados[4]
                    bg_color = "🟢" if estado_actual == estados[4] else "🔴"

                    with st.expander(
                        f"Formación #{i} | Fecha: {pd.to_datetime(fp.get('created_at')).strftime('%d/%m/%Y')}",
                        expanded=False
                    ):
                        ciclos = fp.get("ciclos_formativos")
                        puestos = fp.get("puestos")

                        if ciclos:
                            st.write("🎓 Ciclos formativos y cantidad de alumnos:")
                            data = [
                                {"Ciclo": ciclo, "Alumnos": valores["alumnos"], "Disponibles": valores["disponibles"]}
                                for ciclo, valores in ciclos.items()]
                            df_ciclos = pd.DataFrame(data, columns=["Ciclo",  "Alumnos", "Disponibles"])
                            st.dataframe(df_ciclos, hide_index=True, width='stretch')

                        if puestos:
                            st.write("🧩 Puestos por ciclo formativo:")
                            for ciclo, lista_puestos in puestos.items():
                                cantidad_alumnos = None
                                if ciclos and ciclo in ciclos:
                                    cantidad_alumnos = ciclos[ciclo]["alumnos"]

                                with st.expander(f"{ciclo} ({cantidad_alumnos if cantidad_alumnos else 'Sin datos'} alumnos)"):
                                    if lista_puestos:
                                        for p in lista_puestos:
                                            st.write(f"- Área: {p['area']} — Proyecto: {p['proyecto']}")
                                    else:
                                        st.markdown("_Sin áreas o proyectos registrados_")


                        proyectos = fp.get("proyectos")
                        requisitos = fp.get("requisitos")
                        if proyectos:
                            st.markdown(f"**Proyectos:** {proyectos}")
                        if requisitos:
                            st.markdown(f"**Requisitos:** {requisitos}")

                        st.write(f"**Contrato:** {_si_no(fp.get('contrato'))}")
                        st.write(f"**Vehículo:** {_si_no(fp.get('vehiculo'))}")
                        mostrar_info_adicional(fp)

                        st.divider()
                        acciones_oferta(fp, i, areas_map, tutores_empresa)


            else:
                st.warning("No hay formaciones registradas para esta empresa y curso académico.")
                st.divider()    
                st.write("No hay formaciones registradas para esta empresa. Elige el curso académico en el selector y envia el link a la empresa")
                col1, col2 = st.columns([1, 2], vertical_alignment="bottom")
                with col1:
                        st.selectbox(
                            "Seleccione curso académico", 
                            options=aniosList[1:], 
                            key="selector_curso_ac_doc"
                        )
                
                st.write(f"Link del formulario:  {st.secrets["urls"]["FORM_EMPRESA"] }?curso_academico={st.session_state['selector_curso_ac_doc']}")

        # --- Tutores de la empresa (same table as the Tutores tab in Mi Empresa) ---
        with tabTutoresEmp:
            st.subheader(f"Tutores - {empresa['nombre']}")
            st.caption('Agrega, modifica o elimina tutores usando la tabla: posiciona el ratón sobre la tabla y podrás ver las opciones. Luego presiona "Actualizar Tutores".')
            if tutores_empresa:
                df_tutores = pd.DataFrame(tutores_empresa)
                if "tipo_documento" not in df_tutores.columns:
                    df_tutores["tipo_documento"] = None
            else:
                df_tutores = pd.DataFrame(columns=["id", "created_at", "nombre", "email", "tipo_documento", "nif", "cif_empresa", "telefono"])
            key_editor = f"editor_tutores_{empresa_id}"
            # Inside a form: edits don't rerun the page until "Actualizar Tutores" is pressed
            with st.form(f"form_tutores_{empresa_id}", border=False):
                st.data_editor(
                    df_tutores,
                    column_config={
                        "id": None,
                        "created_at": None,
                        "nombre": "Nombre",
                        "email": "Email",
                        "telefono": "Teléfono",
                        "oferta": None,
                        "tipo_documento": st.column_config.SelectboxColumn(
                            "Tipo documento", options=tipo_documento
                        ),
                        "nif": "Nº documento",
                        "cif_empresa": None,
                    },
                    num_rows="dynamic",
                    key=key_editor,
                    width='stretch',
                )
                guardar_tutores = st.form_submit_button("Actualizar Tutores")
            if guardar_tutores:
                cambios = st.session_state[key_editor]
                if cambios["edited_rows"] or cambios["added_rows"] or cambios["deleted_rows"]:
                    for row in cambios["added_rows"]:
                        nombre = (row.get("nombre") or "Sin Nombre").strip()
                        email = (row.get("email") or "").strip()
                        if not email or "@" not in email:
                            st.error(f"Email inválido para {nombre}, corrobore que no tiene filas vacías; si las tiene, elimínelas.")
                            st.stop()
                    with st.spinner("⏳ Procesando tutores, por favor espera..."):
                        try:
                            updateTutores(cambios, df_tutores, cif=empresa["CIF"])
                            st.toast("Tutores guardados", icon="✅")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {e}")


# -------------------------------------------------------------------
# TAB 2: Crear nueva empresa
# -------------------------------------------------------------------

with tab2:
    tabNuevo, tabBulk = st.tabs(["Nueva Empresa", "Carga Masiva (.csv)"])
    with tabNuevo:
        st.subheader("➕ Nueva Empresa")
        # A bordered box instead of st.form: inside a form the town list wouldn't follow the
        # province until submit. Keys end in form_registro_key so every field clears after
        # creating a company, like the form did.
        fk = st.session_state.form_registro_key
        with st.container(border=True):
            nombre_empresa = st.text_input("Nombre de la empresa", key=f"nueva_emp_nombre_{fk}")
            direccion = st.text_input("Dirección fiscal o social", key=f"nueva_emp_direccion_{fk}")
            cp = st.text_input("Código Postal", key=f"nueva_emp_cp_{fk}")
            provincia, localidad = selector_provincia_localidad(f"nueva_empresa_{fk}")
            col_tipo, col_doc = st.columns([1, 2])
            with col_tipo:
                tipo_doc = tipo_documento_empresa_input(f"nueva_emp_{fk}")
            with col_doc:
                cif = st.text_input("Documento *", key=f"nueva_emp_cif_{fk}")
            datos_empresa = campos_empresa(f"nueva_emp_{fk}")
            nombre_contacto = st.text_input("Nombre de la persona que rellena el formulario", key=f"nueva_emp_contacto_{fk}")
            telefono_contacto = st.text_input("Teléfono de contacto", key=f"nueva_emp_telefono_{fk}")
            email_contacto = st.text_input("Email de contacto", key=f"nueva_emp_email_{fk}")
            datos_responsable = campos_responsable(f"nueva_emp_{fk}")
            horario = st.text_input("Horario Empresa", key=f"nueva_emp_horario_{fk}")
            pagina_web = st.text_input("Página web", key=f"nueva_emp_web_{fk}")
            submitted = st.button("Crear Empresa", key=f"nueva_emp_crear_{fk}")
            if submitted:
                if not cif or cif.strip() == "":
                    st.warning("⚠️ El documento de la empresa es obligatorio")
                else:
                    try:
                        upsert(
                            empresasTabla,
                            {
                                "nombre": nombre_empresa,
                                "direccion": direccion,
                                "provincia": provincia,
                                "localidad": localidad,
                                "codigo_postal": cp,
                                "CIF": cif.strip(),
                                "telefono": telefono_contacto,
                                "email_empresa": email_contacto,
                                "nombre_rellena": nombre_contacto,
                                "tipo_documento": tipo_doc,
                                **datos_empresa,
                                **datos_responsable,
                                "horario": horario,
                                "pagina_web": pagina_web,
                            },
                            keys=["CIF"],
                        )
                        new_pass = f"{cif}{random.randint(10, 99)}"
                        usuario, usuario_creado  = upsertCustome(usuariosTabla, {
                            "email": cif.strip(),
                            "password": new_pass,
                            "rol": "empresa",
                        }, keys=["email"], return_created=True)
                        if usuario_creado and cif:
                            send_welcome_email(email_contacto, cif.strip(),new_pass, nombre_empresa)
                        st.success("✅ Se ha enviado un correo a la empresa con las credenciales")
                        st.success("✅ Empresa creada correctamente")
                        st.session_state.form_registro_key += 1
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error al crear la empresa: {e}")






    with tabBulk:
        st.write("📥 Cargar Empresa desde CSV")
        # 1. Excel de muestra
        sample_df = pd.DataFrame({
            "CIF": [""],# obligatorio
            "tipo_documento": [""],
            "nombre": [""],
            "tipo_empresa": [""],
            "dependiente_gva": [""],
            "sector": [""],
            "actividad_principal": [""],
            "direccion": [""],
            "codigo_postal": [""],
            "localidad": [""],
            "provincia": [""],
            "email_empresa": [""],
            "telefono": [""],
            "pagina_web": [""],
            "responsable_legal": [""],
            "apellidos_responsable_legal": [""],
            "tipo_documento_responsable_legal": [""],
            "nif_responsable_legal": [""],
            "tutor": [""],
            "tutor_email": [""],
            "tipo_documento_tutor": [""],
            "nif_tutor":[""]
        })
        sample_csv_path = Path(tempfile.gettempdir()) / "empresa_muestra.csv"
        sample_df.to_csv(sample_csv_path, index=False, encoding="utf-8")

        with open(sample_csv_path, "rb") as f:
            st.download_button(
                label="⬇️ Descargar CSV de ejemplo",
                data=f,
                file_name="empresa_muestra.csv",
                mime="text/csv"
            )

        st.info("Sube un archivo CSV. Solo el CIF es obligatorio. El resto de las columnas son opcionales. Intenta que ninguna fila quede vacia")
        ayuda_valores_importacion()

        # 2. File uploader
        uploaded_csv = st.file_uploader(
            "Subir archivo CSV (.csv)",
            type=["csv"],
            key="upload_csv_empresa"
        )
        st.html(
            """
            <style>

            [data-testid='stFileUploader'] [data-testid='stFileUploaderDropzoneInstructions'] > div > span {
            display: none;
            }

            [data-testid='stFileUploader'] [data-testid='stFileUploaderDropzoneInstructions'] > div::before {
            content: 'Arrastre aquí los archivos';
            }

            [data-testid='stFileUploader'] [data-testid='stBaseButton-secondary'] {
            text-indent: -9999px;
            line-height: 0;
            }
            [data-testid='stFileUploader'] [data-testid='stBaseButton-secondary']::after {
            line-height: initial;
            content: "Buscar";
            text-indent: 0;
            }

            [data-testid='stFileUploader'] [data-testid='stFileDropzoneInstructions'] {
            text-indent: -9999px;
            line-height: 0;
            }
            [data-testid='stFileUploader'] [data-testid='stFileDropzoneInstructions']::after {
            line-height: initial;
            content: "Límite 1MB por archivo";
            text-indent: 0;
            }

            </style>
            """
        )
        if uploaded_csv:
            try:
                # Leer TODO como string siempre → adiós floats y NaNs
                df_csv = leer_csv(uploaded_csv, sample_df.columns)

                st.write("📄 **Vista previa del archivo cargado:**")
                st.dataframe(df_csv.head(),width='stretch')

                # Validar presencia de columna DNI
                if "CIF" not in df_csv.columns:
                    st.error("❌ El archivo debe incluir la columna 'CIF'.")
                    st.stop()
                with st.spinner(f"Procesando Empresas."):
                    if st.button("🚀 Subir empresas desde CSV"):
                        creados = 0
                        errores = []

                        # Iterar filas
                        for _, row in df_csv.iterrows():

                            # 1️⃣ Saltar fila completamente vacía
                            if not any(str(v).strip() for v in row.values):
                                continue

                            # 2️⃣ Normalizar DNI
                            cif_raw = row.get("CIF", "").strip()
                            cif = re.sub(r"\.0+$", "", cif_raw)  # eliminar .0 si CSV viene de Excel
                            cif = cif.strip()

                            if not cif:
                                errores.append("Fila sin CIF — omitida.")
                                continue

                            # 3️⃣ Construir payload limpio
                            data = {
                                "CIF": cif,
                                "nombre": row.get("nombre", "").strip(),
                                "direccion": row.get("direccion", "").strip(),
                                "codigo_postal": row.get("codigo_postal", "").strip(),
                                "email_empresa": row.get("email_empresa", "").strip(),
                                "localidad": row.get("localidad", "").strip(),
                                "telefono": row.get("telefono", "").strip(),
                            }
                            # Province and the new fields: only when filled in, so re-importing
                            # a company doesn't wipe what was saved before
                            if row.get("provincia", "").strip():
                                data["provincia"] = row.get("provincia", "").strip()
                            campos_nuevos, tipo_doc_tutor, avisos = campos_importacion(row)
                            data |= campos_nuevos
                            errores += [f"CIF {cif}: {a} — se importó sin ese dato." for a in avisos]

                            data_tutor = {
                                "nombre": row.get("tutor", "").strip(),
                                "email": row.get("tutor_email", "").strip(),
                                "nif":row.get("nif_tutor", "").strip(),
                                "cif_empresa": cif,
                            }
                            if tipo_doc_tutor:
                                data_tutor["tipo_documento"] = tipo_doc_tutor
                            # 4️⃣ Insert/update
                            try:
                                upsert(empresasTabla, data, keys=["CIF"])
                                new_pass = f"{data.get("CIF")}{random.randint(10, 99)}"
                                usuario, usuario_creado = upsertCustome(usuariosTabla, {
                                            "email": data.get("CIF"),
                                            "password": new_pass,
                                            "rol": "empresa",
                                        }, keys=["email"], return_created=True)
                                if usuario_creado and data.get("CIF"):
                                    send_welcome_email(data.get("email_empresa"), data.get("CIF"),new_pass, data.get("nombre"))
                                if data_tutor.get("nombre") and data_tutor.get("email"):
                                    upsertCustome(tutoresTabla, data_tutor, keys=["email"])
                                    new_passT = f"{data_tutor.get("nif")}{random.randint(10, 99)}"
                                    usuarioT, usuario_creadoT =  upsertCustome(usuariosTabla, {
                                    "email": data_tutor.get("email"),
                                    "password": new_passT if data_tutor.get("nif") else "123456",
                                    "rol": "tutor",}, keys=["email"], return_created=True)
                                    if usuario_creadoT and data_tutor.get("nif"):
                                        send_welcome_email(data_tutor.get("email"), data_tutor.get("email"), new_passT, data_tutor.get("nombre"))
                                creados += 1
                            except Exception as e:
                                errores.append(f"CIF {cif}: {e}")

                        # Resultado del proceso
                        st.success(f"🎉 {creados} empresas creadas o actualizadas correctamente.")

                        if errores:
                            st.warning("⚠️ Errores encontrados:")
                            for err in errores:
                                st.write("- " + err)

                        #st.rerun()

            except Exception as e:
                st.error(f"❌ Error leyendo el CSV: {e}")
 

# -------------------------------------------------------------------
# TAB 3: Formularios & Contacto
# -------------------------------------------------------------------
can_send = True
with tab3:
    if "emailsList" not in st.session_state:
        st.session_state.emailsList = []
    st.write("🎓 Contactar Empresas")
    
    df_clean = df_empresas.dropna(subset=["nombre", "email_empresa"]).drop_duplicates()
    emailsEmpresasClean =df_clean["email_empresa"].dropna().unique().tolist()
    nombreEmpresasClean =df_clean["nombre"].dropna().unique().tolist()
    col1, col2 = st.columns([3, 2])
    with col2:
        checked = st.checkbox("Seleccionar todos", value=False, key="select_all_empresas")
    with col1:
        empresas_seleccionadas = st.multiselect(
            "Selecciona empresas", placeholder="Selecciona un valor",
            options=nombreEmpresasClean,disabled=st.session_state.select_all_empresas
        )
    emails_manual_empresas = st.text_area(
        "Agregar emails manualmente (separados por coma)",
        placeholder="ejemplo1@mail.com, ejemplo2@mail.com",
        key="emails_manual_empresas"
    )
    EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
    valid_emails = []
    invalid_emails = []
    if emails_manual_empresas.strip():
        raw_list = [e.strip() for e in emails_manual_empresas.split(",") if e.strip()]
        for e in raw_list:
            if EMAIL_REGEX.match(e):
                valid_emails.append(e.lower())
            else:
                invalid_emails.append(e)

        valid_emails = list(dict.fromkeys(valid_emails))

        if invalid_emails:
            can_send = False
            st.warning(f"Puede que falte alguna coma o que tengas correos inválidos: {', '.join(invalid_emails)}")
    
    if checked:
        allEmails = emailsEmpresasClean.copy()
        emails_de_seleccion = list(set(allEmails))
    else:
        emails_de_seleccion = list(set(df_clean[df_clean["nombre"].isin(empresas_seleccionadas)]["email_empresa"].unique().tolist()))

    final_list = list(set(emails_de_seleccion + valid_emails))
    st.session_state.emailsList = final_list
    
    st.write("**Destinatarios seleccionados:**")
    for e in st.session_state.emailsList:
        st.markdown(f"- {e}")

    subject_al = st.text_input("Asunto del email", value="Formaciones", key="subj_al")
    def actualizar_body_empresa():
        curso = st.session_state["selector_curso_ac_doc_e"]
        st.session_state["body_al"] = bodyEmailsEmpresa.replace(
            "{{form_link}}", 
            f"{st.secrets["urls"]["FORM_EMPRESA"] }?curso_academico={curso}"
        )


    st.selectbox(
        "Seleccione curso académico", 
        options=aniosList[1:], 
        key="selector_curso_ac_doc_e",
        on_change=actualizar_body_empresa
    )

    # Si es la primera carga y "body_al" no existe aún, inicialízalo
    if "body_al" not in st.session_state:
        actualizar_body_empresa()

    body_al = st.text_area(
        "Cuerpo del email",
        height=200,
        key="body_al"
    )


    email_sender = st.secrets['email']['gmail']
    email_password = st.secrets['email']['password']
    adjuntos = st.file_uploader(
        "Adjuntar archivos", 
        accept_multiple_files=True, 
        key="adjuntos_empresas"
    )
    if st.button("📨 Enviar Correo a Empresas", disabled=not can_send):
        try:
            if send_email(email_sender, email_password, final_list, subject_al, body_al,adjuntos):
                fecha_envio = datetime.now().isoformat()

                for email in final_list:
                    empresa = df_empresas[df_empresas["email_empresa"] == email]

                st.success("Emails enviados correctamente! 🚀")
        except Exception as e:
            st.error(f"Falló el envío de mail: {e}")

