"""Company fields added to the company form (company type, GVA, document types,
activity group / main activity, legal representative). Shared by the admin page
(empresas.py) and the company's own page (empresaDetails.py)."""
import math

import pandas as pd
import streamlit as st

from variables import tipo_documento, tipo_documento_empresa, tiposEmpresa, sectorEmpresa, actividadesPorSector


def valor(registro, campo):
    """Value from a DB row or a pandas row, with NaN/empty treated as missing."""
    v = registro.get(campo)
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return None
    if isinstance(v, str) and not v.strip():
        return None
    return v


def _opciones(lista, actual):
    """Keeps a saved value that is no longer in the list, so editing doesn't drop it."""
    return list(lista) + ([actual] if actual is not None and actual not in lista else [])


def _index(opciones, actual):
    return opciones.index(actual) if actual in opciones else None


def _si_no_gva(v):
    if v is None:
        return None
    if isinstance(v, str):
        return "Sí" if v.strip().lower() in ("sí", "si", "true") else "No"
    return "Sí" if v else "No"


def tipo_documento_empresa_input(k, empresa=None):
    """Company document type (CIF / NIF / NIE). Pages put it next to the document number."""
    actual = valor(empresa or {}, "tipo_documento")
    opciones = _opciones(tipo_documento_empresa, actual)
    return st.selectbox(
        "Tipo de documento", opciones, index=_index(opciones, actual),
        placeholder="Selecciona el tipo", key=f"{k}_tipo_documento",
    )


def campos_empresa(k, empresa=None):
    """Renders the company type, GVA and activity fields.
    Returns the columns to save in `empresas`. Must not run inside st.form
    (the activity list follows the chosen group)."""
    empresa = empresa or {}

    col1, col2 = st.columns(2)
    with col1:
        opciones = _opciones(tiposEmpresa, valor(empresa, "tipo_empresa"))
        tipo_empresa = st.selectbox(
            "Tipo de empresa", opciones, index=_index(opciones, valor(empresa, "tipo_empresa")),
            placeholder="Selecciona el tipo", key=f"{k}_tipo_empresa",
        )
    with col2:
        gva = st.radio(
            "¿Es dependiente de la GVA?", ["No", "Sí"],
            index=_index(["No", "Sí"], _si_no_gva(valor(empresa, "dependiente_gva"))),
            horizontal=True, key=f"{k}_dependiente_gva",
        )

    sector_actual = valor(empresa, "sectorEmpresa")
    opciones = _opciones(sectorEmpresa, sector_actual)
    sector = st.selectbox(
        "Grupo de actividad / Sector", opciones, index=_index(opciones, sector_actual),
        placeholder="Selecciona el grupo de actividad", key=f"{k}_sector",
    )
    actividad_actual = valor(empresa, "actividad_principal")
    opciones = actividadesPorSector.get(sector, [])
    if sector == sector_actual:
        opciones = _opciones(opciones, actividad_actual)
    key_actividad = f"{k}_actividad"
    if key_actividad in st.session_state and st.session_state[key_actividad] not in opciones:
        del st.session_state[key_actividad]
    actividad = st.selectbox(
        "Actividad principal desarrollada", opciones, index=_index(opciones, actividad_actual),
        placeholder="Selecciona la actividad principal", key=key_actividad,
    )

    return {
        "tipo_empresa": tipo_empresa,
        "dependiente_gva": None if gva is None else gva == "Sí",
        "sectorEmpresa": sector,
        "actividad_principal": actividad,
    }


def campos_responsable(k, empresa=None):
    """Legal representative: first name, surnames, document type and number.
    Returns the columns to save in `empresas`."""
    empresa = empresa or {}
    st.markdown("**Responsable legal**")
    col1, col2 = st.columns(2)
    with col1:
        nombre = st.text_input(
            "Nombre del responsable legal", valor(empresa, "responsable_legal") or "", key=f"{k}_resp_nombre",
        )
    with col2:
        apellidos = st.text_input(
            "Apellidos del responsable legal", valor(empresa, "apellidos_responsable_legal") or "",
            key=f"{k}_resp_apellidos",
        )
    col1, col2 = st.columns(2)
    with col1:
        actual = valor(empresa, "tipo_documento_responsable_legal")
        opciones = _opciones(tipo_documento, actual)
        tipo_doc = st.selectbox(
            "Tipo de documento del responsable legal", opciones, index=_index(opciones, actual),
            placeholder="Selecciona el tipo de documento", key=f"{k}_resp_tipo_doc",
        )
    with col2:
        numero = st.text_input(
            f"{tipo_doc or 'Documento'} del responsable legal",
            valor(empresa, "nif_responsable_legal") or "", key=f"{k}_resp_doc",
        )
    return {
        "responsable_legal": nombre.strip(),
        "apellidos_responsable_legal": apellidos.strip(),
        "tipo_documento_responsable_legal": tipo_doc,
        "nif_responsable_legal": numero.strip(),
    }


# Column order and headings for the companies .xlsx download. Columns not listed
# here are still exported at the end with their DB name, so nothing is lost.
COLUMNAS_EXCEL = {
    "created_at": "Fecha alta",
    "nombre": "Empresa",
    "tipo_documento": "Tipo documento",
    "CIF": "Nº documento",
    "tipo_empresa": "Tipo de empresa",
    "dependiente_gva": "Dependiente de GVA",
    "sectorEmpresa": "Grupo de actividad / Sector",
    "actividad_principal": "Actividad principal",
    "direccion": "Dirección fiscal o social",
    "codigo_postal": "Código postal",
    "provincia": "Provincia",
    "localidad": "Localidad",
    "telefono": "Teléfono",
    "email_empresa": "Email",
    "pagina_web": "Página web",
    "horario": "Horario empresa",
    "responsable_legal": "Nombre responsable legal",
    "apellidos_responsable_legal": "Apellidos responsable legal",
    "tipo_documento_responsable_legal": "Tipo documento responsable legal",
    "nif_responsable_legal": "Nº documento responsable legal",
    "nombre_rellena": "Persona que rellenó el formulario",
}


def empresas_para_excel(df):
    """Companies table ready for the .xlsx download: readable headings, the new
    fields next to the related data, GVA as Sí/No and the date as dd/mm/yyyy."""
    df = df.copy()
    if "dependiente_gva" in df.columns:
        df["dependiente_gva"] = df["dependiente_gva"].map(
            lambda v: "" if valor({"v": v}, "v") is None else _si_no_gva(v)
        )
    if "created_at" in df.columns:
        df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce", utc=True, format="ISO8601").dt.strftime("%d/%m/%Y")
    ordenadas = [c for c in COLUMNAS_EXCEL if c in df.columns]
    resto = [c for c in df.columns if c not in COLUMNAS_EXCEL and c != "id"]
    return df[ordenadas + resto].rename(columns=COLUMNAS_EXCEL)


# --- CSV import -----------------------------------------------------------
# New columns accepted by the companies CSV import (header -> DB column).
COLUMNAS_IMPORTACION = [
    "tipo_documento", "tipo_empresa", "dependiente_gva", "sector", "actividad_principal",
    "responsable_legal", "apellidos_responsable_legal", "tipo_documento_responsable_legal",
    "nif_responsable_legal", "pagina_web", "tipo_documento_tutor",
]


def _clave(texto):
    """Comparison key: no accents, lower case, single spaces ("Pública" == "publica")."""
    import unicodedata
    texto = unicodedata.normalize("NFKD", str(texto))
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return " ".join(texto.lower().split())


def _de_lista(texto, lista):
    """The list's spelling of `texto`, or None if it isn't in the list."""
    return {_clave(v): v for v in lista}.get(_clave(texto))


def campos_importacion(row):
    """Reads the new columns of one CSV row. Returns (empresa, tipo_doc_tutor, avisos):
    only filled-in, valid values go in `empresa`, so an empty cell never wipes saved data;
    each invalid value is skipped and explained in `avisos`."""
    def celda(nombre):
        return str(row.get(nombre, "") or "").strip()

    empresa, avisos = {}, []

    def de_lista(columna, lista, destino=None):
        texto = celda(columna)
        if not texto:
            return None
        v = _de_lista(texto, lista)
        if v is None:
            avisos.append(f"{columna} «{texto}» no es válido (valores: {', '.join(lista)})")
        else:
            empresa[destino or columna] = v
        return v

    de_lista("tipo_documento", tipo_documento_empresa)
    de_lista("tipo_empresa", tiposEmpresa)
    de_lista("tipo_documento_responsable_legal", tipo_documento)

    gva = celda("dependiente_gva")
    if gva:
        if _clave(gva) in ("si", "s", "true", "1", "yes"):
            empresa["dependiente_gva"] = True
        elif _clave(gva) in ("no", "n", "false", "0"):
            empresa["dependiente_gva"] = False
        else:
            avisos.append(f"dependiente_gva «{gva}» no es válido (usa Sí o No)")

    sector, actividad = celda("sector"), celda("actividad_principal")
    sector_ok = _de_lista(sector, sectorEmpresa) if sector else None
    if sector and not sector_ok:
        avisos.append(f"sector «{sector}» no es un grupo de actividad válido")
    if actividad:
        if sector_ok:
            actividad_ok = _de_lista(actividad, actividadesPorSector[sector_ok])
        else:
            # without a (valid) group, take it from the activity when only one group has it
            grupos = [g for g, lista in actividadesPorSector.items() if _de_lista(actividad, lista)]
            actividad_ok = _de_lista(actividad, actividadesPorSector[grupos[0]]) if len(grupos) == 1 else None
            if actividad_ok:
                sector_ok = grupos[0]
        if actividad_ok:
            empresa["actividad_principal"] = actividad_ok
        else:
            avisos.append(
                f"actividad_principal «{actividad}» no pertenece al grupo «{sector_ok}»" if sector_ok
                else f"actividad_principal «{actividad}» no es válida"
            )
    if sector_ok:
        empresa["sectorEmpresa"] = sector_ok

    for columna in ("responsable_legal", "apellidos_responsable_legal", "nif_responsable_legal", "pagina_web"):
        if celda(columna):
            empresa[columna] = celda(columna)

    tipo_doc_tutor = None
    if celda("tipo_documento_tutor"):
        tipo_doc_tutor = _de_lista(celda("tipo_documento_tutor"), tipo_documento)
        if tipo_doc_tutor is None:
            avisos.append(
                f"tipo_documento_tutor «{celda('tipo_documento_tutor')}» no es válido "
                f"(valores: {', '.join(tipo_documento)})"
            )
    return empresa, tipo_doc_tutor, avisos


def ayuda_valores_importacion():
    """Expander listing the allowed values for the CSV's list columns."""
    with st.expander("📋 Valores válidos para las columnas con lista"):
        st.markdown(
            f"- **tipo_documento**: {', '.join(tipo_documento_empresa)}\n"
            f"- **tipo_empresa**: {', '.join(tiposEmpresa)}\n"
            f"- **dependiente_gva**: Sí, No\n"
            f"- **tipo_documento_responsable_legal** y **tipo_documento_tutor**: {', '.join(tipo_documento)}\n"
            "- No importan mayúsculas ni tildes. Si pones solo la actividad principal, "
            "el grupo de actividad se completa solo."
        )
        st.dataframe(
            pd.DataFrame(
                [{"sector": g, "actividad_principal": a} for g, lista in actividadesPorSector.items() for a in lista]
            ),
            hide_index=True, width="stretch",
        )
