import streamlit as st
from supabase import create_client, Client
from dotenv import load_dotenv
import pandas as pd
import uuid
import random
from datetime import datetime, timedelta
from variables import (
    practicaTabla,
    alumnosTabla,
    alumnoEstadosTabla,
    estadosAlumno,
    necesidadFP,
    feedbackFormsTabla,
    feedbackResponseTabla,
    forms,formsTutorEmpresa,empresasTabla, practicaTabla, alumnosTabla,
    gestoresTabla,
    usuariosTabla,
    tutoresTabla,
    tutoresCentroTabla,
    practicaCanceladaTabla,
    ciclosFormativosTablas,
    estados
)
load_dotenv()

url = st.secrets["supabase"]["SUPABASE_URL"]
key = st.secrets["supabase"]["SUPABASE_KEY"]
env = st.secrets["supabase"]["SUPABASE_ENV"]

supabase: Client = create_client(url, key)

# --- FUNCIÓN DE ACTUALIZACIÓN ---
def update_database(table_name, df_changes, pk_col="id"):
    """Procesa los cambios del data_editor y los sube a Supabase"""
    # Filas editadas
    for index, row in df_changes["edited_rows"].items():
        # Obtenemos el ID real desde el dataframe original usando el índice
        real_id = st.session_state[f"original_{table_name}"].iloc[index][pk_col]
        supabase.table(table_name).update(row).eq(pk_col, real_id).execute()
    
    # Filas eliminadas
    for index in df_changes["deleted_rows"]:
        real_id = st.session_state[f"original_{table_name}"].iloc[index][pk_col]
        supabase.table(table_name).delete().eq(pk_col, real_id).execute()

    # Filas añadidas
    if df_changes["added_rows"]:
        supabase.table(table_name).insert(df_changes["added_rows"]).execute()

def update_oferta_complex(oferta_id, df_editado, gestores_activos):    
    # 1. Obtenemos los valores de las columnas de gestores para esa fila
    # Nota: df_editado es la fila específica que se cambió
    nuevo_seguimiento = {}
    for g in gestores_activos:
        valor = df_editado.get(f"Prop. {g}", "")
        if valor: # Solo guardamos si hay texto
            nuevo_seguimiento[g] = valor
            
    # 2. Actualizamos en Supabase
    res = supabase.table(necesidadFP).update({
        "seguimiento_gestores": nuevo_seguimiento
        # Puedes añadir aquí otros campos como 'requisitos' o 'tutor'
    }).eq("id", oferta_id).execute()
    
    return res
def get_alumnos_con_practicas_consolidado(anio, curso):
    ciclos_db = supabase.table(ciclosFormativosTablas).select("nombre, abreviatura").execute()
    mapa_ciclos = {c["nombre"]: c["abreviatura"] for c in ciclos_db.data}
    q = supabase.table(alumnosTabla).select("""
            *,
            practicas_fp!left(
                id,
                alumno,
                status,
                area,
                proyecto,
                tutor_centro,
                tutor,
                gestor,
                anio,
                oferta, 
                curso,
                direccion,
                localidad,
                empresas(CIF, nombre, telefono, email_empresa)
            )
        """).eq("estado", estadosAlumno[0]).eq("anio", anio)

    if curso and curso.strip().lower() != "seleccionar":
        q = q.eq("curso", curso)
    sinEmpresa = (q.execute())
    draft = (
        supabase.table(alumnosTabla)
        .select("""
            *,
            practicas_fp!inner(
                id,
                alumno,
                status,
                area,
                tutor_centro,
                tutor,
                proyecto,
                gestor,
                anio,
                curso,
                direccion,
                localidad,
                empresas(CIF, nombre, telefono, email_empresa)
            )
            """)
        .eq("practicas_fp.status", estados[5])
        .eq("practicas_fp.anio", anio)
        .execute()
    )


    ids = set()
    final = []
    for item in sinEmpresa.data + draft.data:
        if item["id"] not in ids:
            ids.add(item["id"])
            final.append(item)

    # if not final:
    #     return pd.DataFrame()
    
    rows = []
    for item in final:
        practicas = item.get("practicas_fp", [])
        practica = practicas[0] if practicas else {}
        empresa = practica.get("empresas", {}) if practica else None
        nombre_ciclo = item.get("ciclo_formativo")
        abreviatura = mapa_ciclos.get(nombre_ciclo) if nombre_ciclo else None
        row = {
            **item,
            "abreviatura": abreviatura,
            "practica_id": practica.get("id") if practica else None,
            "id_empresa": empresa.get("CIF") if isinstance(empresa, dict) else "⚠️ SIN ASIGNAR",
            "nombre_empresa": empresa.get("nombre") if isinstance(empresa, dict) else "⚠️ SIN ASIGNAR",
            "email_empresa": empresa.get("email_empresa") if isinstance(empresa, dict) else None,
            "telefono_empresa": empresa.get("telefono") if isinstance(empresa, dict) else None,
            "area": practica.get("area") if practica else None,
            "tutor_centro": practica.get("tutor_centro") if practica else None,
            "tutor": practica.get("tutor") if practica else None,
            "gestor": practica.get("gestor") if practica else None,
            "anio_alumno": item.get("anio"),    # Año nativo de la tabla Alumnos
            "curso_alumno": item.get("curso"),  # Curso nativo de la tabla Alumnos
            "anio_practica": practica.get("anio") if practica else None,    # Año de la práctica
            "curso_practica": practica.get("curso") if practica else None,
            "oferta": practica.get("oferta") if practica else None,
            "puesto": practica.get("proyecto") if practica else None,
            "direccion_empresa": practica.get("direccion") if practica else None,
            "localidad_empresa": practica.get("localidad") if practica else None,
        }

        if "practicas_fp" in row: 
            del row["practicas_fp"]  
        rows.append(row)
    

        if not rows:
            return pd.DataFrame()
    return pd.DataFrame(rows)

def getGestore():
    gestores = supabase.table(gestoresTabla).select("*").order("nombre").execute()
    return pd.DataFrame(gestores.data)

def getGestores():
    gestores = supabase.table(gestoresTabla).select("id, email, nombre, ciclo").order("nombre").execute()

    df_gestores = pd.DataFrame(gestores.data)
    
    if df_gestores.empty:
        return pd.DataFrame(columns=["id","nombre","email","ciclo"])
    else:
        df_final = pd.DataFrame(df_gestores)
        return df_final

def getTutoresEmpresa():
    tutores = supabase.table(tutoresTabla).select("id, email, nombre,telefono, empresas(nombre)").execute()
    return tutores
def getTutores():
    tutores = supabase.table(tutoresCentroTabla).select("id, email, nombre,telefono").order("nombre").execute()
    
    df_tutores = pd.DataFrame(tutores.data)
    if df_tutores.empty:
        return pd.DataFrame(columns=["id","nombre","email","telefono"])
    else:
        df_final = pd.DataFrame(df_tutores)
        return df_final
def getEmpresasYOfertas():
    res = (
        supabase.table(empresasTabla)
        .select("*, oferta_fp(id, ciclos_formativos,puestos,anio, tutor, direccion_empresa,localidad_empresa)")
        .order("nombre")
        .execute()
    )
    res_tutores = supabase.table(tutoresTabla).select("id, nombre").execute()
    mapeo_tutores = {t['id']:t['nombre'] for t in res_tutores.data}
    for empresa in res.data:
        if "oferta_fp" in empresa and empresa["oferta_fp"]:
            for oferta in empresa["oferta_fp"]:
                id_tutor = oferta.get("tutor")
                oferta["tutor_nombre"] = mapeo_tutores.get(id_tutor, "Sin asignar")
    return res.data

def updateTutores(cambios, df_original, cif=None):
    from modules.emailSender import send_welcome_email
    for new_row in cambios["added_rows"]:
        nombre = new_row.get("nombre", "").strip()
        telefono = new_row.get("telefono", "").strip()
        nif= new_row.get("nif", "").strip()
        cif_final = cif or new_row.get("cif_empresa", "").strip()
        email = new_row.get("email", "").strip().lower()
        if email and nombre:
            try:
                add(tutoresTabla, {
                    "tipo_documento": new_row.get("tipo_documento"),
                    "nif":nif,
                    "nombre": nombre,
                    "email": email,
                    "cif_empresa":cif_final,
                    "telefono":telefono
                })
                new_pass = f"{nif}{random.randint(10, 99)}"
                usuario, usuario_creado = upsertCustome(usuariosTabla, {
                    "email": email,
                    "password": new_pass,
                    "rol": "tutor"
                }, keys=["email"], return_created=True)
                if usuario_creado:
                    send_welcome_email(email, nif,new_pass, nombre)
            except Exception as e:
                raise Exception(f"Error al crear el usuario {email}: {e}")

    # 2. MANEJAR EDICIONES (Edited)
    for idx, mods in cambios["edited_rows"].items():
        fila_orig = df_original.iloc[int(idx)]
        id_tutores = fila_orig["id"]
        email_orig = fila_orig["email"]
        
        try:
            cambios_tutor = {k: v for k, v in mods.items() if k in ["nombre", "email", "tipo_documento", "nif", "activo","telefono"]}
            cambios_usuario = {k: v for k, v in mods.items() if k in ["password", "email"]}
            if cambios_tutor:
                update(tutoresTabla, mods, {"id": id_tutores})
            if cambios_usuario:
                update(usuariosTabla, cambios_usuario, {"email": email_orig})
                
        except Exception as e:
            raise Exception(f"Error al actualizar el gestor {id_tutores}: {e}")

    # 3. MANEJAR BORRADOS (Deleted)
    for idx in cambios["deleted_rows"]:
        fila_orig = df_original.iloc[int(idx)]
        id_tutor = fila_orig["id"]
        nif_tutor = fila_orig["nif"]
      
        try:
            delete(tutoresTabla, "id", id_tutor)
            delete(usuariosTabla, "email", nif_tutor)
        except Exception as e:
            st.error(f"Error al eliminar {nif_tutor}: {e}")
        


def updateTutoresCentro(cambios, df_original):
    from modules.emailSender import send_welcome_email
    for new_row in cambios["added_rows"]:
        nombre = new_row.get("nombre", "").strip()
        telefono = new_row.get("telefono", "").strip()
        email = new_row.get("email", "").strip().lower()
        password = new_row.get("password_temp") or new_row.get("password", "123456")
        if email and nombre:
            try:
                add(tutoresCentroTabla, {
                    "nombre": nombre,
                    "email": email,
                    "telefono":telefono
                })
                usuario, usuario_creado = upsertCustome(usuariosTabla, {
                    "email": email,
                    "password": password,
                    "rol": "tutorCentro"
                }, keys=["email"], return_created=True)
                if usuario_creado:
                    send_welcome_email(email, email, password, nombre)
            except Exception as e:
                raise Exception(f"Error al crear el usuario {email}: {e}")

    # 2. MANEJAR EDICIONES (Edited)
    for idx, mods in cambios["edited_rows"].items():
        fila_orig = df_original.iloc[int(idx)]
        id_tutores = fila_orig["id"]
        email_orig = fila_orig["email"]
        
        try:
            cambios_tutor = {k: v for k, v in mods.items() if k in ["nombre", "email", "nif", "activo","telefono"]}
            cambios_usuario = {k: v for k, v in mods.items() if k in ["password", "email"]}
            if cambios_tutor:
                update(tutoresCentroTabla, mods, {"id": id_tutores})
            if cambios_usuario:
                update(usuariosTabla, cambios_usuario, {"email": email_orig})
                
        except Exception as e:
            raise Exception(f"Error al actualizar el gestor {id_tutores}: {e}")

    # 3. MANEJAR BORRADOS (Deleted)
    for idx in cambios["deleted_rows"]:
        fila_orig = df_original.iloc[int(idx)]
        id_tutor = fila_orig["id"]
        email_tutor = fila_orig["email"]
        
        try:
            delete(tutoresCentroTabla, "id", id_tutor)
            delete(usuariosTabla, "email", email_tutor)
        except Exception as e:
            st.error(f"Error al eliminar {email_tutor}: {e}")
        

def updateGestores(cambios, df_original):
    from modules.emailSender import send_welcome_email
    for new_row in cambios["added_rows"]:
        nombre = new_row.get("nombre", "").strip()
        email = new_row.get("email", "").strip().lower()
        password = new_row.get("password_temp") 
        ciclo = new_row.get("ciclo", [])
        if isinstance(ciclo, str):
            ciclo = [ciclo.strip()] if ciclo.strip() else []
        if email and nombre:
            try:
                add(gestoresTabla, {
                    "nombre": nombre,
                    "email": email,
                    "ciclo":ciclo,
                    "activo": new_row.get("activo", True)
                })
                usuario, usuario_creado = upsertCustome(usuariosTabla, {
                    "email": email,
                    "password": password,
                    "rol": "gestor"
                }, keys=["email"], return_created=True)
                if usuario_creado:
                    send_welcome_email(email,email,  password, nombre)
            except Exception as e:
                raise Exception(f"Error al crear el usuario {email}: {e}")

    # 2. MANEJAR EDICIONES (Edited)
    for idx, mods in cambios["edited_rows"].items():
        # Obtenemos los datos originales mediante el índice del DataFrame
        fila_orig = df_original.iloc[int(idx)]
        id_gestor = fila_orig["id"]
        email_orig = fila_orig["email"]

        try:
            # Actualizamos la tabla de gestores
            update(gestoresTabla, mods, {"id": id_gestor})
            
            # Si el email cambió, actualizamos también la tabla de usuarios
            if "email" in mods:
                nuevo_email = mods["email"].strip().lower()
                update(usuariosTabla, {"email": nuevo_email}, {"email": email_orig})
                
            # Si se modificó el estado 'activo', podrías sincronizarlo con usuarios si fuera necesario
        except Exception as e:
            raise Exception(f"Error al actualizar el gestor {id_gestor}: {e}")

    # 3. MANEJAR BORRADOS (Deleted)
    for idx in cambios["deleted_rows"]:
        fila_orig = df_original.iloc[int(idx)]
        id_gestor = fila_orig["id"]
        email_gestor = fila_orig["email"]
        
        try:
            # Eliminamos de ambas tablas
            delete(gestoresTabla, "id", id_gestor)
            delete(usuariosTabla, "email", email_gestor)
        except Exception as e:
            raise Exception(f"Error al eliminar el gestor {email_gestor}: {e}")
        
def getOfertasTabla(anio=None):
    query = supabase.table(necesidadFP).select("*, empresas(*, tutores(*))")
    if anio is not None:
        query = query.eq("anio", anio)
    response = query.execute()
    df = pd.DataFrame(response.data)
    if df.empty:
        return df

    def ciclos_con_disponibilidad(ciclos):
        if not isinstance(ciclos, dict):
            return {}
        return {
            nombre: ciclo
            for nombre, ciclo in ciclos.items()
            if (ciclo.get("disponibles") or 0) > 0
        }

    df["ciclos_formativos"] = df["ciclos_formativos"].apply(ciclos_con_disponibilidad)
    df = df[df["ciclos_formativos"].map(bool)]
    return df

def updateOfertasTabla(update_payload, id_oferta):
    response = supabase.table(necesidadFP).update(update_payload).eq("id", id_oferta).execute()
    return pd.DataFrame(response.data)

def get(tableName):
    response = supabase.table(tableName).select('*').execute()
    return response.data

def getEqual(tableName, variable, value):
    response = supabase.table(tableName).select('*').eq(variable, value).execute()
    return response.data

def getAlumnosSinPracticas(tableAlumno, filtroAnio):
    response = supabase.table(tableAlumno).select("*, practicas_fp(*)").eq("estado", "Sin Empresa").eq("anio",filtroAnio).is_("practicas_fp.id", "null").execute()
    return response.data
def getEquals(tableName, conditions: dict, in_filters: dict = None, not_equals: dict = None):
    query = supabase.table(tableName).select("*")
    if conditions:
        for key, value in conditions.items():
            query = query.eq(key, value)
    if in_filters:
        for key, values in in_filters.items():
            query = query.in_(key, values)
    if not_equals:
        for key, value in not_equals.items():
            query = query.neq(key, value)
    response = query.execute()
    return response.data
def getOfertaEmpresas(tableName, conditions: dict, in_filters: dict = None):
    query = supabase.table(tableName).select("*, empresas(*),tutores(*)")
    if conditions:
        for key, value in conditions.items():
            query = query.eq(key, value)
    if in_filters:
        for key, values in in_filters.items():
            query = query.in_(key, values)
    response = query.execute()
    return response.data
def getPracticas(tableName, conditions: dict, in_filters: dict = None):
    query = supabase.table(tableName).select("*, empresas(*),alumnos(*), oferta_fp(*), practica_estados(*)")
    if conditions:
        for key, value in conditions.items():
            query = query.eq(key, value)
    if in_filters:
        for key, values in in_filters.items():
            query = query.in_(key, values)
    response = query.execute()
    return response.data
def add(tableName, data):
    response = supabase.table(tableName).insert(data).execute()
    return response
# def update(tableName, data,searchFor, searchValue):
#     response = supabase.table(tableName).update(data).eq(searchFor, searchValue).execute()
#     return response

#tabla = "feedback_forms"
# body = {"estado": "completado", "token": "nuevo_token_123"}
# filtros = {"practica_id": "123", "tipo_form": "feedback_inicial"}
def update(tabla: str, body: dict, filtros: dict):
    query = supabase.table(tabla).update(body)
    for col, val in filtros.items():
        query = query.eq(col, val)

    response = query.execute()
    return response
    
def delete(tableName,searchFor, searchValue):
    response = supabase.table(tableName).delete().eq(searchFor, searchValue).execute()
    return response


def actualizar_cupo(cif_empresa, ciclo, cambio):
    # 1. Traer la oferta actual
    print("Entro a actualizar cupo")
    res = supabase.table(necesidadFP).select("id, ciclos_formativos").eq("empresa", cif_empresa).execute()
    print(cif_empresa)
    print(ciclo)
    print(cambio)
    # 2. Modificar el JSON en Python
    if res.data and len(res.data) > 0:
        oferta_dict = res.data[0]
        ciclos = oferta_dict.get('ciclos_formativos', {})
        if ciclo in ciclos:
                # Modificamos el valor de disponibles
                actual = ciclos[ciclo].get('disponibles', 0)
                
                # Calculamos el nuevo valor (sin bajar de 0)
                nuevo_valor = max(0, actual + cambio)
                
                # Actualizamos el diccionario localmente
                ciclos[ciclo]['disponibles'] = nuevo_valor
                
                # Update en la tabla de ofertas usando el ID del diccionario extraído
                supabase.table(necesidadFP) \
                    .update({"ciclos_formativos": ciclos}) \
                    .eq("id", oferta_dict['id']) \
                    .execute()

def getOrdered(tableName, searchFor, searchValue, orderByColumn):
    response = supabase.table(tableName).select('*').eq(searchFor, searchValue).order(orderByColumn).execute()
    return response.data

def upsert(tableName, data,keys):
    response = supabase.table(tableName).upsert(data, on_conflict=keys).execute()
    return response

def upsertCustome(tableName, data, keys, return_created=False):
    query = supabase.table(tableName).select("*")

    for key in keys:
        query = query.eq(key, data[key])
    
    existing_record = query.execute()

    # 2. Lógica de decisión
    created = not existing_record.data
    if existing_record.data:
        # Si existe, actualizamos
        # Filtramos para asegurarnos de actualizar el registro correcto
        datos_update = data
        if tableName == usuariosTabla:
            # Never overwrite an existing user's password here: callers generate a new
            # random password on every save but only email it when the user is new, so
            # overwriting it locked users out. Password changes go through update().
            datos_update = {k: v for k, v in data.items() if k != "password"}
        update_query = supabase.table(tableName).update(datos_update)
        for key in keys:
            update_query = update_query.eq(key, data[key])
        
        response = update_query.execute()
    else:
        response = supabase.table(tableName).insert(data).execute()

    if return_created:
        return response, created
    return response
def saveAuthToken(data):
    return supabase.table('auth_tokens').insert(data).execute()

def getAuthToken(email):
    response = supabase.table('auth_tokens').select('*').eq('email', email).execute()
    if response.data:
        return response.data[0]  # ✅ Devolvemos el primer resultado como dict
    return None

def getFormsLinks(practica_id):
    response = supabase.table(feedbackFormsTabla).select("*").eq("practica_id", practica_id).execute()
    return getLinkFromList(response.data)

def generateLink(tipo):
    base_url = st.secrets["urls"]["URL"]  # Asegúrate de que esta variable esté definida en tus secretos
    url_completa = f"{base_url.rstrip('/')}/{tipo}"
    return url_completa

def getLinkFromList(listForms):
    base_url = st.secrets["urls"]["URL"] 
    if isinstance(listForms, pd.DataFrame):
        if listForms.empty:
            return []
        listForms = listForms.to_dict(orient="records")
    else:
        if not listForms:
            return []

    links_creados = []
    for item in listForms:
        token = item.get("token")
        tipo = item.get("tipo_form")
        fechaEnvio = item.get("fecha_envio")
        # Estructura: url/tipo_form?token=xyz&tipo=tipo_form
        # Usamos f-strings para que sea más legible
        url_completa = f"{base_url.rstrip('/')}/{tipo}?token={token}&tipo={tipo}"
        
        # Guardamos el link junto al tipo para saber cuál es cuál
        links_creados.append({
            "tipo": tipo,
            "url": url_completa,
            "estado": item.get("estado"),
            "fecha_envio": fechaEnvio
        })

    return links_creados
def getPracticaByToken(token, tipo_form):
    try:
        fb_res = (
            supabase
            .table(feedbackFormsTabla)
            .select("*")
            .eq("token", token)
            .eq("tipo_form", tipo_form)
            .maybe_single()
            .execute()
        )
        if not fb_res.data:
            return None

        feedback = fb_res.data
        practica_id = feedback["practica_id"]

        # 2️⃣ Traer la formación
        practica_res = (
            supabase
            .table(practicaTabla)
            .select("ciclo_formativo, area, fecha_inicio, empresa, alumno")
            .eq("id", practica_id)
            .single()
            .execute()
        )
        if not practica_res.data: return None           
        practica = practica_res.data

        # 3️⃣ Traer empresa
        empresa_res = (
            supabase
            .table(empresasTabla)
            .select("nombre")
            .eq("CIF", practica["empresa"])
            .single()
            .execute()
        )

        empresa = empresa_res.data

        # 4️⃣ Traer alumno
        alumno_res = (
            supabase
            .table(alumnosTabla)
            .select("nombre","apellido")
            .eq("dni", practica["alumno"])
            .single()
            .execute()
        )

        alumno = alumno_res.data

        # 5️⃣ Combinar todo en un dict final
        return {
            "feedback_form_id": feedback["id"],
            "practica_id": practica_id,
            "ciclo": practica["ciclo_formativo"],
            "area": practica["area"],
            "fecha_inicio": practica["fecha_inicio"],
            "empresa": empresa["nombre"],
            "alumno": alumno["nombre"] + " " + alumno["apellido"],
        }
    except Exception as e:
            return None


def getMatches(ciclo):
    """
    Ejecuta la query de coincidencias entre ofertas y alumnos (ranking de match),
    incluyendo el nombre de la empresa.
    Retorna una lista de dicts (rows) con el resultado.
    """
    ciclo_safe = str(ciclo).replace("'", "''")
    query = f"""
    WITH ofertas_activas AS (
      SELECT
        of.*,
        of.ciclos_formativos::jsonb AS ciclos_js
      FROM oferta_fp of
      WHERE of.cupo_alumnos > 0
        AND of.anio = '{ciclo_safe}'
    ),
    alumnos_disponibles AS (
      SELECT a.*
      FROM alumnos a
      WHERE a.estado = 'Sin Empresa'
      AND a.anio = '{ciclo_safe}'
    ),
    oferta_ciclos AS (
      SELECT
        o.id AS oferta_id,
        o.empresa,
        e.nombre AS nombre_empresa,
        each.key::text AS ciclo_text,
        ((each.value ->> 'disponibles')::int) AS disponibles,
        o.vehiculo AS oferta_vehiculo,
        o.localidad_empresa,
        o.requisitos AS oferta_requisitos
      FROM ofertas_activas o
      JOIN empresas e ON e."CIF" = o.empresa
      CROSS JOIN LATERAL jsonb_each(o.ciclos_js) AS each(key, value)
      WHERE ((each.value ->> 'disponibles')::int) > 0
    ),
    -- Requisitos separados por coma, normalizados (minúsculas, sin tildes, espacios simples)
    requisitos_oferta AS (
      SELECT DISTINCT o.id AS oferta_id, req.valor AS requisito
      FROM ofertas_activas o
      CROSS JOIN LATERAL regexp_split_to_table(COALESCE(o.requisitos::text, ''), ',') AS token(texto)
      CROSS JOIN LATERAL (
        SELECT TRIM(regexp_replace(
          translate(LOWER(token.texto), 'áéíóúüàèìòùäëïö[]"', 'aeiouuaeiouaeio'),
          '\\s+', ' ', 'g')) AS valor
      ) AS req
      WHERE req.valor <> ''
    ),
    requisitos_alumno AS (
      SELECT DISTINCT a.id AS alumno_id, req.valor AS requisito
      FROM alumnos_disponibles a
      CROSS JOIN LATERAL regexp_split_to_table(COALESCE(a.requisitos::text, ''), ',') AS token(texto)
      CROSS JOIN LATERAL (
        SELECT TRIM(regexp_replace(
          translate(LOWER(token.texto), 'áéíóúüàèìòùäëïö[]"', 'aeiouuaeiouaeio'),
          '\\s+', ' ', 'g')) AS valor
      ) AS req
      WHERE req.valor <> ''
    ),
    candidatos AS (
      SELECT
        a.id AS alumno_id,
        a.nombre AS alumno_nombre,
        a.apellido AS alumno_apellido,
        a.dni AS alumno_dni,
        a.curso AS alumno_curso,
        oc.oferta_id,
        oc.empresa,
        oc.nombre_empresa,
        oc.ciclo_text AS ciclo,
        a.ciclo_formativo,
        a.preferencias_fp,
        a.vehiculo AS alumno_vehiculo,
        a.localidad AS alumno_localidad,
        a.requisitos AS requisitos,
        oc.oferta_requisitos,
        oc.oferta_vehiculo,
        oc.localidad_empresa
      FROM alumnos_disponibles a
      JOIN oferta_ciclos oc
        ON a.ciclo_formativo::text ILIKE '%' || oc.ciclo_text || '%'
        OR oc.ciclo_text ILIKE '%' || a.ciclo_formativo::text || '%'
    ),
    ranking AS (
      SELECT
        c.*,
        1 AS pts_ciclo,
        CASE WHEN c.alumno_vehiculo = c.oferta_vehiculo THEN 1 ELSE 0 END AS pts_vehiculo,
        CASE WHEN LOWER(c.alumno_localidad::text) = LOWER(c.localidad_empresa::text) THEN 1 ELSE 0 END AS pts_localidad,

        -- Preferencias (área, proyecto o ciclo)
        CASE
          WHEN EXISTS (
            SELECT 1
            FROM oferta_fp of2,
                 jsonb_each(of2.puestos) AS ciclo(ciclo_text, puestos_array),
                 jsonb_array_elements(puestos_array) AS puesto_obj
            WHERE of2.id = c.oferta_id
              AND (
                LOWER(c.preferencias_fp::text) LIKE '%' || LOWER(puesto_obj ->> 'area') || '%'
                OR LOWER(c.preferencias_fp::text) LIKE '%' || LOWER(puesto_obj ->> 'proyecto') || '%'
                OR LOWER(c.preferencias_fp::text) LIKE '%' || LOWER(ciclo.ciclo_text) || '%'
              )
          )
          THEN 1 ELSE 0
        END AS pts_pref,

        -- Requisitos: 1 punto por cada requisito de la oferta que cumple el alumno
        (
          SELECT COUNT(DISTINCT ro.requisito)
          FROM requisitos_oferta ro
          JOIN requisitos_alumno ra
            ON ra.alumno_id = c.alumno_id
           AND (
             ra.requisito = ro.requisito
             OR (LENGTH(ro.requisito) >= 3 AND strpos(ra.requisito, ro.requisito) > 0)
             OR (LENGTH(ra.requisito) >= 3 AND strpos(ro.requisito, ra.requisito) > 0)
           )
          WHERE ro.oferta_id = c.oferta_id
        ) AS pts_requisitos,

        -- Detalle de lo que coincide (para mostrar al usuario)
        (
          SELECT string_agg(DISTINCT v.valor, ', ')
          FROM oferta_fp of2,
               jsonb_each(of2.puestos) AS ciclo(ciclo_text, puestos_array),
               jsonb_array_elements(puestos_array) AS puesto_obj,
               LATERAL (VALUES (puesto_obj ->> 'area'), (puesto_obj ->> 'proyecto'), (ciclo.ciclo_text)) AS v(valor)
          WHERE of2.id = c.oferta_id
            AND TRIM(v.valor) <> ''
            AND LOWER(c.preferencias_fp::text) LIKE '%' || LOWER(v.valor) || '%'
        ) AS pref_match,
        (
          SELECT string_agg(DISTINCT ro.requisito, ', ')
          FROM requisitos_oferta ro
          JOIN requisitos_alumno ra
            ON ra.alumno_id = c.alumno_id
           AND (
             ra.requisito = ro.requisito
             OR (LENGTH(ro.requisito) >= 3 AND strpos(ra.requisito, ro.requisito) > 0)
             OR (LENGTH(ra.requisito) >= 3 AND strpos(ro.requisito, ra.requisito) > 0)
           )
          WHERE ro.oferta_id = c.oferta_id
        ) AS requisitos_match

      FROM candidatos c
    )
    SELECT
      r.alumno_id,
      r.alumno_nombre,
      r.alumno_apellido,
      r.alumno_dni,
      r.alumno_curso AS curso,
      r.oferta_id,
      r.empresa,
      r.nombre_empresa,
      r.ciclo,
      (r.pts_ciclo + r.pts_vehiculo + r.pts_localidad + r.pts_pref + r.pts_requisitos) AS puntaje,
      r.pts_ciclo,
      r.pts_vehiculo,
      r.pts_localidad,
      r.pts_pref,
      r.pts_requisitos,
      r.alumno_vehiculo,
      r.alumno_localidad,
      r.pref_match,
      r.requisitos_match
    FROM ranking r
    ORDER BY puntaje DESC, r.pts_pref DESC, r.pts_localidad DESC
    """
    response = supabase.rpc("exec_sql", {"sql": query}).execute()
    return response.data


def getTodosEmpresaOfertas():
    query = """SELECT 
    e."CIF",
    e.created_at as "Creada",
    e."nombre" as "Empresa",
    e.telefono,
    e."direccion",
    e.localidad,
    e.codigo_postal as "CP",
    e.email_empresa as "Email Empresa",
    e.responsable_legal as "Nombre Responsable Legal",
    e.nif_responsable_legal as "NIF Responsable Legal",
    e.horario,
    e.pagina_web,
    e.nombre_rellena,

    cf.key AS ciclo_formativo,
    (cf.value ->> 'alumnos')::int AS alumnos_pedidos,
    (cf.value ->> 'disponibles')::int AS cupos_disponibles,

    (
        SELECT string_agg(
            CONCAT(
                pitem.value->>'area', 
                ' — ',
                pitem.value->>'proyecto'
            ),
            ' | '
        )
        FROM jsonb_each(o.puestos) AS px(key, value)
        JOIN jsonb_array_elements(px.value) AS pitem(value) ON TRUE
        WHERE px.key = cf.key
    ) AS areas_puestos,

    o.requisitos,
    o.contrato,
    o.vehiculo,
    o.cupo_alumnos AS cupo_alumnos_totales_oferta,

    t.nombre AS "Nombre Tutor",
    t.email AS "Email Tutor",
    t.telefono AS "Telefono Tutor"

    FROM empresas e
    JOIN oferta_fp o ON o.empresa = e."CIF"
    LEFT JOIN tutores t ON t.id = o.tutor
    LEFT JOIN LATERAL jsonb_each(o.ciclos_formativos) AS cf(key, value) ON TRUE

    ORDER BY e.created_at desc, o.id, cf.key
    """

    response = supabase.rpc("exec_sql", {"sql": query}).execute()
    return response.data

def guardar_cambios_alumnos(df_updated, df_original, mapa_nombres_id):
    original_dict = df_original.set_index('dni').to_dict('index')
    for _, row in df_updated.iterrows():
        dni = row['dni']
        practicaId = None

        if pd.notna(row.get('practica_id')):
            practicaId = int(float(row['practica_id']))
        if dni not in original_dict:
            continue
        row_orig = original_dict[dni]
        def clean_str(val):
            if pd.isna(val) or val is None: return ""
            return str(val).strip()

        def clean_int(val):
            try:
                if pd.isna(val) or str(val).strip() == "": return 0
                return int(float(val))
            except:
                return 0
        def clean_oferta(val):
            if val is None or val == '' or (isinstance(val, float) and pd.isna(val)):
                return None
            return int(val)
        # 3. EXTRAER VALORES ACTUALES
        curr_comentarios = clean_str(row.get('comentarios_centro'))
        curr_empresa_prov = clean_str(row.get('empresa_provisoria'))
        curr_obs = clean_str(row.get('observaciones_seguimiento'))
        curr_nombre = clean_str(row.get('nombre'))
        curr_apellido = clean_str(row.get('apellido'))
        curr_horas = clean_int(row.get('horas_totales'))
        curr_gestor = clean_str(row.get('gestor'))
        curr_asignado = clean_str(row.get('asignado'))
        curr_anio = clean_str(row.get('anio'))
        curr_curso = clean_str(row.get('curso'))
        # 4. EXTRAER VALORES ORIGINALES
        orig_comentarios = clean_str(row_orig.get('comentarios_centro'))
        orig_empresa_prov = clean_str(row_orig.get('empresa_provisoria'))
        orig_obs = clean_str(row_orig.get('observaciones_seguimiento'))
        orig_nombre = clean_str(row_orig.get('nombre'))
        orig_apellido = clean_str(row_orig.get('apellido'))
        orig_horas = clean_int(row_orig.get('horas_totales'))
        orig_gestor = clean_str(row_orig.get('gestor'))
        orig_asignado = clean_str(row_orig.get('asignado'))
  

        # 5. DETECCIÓN DE CAMBIOS EXPLÍCITA
        # He añadido curr_horas != orig_horas aquí para que el IF se active si cambian las horas
        hubo_cambio_alumno = (curr_nombre != orig_nombre or 
                      curr_apellido != orig_apellido or
                      curr_horas != orig_horas or
                      curr_comentarios != orig_comentarios or
                      curr_empresa_prov != orig_empresa_prov or
                      curr_obs != orig_obs or
                      curr_gestor != orig_gestor)

        if hubo_cambio_alumno:
            datos_alumno = {
                "dni": dni,
                "nombre": curr_nombre,
                "apellido": curr_apellido,
                "horas_totales": curr_horas,
                "comentarios_centro": curr_comentarios,
                "observaciones_seguimiento": curr_obs,
                "gestor": curr_gestor
            }
            # Only sent when it changed, so other saves keep working if the column is missing
            if curr_empresa_prov != orig_empresa_prov:
                datos_alumno["empresa_provisoria"] = curr_empresa_prov
            upsert(alumnosTabla, datos_alumno, keys=["dni"])

        # 6. LÓGICA DE ASIGNACIÓN DE EMPRESA
        nueva_empresa = row.get('nombre_empresa')
        empresa_antigua = row_orig.get('nombre_empresa')
        nuevo_area = row.get('area')
        antiguo_area= row_orig.get('area')
        nuevo_puesto = row.get('puesto')
        antiguo_puesto= row_orig.get('puesto')
        nueva_oferta = clean_int(row.get('oferta'))
        antigua_oferta = clean_oferta(row_orig.get('oferta'))
        antigua_direccion = row_orig.get('direccion_empresa')
        nueva_direccion = row.get('direccion_empresa')
        antigua_localidad= row_orig.get('localidad_empresa')
        nueva_localidad= row.get('localidad_empresa')
        nuevo_tutorCentro = row.get('tutor_centro')
        antiguo_tutorCentro = row_orig.get('tutor_centro')
        cambio_logistica = (nueva_empresa != empresa_antigua or 
                    nuevo_puesto != antiguo_puesto or 
                    nuevo_tutorCentro != antiguo_tutorCentro or
                    curr_gestor != orig_gestor or 
                    nuevo_area != antiguo_area)
        newCif=None
        if cambio_logistica:
                if nueva_empresa == "⚠️ SIN ASIGNAR":
                    newCif = None
                    print(f"Entro a sin asignar")
                    if practicaId is not None: 
                        print(f"Elimino borrador - practica {practicaId}")
                        print("Entro a eliminar el form")
                        delete(feedbackFormsTabla, "practica_id", practicaId)
                        delete(practicaTabla, "id", practicaId)
                        print(f"Éxito: Se eliminaron la practica {practicaId}.")
                        upsert(alumnosTabla, {"dni": dni,"estado": estadosAlumno[0]}, keys=["dni"])
                        print(f"Cambiando estado alumno")
                    else:
                        print(f"sin asignar y sin practica, entro a crear una borrador y sin cif")
                        practica_res = crearDraftPractica(
                                                empresaCif=newCif,
                                                alumnoDni=dni,
                                                ciclo=row['ciclo_formativo'], 
                                                area= nuevo_area if nuevo_area else antiguo_area,
                                                proyecto=nuevo_puesto if nuevo_puesto else antiguo_puesto,
                                                tutorCentro= nuevo_tutorCentro if nuevo_tutorCentro else antiguo_tutorCentro,
                                                oferta_id=nueva_oferta if nueva_oferta else antigua_oferta,
                                                status=estados[5],
                                                practicaId=None if pd.isna(row.get('practica_id')) else row.get('practica_id') ,
                                                gestor=curr_gestor if curr_gestor else orig_gestor,
                                                direccion=nueva_direccion if nueva_direccion else antigua_direccion,
                                                localidad=nueva_localidad if nueva_localidad else antigua_localidad,
                                                anio=curr_anio,
                                                curso=curr_curso
                                            )
                        practicaId = practica_res[0].get("id")
                        print(f"Practica creada borrador sin empresa: {practicaId}")               
                if nueva_empresa != "⚠️ SIN ASIGNAR":
                    newCif = mapa_nombres_id.get(nueva_empresa)        
                    upsert(alumnosTabla, {"dni": dni,"estado":estadosAlumno[5]}, keys=["dni"])
                    print(f"Entro a crear - nueva empresa {newCif}")
                    practica_res = crearDraftPractica(
                        empresaCif=newCif,
                        alumnoDni=dni,
                        ciclo=row['ciclo_formativo'], 
                        area= nuevo_area if nuevo_area else antiguo_area,
                        proyecto=nuevo_puesto if nuevo_puesto else antiguo_puesto,
                        tutorCentro= nuevo_tutorCentro if nuevo_tutorCentro else antiguo_tutorCentro,
                        oferta_id=nueva_oferta if nueva_oferta else antigua_oferta,
                        status=estados[5],
                        practicaId=None if pd.isna(row.get('practica_id')) else row.get('practica_id') ,
                        gestor=curr_gestor if curr_gestor else orig_gestor,
                        direccion=nueva_direccion if nueva_direccion else antigua_direccion,
                        localidad=nueva_localidad if nueva_localidad else antigua_localidad,
                        anio=curr_anio,
                        curso=curr_curso
                    )
                    practicaId = practica_res[0].get("id")
                    print(f"Practica: {practicaId}")
            
        if curr_asignado != orig_asignado:
            print(f"Cambio estado de practica {practicaId}")
            cif_nuevo = mapa_nombres_id.get(nueva_empresa)
            print(f"Cambio en empresa {cif_nuevo}")
            if practicaId and nueva_empresa != "⚠️ SIN ASIGNAR":
                datos_alumno = {
                "dni": dni,
                "estado":"Asignado"}
                upsert(alumnosTabla, datos_alumno, keys=["dni"])
                print(f"Cambio en tabla alumnos: {dni} a Asignado")
                update(practicaTabla, {"status": estados[4]}, {"id": practicaId})
                print(f"Restando cupo (-1) en: {nueva_empresa} ({cif_nuevo})")
                actualizar_cupo(cif_nuevo, row['ciclo_formativo'], -1)
                if curr_asignado == "Asignar":
                    try:
                        from modules.drive_helper import copiar_archivos_alumno_a_practica
                        copiados = copiar_archivos_alumno_a_practica(curr_nombre, curr_apellido, dni, nueva_empresa)
                        print(f"Archivos del alumno copiados a la formación: {copiados}")
                    except Exception as e:
                        st.warning(f"⚠️ No se pudieron copiar los archivos de {curr_nombre} {curr_apellido} a la carpeta de la formación: {e}")
            else:
                st.warning(f"No se puede confirmar la formación de {curr_nombre} sin una empresa asignada.")

def crearDraftPractica(empresaCif, alumnoDni, ciclo, area, proyecto, tutorCentro ,oferta_id, status, 
                       practicaId=None, gestor=None,direccion=None, localidad=None, anio=None, curso=None):
        payload_practica = {
            "empresa": empresaCif,
            "alumno": alumnoDni,
            "ciclo_formativo": ciclo,
            "area": area,
            "tutor_centro": tutorCentro,
            "proyecto": proyecto,
            "oferta": oferta_id,
            "status": status,
            "gestor": gestor,
            "direccion": direccion,
            "localidad": localidad,
            "anio": anio,
            "curso": curso
        }

        print(f"entro a crear/update practica {payload_practica}")
        if practicaId:
            payload_practica["id"] = int(practicaId)
            print(f"entro a actualizar")
            response = upsert(practicaTabla, payload_practica, keys=["id"])
        else:  
            print(f"entro a crear")
            response = add(practicaTabla, payload_practica)
        
        return response.data
        

def finalizarPractica(practica):
    practicaId = practica.get("id")
    payload_practica = {"id": int(practicaId),"status":estados[2],
                         "fecha_fin_real": datetime.now().isoformat()
                        }
    upsert(practicaTabla, payload_practica, keys=["id"])
def cancelarPractica(practica, motivo):
    practicaId = practica.get("id")
    alumnoDni = practica.get("alumno")
    cif = practica.get("empresa")
    anio = practica.get("anio")
    curso = practica.get("curso")
    ciclo = practica.get("ciclo_formativo")
    tutor_centro = practica.get("tutor_centro")
    tutor = practica.get("tutor")
    area = practica.get("area")
    gestor = practica.get("gestor")
    feedback = practica.get("feedback_tutor_centro")
    feedbackEmpresa = practica.get("feedback_tutor")
    fecha_inicio = practica.get("fecha_inicio")

    payload_practica = {"id": int(practicaId),"status":estados[3],
                        "motivo": motivo,
                        "fecha_fin": None,
                        "fecha_cancelacion": datetime.now().isoformat()
                        }
    payload_practica_cancelada = {"alumno":alumnoDni, 
         "empresa": cif, 
         "ciclo": ciclo, 
         "motivo": motivo,
         "anio": anio, 
         "curso": curso,
         "tutor_centro": tutor_centro,
         "tutor": tutor,
         "area": area,
         "gestor": gestor,
         "feedback": feedback,
         "fecha_inicio": fecha_inicio,
         "feedbackEmpresa": feedbackEmpresa
         }
    try:
        resp = upsert(practicaTabla, payload_practica, keys=["id"])
        resp = add(practicaCanceladaTabla, payload_practica_cancelada)
        dateToday = datetime.now().isoformat()
        if resp:
                respAl = update(alumnosTabla,{"estado": "Sin Empresa"},{"dni":alumnoDni})
                if respAl:
                 upsert(
                    alumnoEstadosTabla,
                    {"alumno": alumnoDni, 'fp_cancelada': dateToday, 'fp_asignada': None,'match_fp': None, 'email_enviado': None,'fp_enprogreso': None,'fp_finalizada': None},
                    keys=["alumno"])
                actualizar_cupo(cif, ciclo, +1)


    except Exception as e:
            st.error(f"Error procesando la cancelación de la formación: {e}")


def anularPractica(practica):
    """Deletes the practice as if it never existed: removes its feedback data and the
    practice row, sets the student back to "Sin Empresa" and returns the place to the offer."""
    practicaId = int(practica.get("id"))
    alumnoDni = practica.get("alumno")
    ciclo = practica.get("ciclo_formativo")
    oferta_id = practica.get("oferta")
    ya_cancelada = practica.get("status") == estados[3]  # cancelarPractica already returned the place

    # 1. Return the place to the offer the practice was assigned to (by offer id, not by company)
    if oferta_id and ciclo and not ya_cancelada:
        res = supabase.table(necesidadFP).select("id, ciclos_formativos").eq("id", oferta_id).execute()
        if res.data:
            ciclos = res.data[0].get("ciclos_formativos") or {}
            if ciclo in ciclos:
                total = ciclos[ciclo].get("alumnos")
                nuevo = (ciclos[ciclo].get("disponibles") or 0) + 1
                ciclos[ciclo]["disponibles"] = min(nuevo, total) if total is not None else nuevo
                update(necesidadFP, {"ciclos_formativos": ciclos}, {"id": oferta_id})

    # 2. Delete the practice and the rows that reference it
    delete(feedbackResponseTabla, "practica_id", practicaId)
    delete(feedbackFormsTabla, "practica_id", practicaId)
    delete(practicaTabla, "id", practicaId)

    # 3. Student back to "Sin Empresa" and reset their progress dates
    update(alumnosTabla, {"estado": estadosAlumno[0]}, {"dni": alumnoDni})
    upsert(
        alumnoEstadosTabla,
        {"alumno": alumnoDni, "fp_asignada": None, "match_fp": None, "email_enviado": None,
         "fp_enprogreso": None, "fp_finalizada": None, "fp_cancelada": None},
        keys=["alumno"],
    )


def _oferta_actual(oferta_id):
    res = supabase.table(necesidadFP).select("*").eq("id", oferta_id).execute()
    if not res.data:
        raise ValueError("La oferta ya no existe.")
    return res.data[0]


def _practicas_activas_por_ciclo(oferta_id):
    """{ciclo: number of practices (drafts included) linked to the offer that aren't cancelled}.
    Drafts link a student to the offer without lowering disponibles, so the counter alone
    can miss them."""
    rows = supabase.table(practicaTabla).select("ciclo_formativo, status").eq("oferta", oferta_id).execute().data or []
    activas = {}
    for r in rows:
        if r.get("status") == estados[3]:  # Cancelada: the place was returned
            continue
        ciclo = r.get("ciclo_formativo")
        activas[ciclo] = activas.get(ciclo, 0) + 1
    return activas


def minimoAlumnosPorCiclo(oferta):
    """{ciclo: lowest allowed student count}: the places already taken according to the
    offer (alumnos - disponibles) or the students enrolled through practices, whichever is higher."""
    activas = _practicas_activas_por_ciclo(oferta["id"])
    ciclos = oferta.get("ciclos_formativos") or {}
    return {
        ciclo: max((v.get("alumnos") or 0) - (v.get("disponibles") or 0), activas.get(ciclo, 0), 0)
        for ciclo, v in ciclos.items()
    }


def ofertaSinAsignaciones(oferta):
    """True when no place has been taken (alumnos == disponibles for every cycle)
    and no practice is linked to the offer."""
    ciclos = oferta.get("ciclos_formativos") or {}
    if not all((c.get("alumnos") or 0) == (c.get("disponibles") or 0) for c in ciclos.values()):
        return False
    return not getEquals(practicaTabla, {"oferta": oferta["id"]})


def eliminarOferta(oferta_id):
    """Deletes an offer only if nobody has taken a place and no practice points to it."""
    oferta = _oferta_actual(oferta_id)
    if not ofertaSinAsignaciones(oferta):
        raise ValueError("No se puede eliminar: ya hay alumnos asignados a esta oferta.")
    if getEquals(practicaTabla, {"oferta": oferta_id}):
        raise ValueError("No se puede eliminar: hay formaciones vinculadas a esta oferta.")
    delete(necesidadFP, "id", oferta_id)


def actualizarOfertaEmpresa(oferta_id, alumnos_por_ciclo, campos):
    """Updates an offer from the company page.
    alumnos_por_ciclo: {ciclo: new total}. disponibles keeps the places already taken
    (alumnos - disponibles), so the new total can't go below them.
    campos: other columns (puestos, requisitos, contrato, vehiculo, dirección...)."""
    oferta = _oferta_actual(oferta_id)
    ciclos = oferta.get("ciclos_formativos") or {}
    minimos = minimoAlumnosPorCiclo(oferta)
    for ciclo, nuevo_total in alumnos_por_ciclo.items():
        if ciclo not in ciclos:
            continue
        total = ciclos[ciclo].get("alumnos") or 0
        ocupadas = max(total - (ciclos[ciclo].get("disponibles") or 0), 0)
        if nuevo_total < minimos.get(ciclo, ocupadas):
            raise ValueError(
                f"{ciclo}: ya hay {minimos[ciclo]} alumno(s) inscripto(s); la cantidad no puede ser menor."
            )
        ciclos[ciclo]["alumnos"] = int(nuevo_total)
        ciclos[ciclo]["disponibles"] = int(nuevo_total) - ocupadas

    payload = dict(campos)
    payload["ciclos_formativos"] = ciclos
    payload["cupo_alumnos"] = sum((c.get("alumnos") or 0) for c in ciclos.values())
    update(necesidadFP, payload, {"id": oferta_id})


def crearOfertaEmpresa(cif, alumnos_por_ciclo, campos):
    """Creates a new offer for a company. Every cycle starts with
    disponibles == alumnos (no places taken yet)."""
    if not alumnos_por_ciclo:
        raise ValueError("Selecciona al menos un ciclo formativo.")
    ciclos = {c: {"alumnos": int(n), "disponibles": int(n)} for c, n in alumnos_por_ciclo.items()}
    payload = dict(campos) | {
        "empresa": cif,
        "ciclos_formativos": ciclos,
        "cupo_alumnos": sum(v["alumnos"] for v in ciclos.values()),
        "estado": estados[4],  # same initial state the company form uses
    }
    res = add(necesidadFP, payload)
    if not res or not res.data:
        raise RuntimeError("La base de datos no devolvió la oferta guardada.")
    return res.data[0]


def crearPractica(empresaCif,alumnoDni, ciclo, area, proyecto, fecha,ciclos_info,cupos_disp,oferta_id, status:None, anio=None, curso=None):
    registro_existente = getEquals(practicaTabla, {"alumno": alumnoDni, "empresa":empresaCif})
    payload_practica = {
        "empresa": empresaCif,
        "alumno": alumnoDni,
        "ciclo_formativo": ciclo,
        "area": area,
        "proyecto": proyecto,
        "oferta": oferta_id,
        "status":status,
        "anio": anio,
        "curso": curso
    }

    if registro_existente:
        practicaId = registro_existente[0]["id"]
        payload_practica["id"] = practicaId
        res_practica = upsert(practicaTabla, payload_practica, keys=["id"])
    else:
        res_practica = add(practicaTabla, payload_practica)
        practicaId = res_practica.data[0]["id"]
        upsert(
        alumnosTabla,
        {"dni": alumnoDni, "estado": estadosAlumno[1]},
        keys=["dni"])

        
        if ciclos_info != None:
            ciclos_info[ciclo]["disponibles"] = max(cupos_disp - 1, 0)
            upsert(
                necesidadFP,
                {
                    "id": oferta_id,
                    "empresa": empresaCif,
                    "ciclos_formativos": ciclos_info,
                },
                keys=["id"],
            )
    upsert(
        alumnoEstadosTabla,
        {"alumno": alumnoDni, 'match_fp': fecha, 'fp_asignada': fecha},
        keys=["alumno"]
    )
def logError(error_msg, pagina):
    st.write(f"Error en {pagina}: {error_msg}")
    # add(logsTabla, {
    #                 "log":error_msg,
    #                 "pagina": pagina
    #             })


def actualizarFeedbackRecordatorio(email, tipo_form, id_practica):
    data_feedback = {"recordatorio": datetime.now().date().isoformat()}
    update(feedbackFormsTabla, data_feedback, {"email_destino": email, "tipo_form": tipo_form, "practica_id": id_practica})

def generarFormularioCierre(practica_id, email_destino):
        formCierre =forms[3]
        base_url = st.secrets["urls"]["URL"] 
        try:
            registro_existente = getEquals(feedbackFormsTabla, {"practica_id": int(practica_id), "tipo_form":formCierre})
            token = uuid.uuid4().hex
            data_feedback = {
                "practica_id": int(practica_id),
                "fecha_envio": datetime.now().isoformat(),
                "email_destino": email_destino,
                "tipo_form": formCierre,
                "token": token,
                "estado": "enviado",
            }
            if registro_existente:
                id_registro = registro_existente[0]['id']
                update(feedbackFormsTabla, data_feedback, {"id": id_registro})
            else:
                add(feedbackFormsTabla, data_feedback)

            return f"{base_url.rstrip('/')}/{formCierre}?token={token}&tipo={formCierre}"
        except Exception as e:
            st.error(f"Error procesando feedback para {formCierre}: {e}")

def asignarFechasFormsFeedback(practica_id, fecha_inicio, email_destino, fecha_fin, email_tutor=None):
    if email_tutor:
        for tipo in formsTutorEmpresa:
            if tipo == formsTutorEmpresa[2]:
                fecha_envio = fecha_fin.isoformat()
            else:
                dias_a_sumar = 7 if tipo == formsTutorEmpresa[0] else 30
                fecha_envio = (fecha_inicio + timedelta(days=dias_a_sumar)).isoformat()

            try:
                registro_existente = getEquals(feedbackFormsTabla, {"practica_id": int(practica_id), "tipo_form":tipo})

                token = uuid.uuid4().hex
                data_feedback = {
                    "practica_id": int(practica_id),
                    "fecha_envio": fecha_envio,
                    "email_destino": email_tutor,
                    "tipo_form": tipo,
                    "token": token,
                    "estado": "pendiente",
                }
                if registro_existente:
                    id_registro = registro_existente[0]['id']
                    update(feedbackFormsTabla, data_feedback, {"id": id_registro})
                else:
                    add(feedbackFormsTabla, data_feedback)
            except Exception as e:
                st.error(f"Error procesando feedback para {tipo}: {e}")

    for i, tipo in enumerate(forms):
        if i == len(forms) - 1:
            fecha_envio = fecha_fin.isoformat()
        else:
            dias_a_sumar = 7 if tipo == forms[0] else 30 if tipo == forms[1] else 32 if tipo == forms[2] else 0
            fecha_envio = (fecha_inicio + timedelta(days=dias_a_sumar)).isoformat()
    
        try:
            registro_existente = getEquals(feedbackFormsTabla, {"practica_id": int(practica_id), "tipo_form":tipo})

            token = uuid.uuid4().hex
            data_feedback = {
                "practica_id": int(practica_id),
                "fecha_envio": fecha_envio,
                "email_destino": email_destino,
                "tipo_form": tipo,
                "token": token,
                "estado": "pendiente",
            }
            if registro_existente:
                id_registro = registro_existente[0]['id']
                update(feedbackFormsTabla, data_feedback, {"id": id_registro})
            else:
                add(feedbackFormsTabla, data_feedback)       
        except Exception as e:
            st.error(f"Error procesando feedback para {tipo}: {e}")

def updateCiclosFormativos(cambios, df_original):
    def _get_row_by_index(source, idx):
        idx = int(idx)
        return source.iloc[idx] if isinstance(source, pd.DataFrame) else source[idx]

    for new_row in cambios["added_rows"]:
        nombre = new_row.get("nombre", "").strip()
        abreviatura = new_row.get("abreviatura", "").strip()
        areas = new_row.get("areas", "").strip()

        if abreviatura and nombre:
            try:
                add(ciclosFormativosTablas, {
                    "nombre": nombre,
                    "abreviatura": abreviatura,
                    "areas":areas
                })
            except Exception as e:
                raise Exception(f"Error al crear el ciclo {nombre}: {e}")

    for idx, mods in cambios["edited_rows"].items():
        fila_orig = _get_row_by_index(df_original, idx)
        id_ciclo = fila_orig["id"]

        try:
            # Actualizamos la tabla de gestores
            update(ciclosFormativosTablas, mods, {"id": id_ciclo})

            # Si se modificó el estado 'activo', podrías sincronizarlo con usuarios si fuera necesario
        except Exception as e:
            raise Exception(f"Error al actualizar el ciclo {id_ciclo}: {e}")
    # 3. MANEJAR BORRADOS (Deleted)
    for idx in cambios["deleted_rows"]:
        fila_orig = _get_row_by_index(df_original, idx)
        id_ciclo = fila_orig["id"]
        nombre_ciclo = fila_orig["nombre"]
        
        try:
            delete(ciclosFormativosTablas, "id", id_ciclo)
        except Exception as e:
            st.error(f"Error al eliminar ciclo {nombre_ciclo}: {e}")
        
@st.cache_data(ttl=600)
def getCiclosYAreas():
    ciclos_db = get(ciclosFormativosTablas)
    lista_nombres = [c["nombre"] for c in ciclos_db] if ciclos_db else []
    diccionario_pref = {}
    if ciclos_db:
        for c in ciclos_db:
            areas_string = c.get("areas", "")
            lista_areas = [a.strip() for a in areas_string.split(",") if a.strip()]
            diccionario_pref[c["nombre"]] = lista_areas
    return lista_nombres, diccionario_pref
