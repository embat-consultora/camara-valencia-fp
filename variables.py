title="Plataforma FP Match - MCC"
logoutButton="Desloguearse"
page_icon="./images/cv-fp.ico"
companyIcon="./images/cv-fp.png"
camaraLogo="./images/camara-logo.png"
azul="#013d5f"
celeste="2AD2C9"
amarillo=""
#forms
tipoCampo=["Texto", "Si/No", "Opciones", "Cantidad","OpcionesConCantidad"]
categoria=["Empresa", "FP", "Alumno"]
estados=["Documentación lista", "Iniciada", "Finalizada", "Cancelada", "Falta Documentación","Borrador"]
estadosAlumno=["Sin Empresa","Asignado", "Finalizado", "En progreso", "Cancelado","Analizando"]
forms =["feedback_inicial", "feedback_adaptacion", "feedback_cierre", "formulario_cierre_tutor_empresa"]
formsTutorEmpresa = ["feedback_inicial_tutor", "feedback_adaptacion_tutor", "feedback_cierre_tutor"]
#fases
fasesEmpresa = ["Form Enviado", "Form Completo", "Match en progreso", "Alumnos asignados",  "Documentación Completa","Formación en progreso", "Finalizada", "Evaluación Enviada"] 
fasesAlumno = ["Form Enviado", "Form Completo",  "Match en progreso","Alumnos asignados","Documentación Completa", "Formación en progreso", "Finalizada", "Evaluación Enviada"] 
fasesPractica = ["Documentación Pedida", "Documentación Firmada", "Formación en progreso", "Finalizada", "Cancelada"]
faseColPractica = {
    "Documentación Pedida": "documentacion_pedida",
    "Documentación Firmada": "documentacion_firmada",
    "Formación en progreso": "en_progreso",
    "Finalizada": "finalizada",
    "Cancelada": "cancelada"
}
fase2colEmpresa = {
    "Form Enviado": "email_enviado",
    "Form Completo": "form_completo",
    "Documentación Completa": "documentacion_completa",
    "Match en progreso": "match_fp",
    "Alumnos asignados": "fp_asignada",
    "Formación en progreso": "fp_enprogreso",
    "Finalizada": "fp_finalizada",
    "Evaluación Enviada": "evaluacion_enviada"
}
coloresCiclos = [
    "#A7E9E5", # Turquesa suave (análogo al principal)
    "#BDE2FB", # Azul cielo pastel
    "#CFE8D5", # Verde menta pálido
    "#D8BFD8", # Cardo (un lila muy sutil)
    "#FFD8CC", # Melocotón suave (contraste cálido)
    "#FFEFB5", # Amarillo canario pastel
    "#E5FCC2", # Lima suave
    "#F3E5F5", # Lavanda claro
    "#FFC8DD", # Rosa chicle pastel
    "#CDEAC0"  # Verde té claro
]
#colores
verdeOk="#D8E4BC"
celeste="#P3252C"
azul="P3025C"
gris="P431C"
#Tablas
usuariosTabla="usuarios"
formTabla="forms"
empresasTabla="empresas"
ciclosFormativosTablas="ciclos_formativos"
alumnosTabla="alumnos"
logsTabla="error_logs"
necesidadFP="oferta_fp"
empresaEstadosTabla="empresa_estados"
contactoEmpresaTabla="contacto_empresas"
alumnoEstadosTabla="alumno_estados"
contactoAlumnoTabla="contacto_alumnos"
practicaTabla="practicas_fp"
practicaCanceladaTabla="practicas_canceladas"
tutoresTabla="tutores"
tutoresCentroTabla="tutor_centro"
feedbackFormsTabla="feedback_forms"
feedbackResponseTabla="feedback_respuestas"
gestoresTabla="gestores"
emailImportantesTabla = "email_importantes"
max_file_size = 20 * 1024 * 1024  # 20MB

#drive
carpetaAlumnos="1Q6YVWNLi2Jm5V7E9dnT454Me_INBvU3Z"
carpetaEmpresas="1S4WOBuY_Yn_7eiFqJ3BJrRSWu_QLhg4_"
carpetaPractica="1a-s8ycno4rXBnennRUdodvJbrt-KgRHT"
carpetaDocumentacion="1S4WOBuY_Yn_7eiFqJ3BJrRSWu_QLhg4_"
carpetaManuales="Empresas"
#emails
bodyEmailsEmpresa= f"""Hola,

Nos ponemos en contacto desde la Cámara de Comercio de Valencia en relación a la Formación Profesional.
Estamos próximos a lanzar los nuevos proyectos de FP y nos gustaría contar con tu colaboración. 
Llena esta formulario si tiene alguna formación u oferta: {"{{form_link}}"}

Saludos,
Andrea
"""
bodyEmailsAlumno= f"""Hola,

Nos ponemos en contacto desde la Cámara de Comercio de Valencia en relación a la Formación Profesional.
Estamos próximos a lanzar los nuevos proyectos de FP y nos gustaría contar con tu colaboración. 
Llena esta formulario si te interesaría participar en alguna Formación: {"{{form_link}}"}

Saludos,
Andrea
"""

#forms
opciones_motivo = [
        "Ya no tienen necesidad de acoger becarios",
        "El alumno/a no ha pasado la entrevista",
        "El alumno/a ha decidido no continuar con el proceso",
        "Otros"
    ]

# Requisitos / skills (formEmpresa y formAlumno). Sin comas: se guardan separados por coma.
idiomasRequisitos = [
    "Inglés", "Valenciano", "Castellano", "Francés", "Alemán",
    "Italiano", "Portugués", "Chino", "Árabe",
]
tipo_documento_empresa = ["CIF", "NIF", "NIE"]
tipo_documento = ["DNI", "NIE", "Pasaporte"]
tiposEmpresa = ["Privada", "Concertada", "Pública"]
nivelesIdioma = ["A1", "A2", "B1", "B2", "C1", "C2", "Nativo"]
skillsRequisitos = [
    "Trabajo en equipo",
    "Proactividad",
    "Creatividad",
    "Responsabilidad",
    "Resolución de problemas",
    "Resistencia a la adversidad",
    "Iniciativa y autonomía",
    "Comunicación oral y escrita",
    "Coordinación con otras áreas (ventas/administración/marketing/producción)",
    "Conocimiento de tendencias actuales",
    "Manejo básico del paquete Office",
    "Carnet de conducir"
]

tipoPracticas= [
                    "Autogestionada",
                    "Asignada por el Centro"
                ]
# Grupo de actividad (sector) -> actividades principales
actividadesPorSector = {
    "Actividades administrativas y servicios auxiliares": [
        "Actividades administrativas de oficina y otras actividades auxiliares a las empresas",
        "Actividades de agencias de viajes, operadores turísticos, servicios de reservas y actividades relacionadas con los mismos",
        "Actividades de alquiler",
        "Actividades de seguridad e investigación",
        "Actividades relacionadas con el empleo",
        "Servicios a edificios y actividades de jardinería",
    ],
    "Actividades artísticas, recreativas y de entretenimiento": [
        "Actividades de bibliotecas, archivos, museos y otras actividades culturales",
        "Actividades de creación, artísticas y espectáculos",
        "Actividades de juegos de azar y apuestas",
        "Actividades deportivas, recreativas y de entretenimiento",
    ],
    "Actividades de los hogares: como empleadores de personal doméstico y como productores de bienes y servicios para uso propio": [
        "Actividades de los hogares como empleadores de personal doméstico",
        "Actividades de los hogares como productores de bienes y servicios para uso propio",
    ],
    "Actividades de organizaciones y organismos extraterritoriales": [
        "Actividades de organizaciones y organismos extraterritoriales",
    ],
    "Actividades financieras y de seguros": [
        "Actividades auxiliares a los servicios financieros y a los seguros",
        "Seguros, reaseguros y fondos de pensiones, excepto Seguridad Social obligatoria",
        "Servicios financieros, excepto seguros y fondos de pensiones",
    ],
    "Actividades inmobiliarias": [
        "Actividades inmobiliarias",
    ],
    "Actividades profesionales, científicas y técnicas": [
        "Actividades de las sedes centrales; actividades de consultoría de gestión empresarial",
        "Actividades jurídicas y de contabilidad",
        "Actividades veterinarias",
        "Investigación y desarrollo",
        "Otras actividades profesionales, científicas y técnicas",
        "Publicidad y estudios de mercado",
        "Servicios técnicos de arquitectura e ingeniería; ensayos y análisis técnicos",
    ],
    "Actividades sanitarias y de servicios sociales": [
        "Actividades de servicios sociales sin alojamiento",
        "Actividades sanitarias",
        "Asistencia en establecimientos residenciales",
    ],
    "Administración pública y defensa: seguridad social obligatoria": [
        "Administración pública y defensa: seguridad social obligatoria",
    ],
    "Agricultura, ganadería, silvicultura y pesca": [
        "Agricultura, ganadería, caza y servicios relacionados con las mismas",
        "Pesca y acuicultura",
        "Silvicultura y explotación forestal",
    ],
    "Comercio al por mayor y al por menor: reparación de vehículos de motor y motocicletas": [
        "Comercio al por mayor e intermediarios del comercio, excepto de vehículos de motor y motocicletas",
        "Comercio al por menor, excepto de vehículos de motor y motocicletas",
        "Venta y reparación de vehículos de motor y motocicletas",
    ],
    "Construcción": [
        "Actividades de construcción especializada",
        "Construcción de edificios",
        "Ingeniería civil",
    ],
    "Educación": [
        "Educación",
    ],
    "Hostelería": [
        "Servicios de alojamiento",
        "Servicios de comidas y bebidas",
    ],
    "Industria manufacturera": [
        "Artes gráficas y reproducción de soportes grabados: impresión, encuadernación",
        "Confección de prendas de vestir",
        "Coquerías y refino de petróleo",
        "Fabricación de bebidas",
        "Fabricación de maquinaria y equipo n.c.o.p.",
        "Fabricación de material y equipo eléctrico",
        "Fabricación de muebles",
        "Fabricación de otro material de transporte",
        "Fabricación de otros productos minerales no metálicos",
        "Fabricación de productos de caucho y plásticos",
        "Fabricación de productos farmacéuticos",
        "Fabricación de productos informáticos, electrónicos y ópticos",
        "Fabricación de productos metálicos, excepto maquinaria y equipo",
        "Fabricación de vehículos de motor, remolques y semirremolques",
        "Industria de la alimentación",
        "Industria de la madera y del corcho, excepto muebles; cestería y espartería",
        "Industria del cuero y del calzado",
        "Industria del papel",
        "Industria del tabaco",
        "Industria química",
        "Industria textil",
        "Metalurgia; fabricación de productos de hierro, acero y ferroaleaciones",
        "Otras industrias manufactureras",
        "Reparación e instalación de maquinaria y equipo",
    ],
    "Industrias extractivas": [
        "Actividades de apoyo a las industrias extractivas",
        "Extracción de antracita, hulla y lignito",
        "Extracción de crudo de petróleo y gas natural",
        "Extracción de minerales metálicos",
        "Otras industrias extractivas",
    ],
    "Información y comunicaciones": [
        "Actividades cinematográficas, de vídeo y de programas de televisión, grabación de sonido y edición musical",
        "Actividades de programación y emisión de radio y televisión",
        "Edición",
        "Programación, consultoría y otras actividades relacionadas con la informática",
        "Servicios de información",
        "Telecomunicaciones",
    ],
    "Otros servicios": [
        "Actividades asociativas",
        "Otros servicios personales",
        "Reparación de ordenadores, efectos personales y artículos de uso doméstico",
    ],
    "Sin informar": [
        "Sin informar",
    ],
    "Suministro de agua, actividades de saneamiento, gestión de residuos y descontaminación": [
        "Actividades de descontaminación y otros servicios de gestión de residuos",
        "Captación, depuración y distribución de agua",
        "Recogida y tratamiento de aguas residuales",
        "Recogida, tratamiento y eliminación de residuos; valorización",
    ],
    "Suministro de energía eléctrica, gas, vapor y aire acondicionado": [
        "Suministro de energía eléctrica, gas, vapor y aire acondicionado",
    ],
    "Transporte y almacenamiento": [
        "Actividades postales y de correos",
        "Almacenamiento y actividades anexas al transporte",
        "Transporte aéreo",
        "Transporte marítimo y por vías navegables interiores",
        "Transporte terrestre y por tubería",
    ],
}
sectorEmpresa = list(actividadesPorSector)

localidades = [
  "ADEMUZ",
  "ADOR",
  "AGULLENT",
  "AIELO DE MALFERIT",
  "AIELO DE RUGAT",
  "ALAQUAS",
  "ALBAIDA",
  "ALBAL",
  "ALBALAT DE LA RIBERA",
  "ALBALAT DELS SORELLS",
  "ALBALAT DELS TARONGERS",
  "ALBERIC",
  "ALBORACHE",
  "ALBORAYA",
  "ALBUIXECH",
  "ALCANTERA DE XUQUER",
  "ALCASSER",
  "ALCUBLAS",
  "ALDAIA",
  "ALFAFAR",
  "ALFARA DE ALGIMIA",
  "ALFARA DEL PATRIARCA",
  "ALFARP",
  "ALFARRASI",
  "ALFAUIR",
  "ALGAR DE PALANCIA",
  "ALGEMESI",
  "ALGIMIA DE ALFARA",
  "ALGINET",
  "ALMASSERA",
  "ALMISERA",
  "ALMOINES",
  "ALMUSSAFES",
  "ALPUENTE",
  "ALZIRA",
  "ANDILLA",
  "ANNA",
  "ANTELLA",
  "ARAS DE ALPUENTE",
  "ATZENETA D'ALBAIDA",
  "AYORA",
  "BARX",
  "BARXETA",
  "BELGIDA",
  "BELLREGUARD",
  "BELLUS",
  "BENAGEBER",
  "BENAGUASIL",
  "BENAVITES",
  "BENEIXIDA",
  "BENETUSSER",
  "BENIARJO",
  "BENIATJAR",
  "BENICOLET",
  "BENIFAIO",
  "BENIFAIRO DE LES VALLS",
  "BENIFAIRO DE LA VALLDIGNA",
  "BENIFLA",
  "BENIGANIM",
  "BENIMODO",
  "BENIMUSLEM",
  "BENIPARRELL",
  "BENIRREDRA",
  "BENISANO",
  "BENISODA",
  "BENISUERA",
  "BETERA",
  "BICORP",
  "BOCAIRENT",
  "BOLBAITE",
  "BONREPOS I MIRAMBELL",
  "BUFALI",
  "BUGARRA",
  "BUÑOL",
  "BURJASSOT",
  "CALLES",
  "CAMPORROBLES",
  "CANALS",
  "CANET D'EN BERENGUER",
  "CARCAIXENT",
  "CARCER",
  "CARLET",
  "CARRICOLA",
  "CASAS ALTAS",
  "CASAS BAJAS",
  "CASINOS",
  "CASTELLO DE RUGAT",
  "CASTELLONET DE LA CONQUESTA",
  "CASTIELFABIB",
  "CATADAU",
  "CATARROJA",
  "CAUDETE DE LAS FUENTES",
  "CERDA",
  "CHELLA",
  "CHELVA",
  "CHERA",
  "CHESTE",
  "CHIVA",
  "CHULILLA",
  "COFRENTES",
  "CORBERA",
  "CORTES DE PALLAS",
  "COTES",
  "CULLERA",
  "DAIMUS",
  "DOMEÑO",
  "DOS AGUAS",
  "EMPERADOR",
  "ENGUERA",
  "ESTIVELLA",
  "ESTUBENY",
  "FAURA",
  "FAVARA",
  "FOIOS",
  "FONTANARS DELS ALFORINS",
  "FORTALENY",
  "FUENTERROBLES",
  "GANDIA",
  "GATOVA",
  "GAVARDA",
  "GENOVES",
  "GESTALGAR",
  "GILET",
  "GODELLA",
  "GODELLETA",
  "GUADASEQUIES",
  "GUADASSUAR",
  "GUARDAMAR",
  "HIGUERUELAS",
  "JALANCE",
  "JARAFUEL",
  "LA FONT DE LA FIGUERA",
  "LA FONT D'EN CARROS",
  "LA GRANJA DE LA COSTERA",
  "LA POBLA DE FARNALS",
  "LA POBLA DE VALLBONA",
  "LA POBLA DEL DUC",
  "LA POBLA LLARGA",
  "LA YESA",
  "L'ALCUDIA",
  "L'ALCUDIA DE CRESPINS",
  "L'ALQUERIA DE LA COMTESSA",
  "L'ELIANA",
  "L'ENOVA",
  "LLANERA DE RANES",
  "LLAURI",
  "LLIRIA",
  "LLOCNOU DE SANT JERONI",
  "LLOMBAI",
  "LLOSA DE RANES",
  "LLUTXENT",
  "L'OLLERIA",
  "LORIGUILLA",
  "LOSA DEL OBISPO",
  "LUGAR NUEVO DE FENOLLET",
  "LUGAR NUEVO DE LA CORONA",
  "MACASTRE",
  "MANISES",
  "MANUEL",
  "MARINES",
  "MASALAVES",
  "MASSALFASSAR",
  "MASSAMAGRELL",
  "MASSANASSA",
  "MELIANA",
  "MILLARES",
  "MIRAMAR",
  "MISLATA",
  "MOIXENT",
  "MONCADA",
  "MONTSERRAT",
  "MONTAVERNER",
  "MONTESA",
  "MONTICHELVO",
  "MONTROY",
  "MUSEROS",
  "NAQUERA",
  "NAVARRES",
  "NOVELE",
  "OLIVA",
  "OLOCAU",
  "ONTINYENT",
  "OTOS",
  "PAIPORTA",
  "PALMA DE GANDIA",
  "PALMERA",
  "PALOMAR",
  "PATERNA",
  "PEDRALBA",
  "PETRES",
  "PICANYA",
  "PICASSENT",
  "PILES",
  "PINET",
  "POLINYA DE XUQUER",
  "POTRIES",
  "PUÇOL",
  "PUEBLA DE SAN MIGUEL",
  "PUIG",
  "QUART DE LES VALLS",
  "QUART DE POBLET",
  "QUARTELL",
  "QUATRETONDA",
  "QUESA",
  "RAFELBUNYOL",
  "RAFELCOFER",
  "RAFELGUARAF",
  "RAFOL DE SALEM",
  "REAL DE GANDIA",
  "REAL DE MONTROI",
  "REQUENA",
  "RIBA-ROJA DE TURIA",
  "RIOLA",
  "ROCAFORT",
  "ROTGLA I CORBERA",
  "ROTOVA",
  "RUGAT",
  "SAGUNTO",
  "SALEM",
  "SAN ANTONIO DE BENAGEBER",
  "SAN JUAN DE ENOVA",
  "SEDAVI",
  "SEGART",
  "SELLENT",
  "SEMPERE",
  "SENYERA",
  "SERRA",
  "SIETE AGUAS",
  "SILLA",
  "SIMAT DE LA VALLDIGNA",
  "SINARCAS",
  "SOLLANA",
  "SOT DE CHERA",
  "SUECA",
  "SUMACARCER",
  "TAVERNES BLANQUES",
  "TAVERNES DE LA VALLDIGNA",
  "TERESA DE COFRENTES",
  "TERRATEIG",
  "TITAGUAS",
  "TORREBAJA",
  "TORRELLA",
  "TORRENT",
  "TORRES TORRES",
  "TOUS",
  "TUEJAR",
  "TURIS",
  "UTIEL",
  "VALENCIA",
  "VALLADA",
  "VALLANCA",
  "VALLES",
  "VENTA DEL MORO",
  "VILAMARXANT",
  "VILLALONGA",
  "VILLANUEVA DE CASTELLON",
  "VILLAR DEL ARZOBISPO",
  "VILLARGORDO DEL CABRIEL",
  "VINALESA",
  "XATIVA",
  "XERACO",
  "XERESA",
  "XIRIVELLA",
  "YATOVA",
  "ZARRA"
]

# --- Provincias y localidades de España ---
# Provincias: las 52 de España (50 provincias + Ceuta y Melilla).
provincias = [
    "A Coruña", "Álava", "Albacete", "Alicante", "Almería", "Asturias", "Ávila", "Badajoz",
    "Baleares", "Barcelona", "Burgos", "Cáceres", "Cádiz", "Cantabria", "Castellón", "Ceuta",
    "Ciudad Real", "Córdoba", "Cuenca", "Girona", "Granada", "Guadalajara", "Guipúzcoa", "Huelva",
    "Huesca", "Jaén", "La Rioja", "Las Palmas", "León", "Lleida", "Lugo", "Madrid",
    "Málaga", "Melilla", "Murcia", "Navarra", "Ourense", "Palencia", "Pontevedra", "Salamanca",
    "Santa Cruz de Tenerife", "Segovia", "Sevilla", "Soria", "Tarragona", "Teruel", "Toledo", "Valencia",
    "Valladolid", "Vizcaya", "Zamora", "Zaragoza",
]
provinciaDefecto = "Valencia"

# Municipios por provincia: relación oficial del INE (diccionario de municipios 2026,
# https://www.ine.es/daco/daco42/codmun/diccionario26.xlsx), en mayúsculas.
# Valencia usa la lista `localidades` de arriba para que coincidan los datos ya guardados.
import json as _json
from pathlib import Path as _Path

with open(_Path(__file__).parent / "modules" / "data" / "municipios_es.json", encoding="utf-8") as _f:
    localidadesPorProvincia = _json.load(_f)
localidadesPorProvincia[provinciaDefecto] = [l for l in localidades if l]


def provincia_de_localidad(localidad):
    """Province of a saved town (Valencia first), or None if it isn't in any list."""
    valor = str(localidad or "").strip().upper()
    if not valor:
        return None
    if valor in localidadesPorProvincia[provinciaDefecto]:
        return provinciaDefecto
    for provincia, lista in localidadesPorProvincia.items():
        if valor in lista:
            return provincia
    return None

linkCalendar ='https://sites.google.com/data-so.com/calendario-fp/inicio'
urlPoliticaPrivacidad = 'https://mediterraneoculinary.com/politica-privacidad/'
aniosList= ("Seleccionar", "2025-2026", "2026-2027","2027-2028","2028-2029","2029-2030","2030-2031","2031-2032","2032-2033","2033-2034","2034-2035","2035-2036","2036-2037","2037-2038","2038-2039","2039-2040")
cursoList= ("Seleccionar","1ro","2do")
locale_tabla_principal = {
                # Menú de cabeceras de columna
                "pinColumn": "Fijar columna",
                "pinLeft": "Fijar a la izquierda",
                "pinRight": "Fijar a la derecha",
                "noPin": "Sin fijar",
                "valueAggregation": "Agregación de valores",
                "autosizeThiscolumn": "Ajustar esta columna",
                "autosizeAllColumns": "Ajustar todas las columnas",
                "groupBy": "Agrupar por",
                "ungroupBy": "Desagrupar por",
                "resetColumns": "Restablecer columnas",
                "expandAll": "Expandir todo",
                "collapseAll": "Contraer todo",
                                "columns": "Columnas",
                "columnsToolPanel": "Columnas",
                "hideColumn": "Ocultar columna",
                "filters": "Filtros",
                "filterColumns": "Filtrar columnas",
                "columnMenu": "Menú de columna",
                "columnFilter": "Filtro de columna",
                "columnChooser": "Selector de columnas",
                "chooseColumns": "Elegir columnas",
                "selectAll": "Seleccionar todo",
                "searchOoo": "Buscar...",
                "noMatches": "Sin coincidencias",
                "toolPanelDragAndDrop": "Arrastra aquí para agrupar",
                "pivotMode": "Modo pivote",
                "groups": "Agrupaciones",
                "values": "Valores",
                
                "pivots": "Pivotes",
                "rowGroupColumnsEmptyMessage": "Arrastra aquí para agrupar filas",
                "valueColumnsEmptyMessage": "Arrastra aquí para agregar valores",
                "pivotColumnsEmptyMessage": "Arrastra aquí para agregar pivotes",
                # Filtros estándar
                "filterOoo": "Filtrar...",
                "equals": "Igual a",
                "notEqual": "Diferente de",
                "blank": "Vacío",
                "notBlank": "No vacío",
                
                # Filtros de texto
                "contains": "Contiene",
                "notContains": "No contiene",
                "startsWith": "Empieza con",
                "endsWith": "Termina con",
                
                # Filtros de números
                "lessThan": "Menor que",
                "greaterThan": "Mayor que",
                "lessThanOrEqual": "Menor o igual que",
                "greaterThanOrEqual": "Mayor o igual que",
                "inRange": "En un rango",
                
                # Combinaciones de filtros
                "andCondition": "Y",
                "orCondition": "O",
                "Search...": "Buscar",
            }

FESTIVOS_FIJOS = {
    (1, 1): "Año Nuevo",
    (1, 6): "Epifanía del Señor",
    (3, 19): "San José",
    (5, 1): "Fiesta del Trabajo",
    (6, 24): "San Juan",
    (8, 15): "Asunción de la Virgen",
    (10, 9): "Día de la Comunitat Valenciana",
    (10, 12): "Fiesta Nacional de España",
    (12, 8): "Inmaculada Concepción",
    (12, 25): "Navidad"
}

    
MESES_ES = {
    1: "ENERO", 2: "FEBRERO", 3: "MARZO", 4: "ABRIL", 5: "MAYO", 6: "JUNIO",
    7: "JULIO", 8: "AGOSTO", 9: "SEPTIEMBRE", 10: "OCTUBRE", 11: "NOVIEMBRE", 12: "DICIEMBRE"
}

nombres_roles = {
        "admin": "Administrador",
        "alumno": "Alumno",
        "empresa": "Empresa",
        "gestor": "Gestor",
        "tutor": "Tutor en Empresa",
        "tutorCentro": "Tutor de Centro"
    }