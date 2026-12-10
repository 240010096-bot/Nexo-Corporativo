from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.style import WD_STYLE_TYPE
from pathlib import Path

OUT = Path(__file__).parent / "Guia_Nexo_Corporativo.docx"
PURPLE = "6552D9"; DARK = "17132A"; MUTED = "716D80"; SOFT = "F0EDFF"
CORAL = "FF6B6F"; BLUE = "EAF5FF"; GREEN = "E9F9F1"; LINE = "DED9E8"; WHITE = "FFFFFF"

doc = Document()
sec = doc.sections[0]
sec.page_width = Inches(8.5); sec.page_height = Inches(11)
sec.top_margin = Inches(0.82); sec.bottom_margin = Inches(0.75)
sec.left_margin = Inches(0.9); sec.right_margin = Inches(0.9)
sec.header_distance = Inches(0.35); sec.footer_distance = Inches(0.35)

def set_font(run, size=10.5, bold=False, color=DARK, name="Aptos"):
    run.font.name = name; run.font.size = Pt(size); run.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), name)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Aptos"; normal.font.size = Pt(10.5); normal.font.color.rgb = RGBColor.from_string(DARK)
normal.paragraph_format.space_after = Pt(6); normal.paragraph_format.line_spacing = 1.18
for name, size, before, after, color in [("Title",30,0,10,DARK),("Subtitle",14,0,10,MUTED),("Heading 1",18,18,8,PURPLE),("Heading 2",14,14,6,DARK),("Heading 3",11.5,10,4,PURPLE)]:
    s = styles[name]; s.font.name="Aptos Display" if name != "Normal" else "Aptos"; s.font.size=Pt(size); s.font.bold=name not in ("Subtitle",)
    s.font.color.rgb=RGBColor.from_string(color); s.paragraph_format.space_before=Pt(before); s.paragraph_format.space_after=Pt(after); s.paragraph_format.keep_with_next=True

if "Kicker" not in styles:
    ks=styles.add_style("Kicker",WD_STYLE_TYPE.PARAGRAPH); ks.font.name="Aptos"; ks.font.size=Pt(9); ks.font.bold=True; ks.font.color.rgb=RGBColor.from_string(PURPLE)
    ks.paragraph_format.space_after=Pt(8); ks.paragraph_format.keep_with_next=True
if "Callout" not in styles:
    cs=styles.add_style("Callout",WD_STYLE_TYPE.PARAGRAPH); cs.font.name="Aptos"; cs.font.size=Pt(10.5); cs.font.color.rgb=RGBColor.from_string(DARK)
    cs.paragraph_format.space_before=Pt(6); cs.paragraph_format.space_after=Pt(6); cs.paragraph_format.left_indent=Inches(.16); cs.paragraph_format.right_indent=Inches(.16)

def shade(cell, fill):
    tcPr=cell._tc.get_or_add_tcPr(); shd=tcPr.find(qn("w:shd"))
    if shd is None: shd=OxmlElement("w:shd"); tcPr.append(shd)
    shd.set(qn("w:fill"),fill)

def margins(cell, top=100, start=120, bottom=100, end=120):
    tc=cell._tc.get_or_add_tcPr(); mar=tc.first_child_found_in("w:tcMar")
    if mar is None: mar=OxmlElement("w:tcMar"); tc.append(mar)
    for edge,val in (("top",top),("start",start),("bottom",bottom),("end",end)):
        el=mar.find(qn(f"w:{edge}"))
        if el is None: el=OxmlElement(f"w:{edge}"); mar.append(el)
        el.set(qn("w:w"),str(val)); el.set(qn("w:type"),"dxa")

def set_cell_text(cell, text, bold=False, color=DARK, size=9.3):
    cell.text=""; p=cell.paragraphs[0]; p.paragraph_format.space_after=Pt(0); p.paragraph_format.line_spacing=1.08
    r=p.add_run(str(text)); set_font(r,size,bold,color); cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER; margins(cell)

def set_table_widths(table, widths):
    table.autofit=False; table.alignment=WD_TABLE_ALIGNMENT.CENTER
    tblPr=table._tbl.tblPr; tblW=tblPr.find(qn("w:tblW")); total=int(sum(widths)*1440)
    if tblW is None: tblW=OxmlElement("w:tblW"); tblPr.append(tblW)
    tblW.set(qn("w:w"),str(total)); tblW.set(qn("w:type"),"dxa")
    grid=table._tbl.tblGrid
    for child in list(grid): grid.remove(child)
    for w in widths:
        gc=OxmlElement("w:gridCol"); gc.set(qn("w:w"),str(int(w*1440))); grid.append(gc)
    for row in table.rows:
        for i,cell in enumerate(row.cells):
            cell.width=Inches(widths[i]); tcW=cell._tc.get_or_add_tcPr().find(qn("w:tcW")); tcW.set(qn("w:w"),str(int(widths[i]*1440))); tcW.set(qn("w:type"),"dxa")

def add_table(headers, rows, widths):
    t=doc.add_table(rows=1, cols=len(headers)); t.style="Table Grid"; set_table_widths(t,widths)
    trPr = t.rows[0]._tr.get_or_add_trPr()
    repeat = OxmlElement("w:tblHeader"); repeat.set(qn("w:val"), "true"); trPr.append(repeat)
    for i,h in enumerate(headers): set_cell_text(t.rows[0].cells[i],h,True,WHITE,9.2); shade(t.rows[0].cells[i],PURPLE)
    for ridx,row in enumerate(rows):
        cells=t.add_row().cells
        for i,val in enumerate(row): set_cell_text(cells[i],val,False,DARK,9.1); shade(cells[i],"FAF9FC" if ridx%2 else WHITE)
    doc.add_paragraph().paragraph_format.space_after=Pt(1)
    return t

def add_bullets(items):
    for item in items:
        p=doc.add_paragraph(style="List Bullet"); p.paragraph_format.left_indent=Inches(.32); p.paragraph_format.first_line_indent=Inches(-.18); p.paragraph_format.space_after=Pt(4)
        r=p.add_run(item); set_font(r,10.3)

def add_numbers(items):
    for item in items:
        p=doc.add_paragraph(style="List Number"); p.paragraph_format.left_indent=Inches(.38); p.paragraph_format.first_line_indent=Inches(-.2); p.paragraph_format.space_after=Pt(5)
        r=p.add_run(item); set_font(r,10.3)

def callout(label, text, fill=SOFT):
    t=doc.add_table(rows=1,cols=1); set_table_widths(t,[6.7]); c=t.cell(0,0); shade(c,fill); margins(c,150,180,150,180)
    c.text=""; p=c.paragraphs[0]; p.paragraph_format.space_after=Pt(0)
    set_font(p.add_run(label+"  "),10.5,True,PURPLE); set_font(p.add_run(text),10.5,False,DARK)
    doc.add_paragraph().paragraph_format.space_after=Pt(1)

def page_number(paragraph):
    paragraph.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    run=paragraph.add_run("NEXO  •  "); set_font(run,8,True,MUTED)
    fld=OxmlElement("w:fldSimple"); fld.set(qn("w:instr"),"PAGE"); paragraph._p.append(fld)

header=sec.header.paragraphs[0]; header.text="NEXO CORPORATIVO   /   GUÍA DE PRODUCTO Y ARQUITECTURA"; set_font(header.runs[0],8,True,MUTED)
page_number(sec.footer.paragraphs[0])

# Cover
doc.add_paragraph("GUÍA DEL SISTEMA",style="Kicker").alignment=WD_ALIGN_PARAGRAPH.CENTER
for _ in range(3): doc.add_paragraph("")
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run("✦"); set_font(r,34,True,PURPLE)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run("Nexo Corporativo"); set_font(r,30,True,DARK,"Aptos Display")
p.paragraph_format.space_after=Pt(8)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run("Estructura, funcionamiento y hoja de ruta"); set_font(r,15,False,MUTED,"Aptos Display")
p.paragraph_format.space_after=Pt(28)
callout("PROPÓSITO", "Documento de referencia para comprender la experiencia de usuario, la arquitectura del prototipo, el modelo de datos y los pasos necesarios para convertir Nexo en una aplicación productiva.")
for _ in range(3): doc.add_paragraph("")
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
set_font(p.add_run("Versión 1.0  •  6 de octubre de 2026\n"),10,True,PURPLE)
set_font(p.add_run("Proyecto React + Vite"),9.5,False,MUTED)
doc.add_page_break()

doc.add_heading("Contenido",0)
add_table(["Sección","Qué contiene"],[
    ("1. Resumen ejecutivo","Objetivo, alcance y propuesta de valor."),("2. Arquitectura de la aplicación","Carpetas, componentes y responsabilidades."),("3. Pantallas y rutas","Login, experiencia del empleado y panel administrativo."),("4. Flujos principales","Acceso, descubrimiento, match, chat y comunicados."),("5. Modelo de datos","Relación entre funciones y tablas PostgreSQL."),("6. Ejecución y operación","Comandos para desarrollo y producción."),("7. Estado actual","Qué funciona, limitaciones y riesgos."),("8. Hoja de ruta","Prioridades para implementar el producto real.")],[2.05,4.65])
callout("LECTURA RÁPIDA", "Las secciones 2 a 5 explican cómo está construido el sistema. Las secciones 7 y 8 sirven para planear la siguiente etapa de desarrollo.","EAF5FF")

doc.add_heading("1. Resumen ejecutivo",0)
doc.add_paragraph("Nexo Corporativo es una red social interna para organizaciones. Su propósito es facilitar conexiones humanas entre empleados, mejorar la circulación de información y ofrecer a Recursos Humanos una vista clara de la participación de la comunidad.")
doc.add_heading("Propuesta de valor",1)
add_bullets(["Descubrir compañeros con intereses afines mediante una experiencia de tarjetas.","Convertir el interés mutuo en una conexión y, posteriormente, en una conversación.","Publicar contenido breve y distribuir comunicados oficiales para toda la empresa.","Centralizar eventos, cumpleaños y actividad de la comunidad.","Dar al área administrativa métricas y herramientas de comunicación."])
doc.add_heading("Perfiles de acceso",1)
add_table(["Perfil","Objetivo","Ruta"],[
    ("Empleado","Participar en la comunidad, descubrir personas y conversar.","/app"),("Administrador RR. HH.","Gestionar empleados, comunicados, roles y métricas.","/admin")],[1.55,4.15,1.0])

doc.add_heading("2. Arquitectura de la aplicación",0)
doc.add_paragraph("El prototipo es una aplicación web de una sola página (SPA) desarrollada con React, TypeScript y Vite. La navegación ocurre en el navegador mediante React Router; cada ruta carga una pantalla principal sin recargar el sitio completo.")
doc.add_heading("Tecnologías principales",1)
add_table(["Tecnología","Responsabilidad"],[
    ("React 18","Construcción de componentes e interacciones."),("TypeScript","Tipado y mantenimiento seguro del código."),("Vite","Servidor local y compilación de producción."),("React Router","Navegación entre login, empleado y administración."),("Lucide React","Iconografía consistente."),("CSS personalizado","Identidad visual, grillas y adaptación móvil.")],[1.75,4.95])
doc.add_heading("Estructura de carpetas",1)
tree = """Nexo-corporativo/\n├── index.html                 Entrada del navegador\n├── package.json               Dependencias y comandos\n├── vite.config.ts             Configuración de Vite\n└── src/\n    ├── main.tsx               Inicio de React\n    ├── styles/index.css       Estilos globales mínimos\n    └── app/\n        ├── App.tsx            Definición de rutas\n        └── social/\n            ├── LoginScreen.tsx\n            ├── EmployeeScreen.tsx\n            ├── AdminScreen.tsx\n            ├── SocialLogo.tsx\n            ├── social.css\n            └── admin.css"""
p=doc.add_paragraph(); p.paragraph_format.left_indent=Inches(.25); p.paragraph_format.space_after=Pt(10)
r=p.add_run(tree); set_font(r,8.8,False,DARK,"Courier New")
doc.add_heading("Responsabilidad de los archivos",1)
add_bullets(["main.tsx monta la aplicación dentro del elemento HTML root.","App.tsx declara las rutas públicas del prototipo.","Las tres pantallas concentran la interfaz y el estado local de demostración.","SocialLogo.tsx reutiliza la identidad de marca.","social.css cubre login y empleado; admin.css cubre el panel corporativo."])

doc.add_heading("3. Pantallas y rutas",0)
add_table(["Ruta","Pantalla","Descripción"],[
    ("/","Acceso","Formulario corporativo y entrada con Microsoft 365 simulada."),("/app","Empleado","Feed, comunicados, eventos, recomendaciones y descubrimiento."),("/admin","Administración","Indicadores, analítica, actividad y acciones de RR. HH."),("Cualquier otra","Redirección","Regresa automáticamente al acceso.")],[1.1,1.55,4.05])
doc.add_heading("3.1 Acceso corporativo",1)
doc.add_paragraph("La pantalla de acceso valida que los dos campos tengan contenido. En esta versión, un correo que contenga la palabra admin redirige al panel administrativo; cualquier otro correo abre la interfaz del empleado.")
callout("IMPORTANTE", "Esta regla es únicamente demostrativa. No representa autenticación segura ni consulta usuarios reales.","FFF0F0")
doc.add_heading("3.2 Experiencia del empleado",1)
add_bullets(["Inicio: feed con historias, creación de publicaciones y comunicados oficiales.","Descubrir: tarjetas de empleados con puesto, departamento, intereses y afinidad.","Mis conexiones: destino previsto para matches confirmados.","Mensajes: destino previsto para chats individuales o grupales.","Panel derecho: eventos, personas sugeridas y cumpleaños."])
doc.add_heading("3.3 Panel administrativo",1)
add_bullets(["Indicadores de empleados activos, conexiones, publicaciones y participación.","Gráfica de actividad semanal y participación por departamento.","Registro de movimientos recientes.","Acciones rápidas para comunicados, invitaciones y reportes.","Menú preparado para empleados, publicaciones, roles y configuración."])

doc.add_heading("4. Flujos principales",0)
doc.add_heading("4.1 Inicio de sesión",1)
add_numbers(["El usuario ingresa correo y contraseña.","La interfaz comprueba que ambos campos estén completos.","En el prototipo, el correo determina la ruta de destino.","En producción, el servidor deberá validar contraseña, estado de cuenta y rol."])
doc.add_heading("4.2 Descubrimiento y match",1)
add_numbers(["El empleado abre Descubrir desde el menú lateral.","El sistema presenta perfiles compatibles según intereses y reglas de visibilidad.","El usuario puede pasar o indicar interés.","El like se registra como interacción pendiente.","Si existe interés recíproco, el estado cambia a MATCH.","El sistema crea una sala de chat asociada a la conexión."])
doc.add_heading("4.3 Publicaciones y comunicados",1)
add_numbers(["Un empleado redacta una publicación de hasta 280 caracteres.","Puede adjuntar imágenes, video o documentos.","El contenido aparece en el feed según permisos y visibilidad.","RR. HH. puede crear comunicados marcados como oficiales.","Las interacciones posteriores alimentan las métricas administrativas."])
doc.add_heading("4.4 Conversación",1)
add_numbers(["El usuario abre Mis conexiones o Mensajes.","Selecciona una conversación habilitada por match.","Cada mensaje se guarda con sala, emisor, fecha y estado de lectura.","Para tiempo real se recomienda Supabase Realtime o WebSockets."])

doc.add_heading("5. Modelo de datos",0)
doc.add_paragraph("El esquema PostgreSQL proporcionado cubre autenticación, estructura organizacional, matching, publicaciones y mensajería. La siguiente matriz resume el vínculo entre producto y base de datos.")
add_table(["Función","Tabla principal","Uso"],[
    ("Autenticación","usuarios_auth","Credenciales, estado, intentos y último acceso."),("Empleado","empleados","Nombre, puesto, rol y departamento."),("Organización","departamentos","Catálogo de áreas corporativas."),("Perfil social","perfiles_matching","Biografía, visibilidad y configuración."),("Intereses","intereses / perfil_intereses","Catálogo y afinidad por persona."),("Likes y matches","interacciones_matching","Emisor, receptor, decisión y estado."),("Feed","publicaciones","Contenido, autor, tipo y carácter oficial."),("Archivos","publicaciones_media","Adjuntos y orden de presentación."),("Chat","salas_chat / mensajes","Conversaciones y mensajes enviados.")],[1.5,2.0,3.2])
doc.add_heading("Reglas relevantes del esquema",1)
add_bullets(["Solo se aceptan correos del dominio @empresa.com.","Un usuario no puede interactuar consigo mismo.","Cada par emisor–receptor solo puede tener una interacción.","Las publicaciones tienen entre 1 y 280 caracteres.","Una sala puede relacionarse con una interacción de match.","Los mensajes no pueden estar vacíos."])
callout("SEGURIDAD", "Las credenciales de conexión, claves de servicio y contraseñas nunca deben guardarse en el frontend ni incorporarse al repositorio.","FFF0F0")

doc.add_heading("6. Ejecución y operación",0)
doc.add_heading("Requisitos",1)
add_bullets(["Node.js 18 o superior.","npm disponible en la terminal.","Navegador web moderno."])
doc.add_heading("Ejecución en desarrollo",1)
p=doc.add_paragraph(); r=p.add_run('cd "/Users/vivianatiradomejia/Downloads/Labsync-main 4/Nexo-corporativo"\nnpm install\nnpm run dev'); set_font(r,9,False,DARK,"Courier New")
doc.add_paragraph("Vite mostrará una dirección local como http://127.0.0.1:5174/. Debe abrirse esa dirección; abrir index.html mediante file:// produce una pantalla en blanco porque los módulos necesitan un servidor web.")
doc.add_heading("Compilación de producción",1)
p=doc.add_paragraph(); r=p.add_run("npm run build"); set_font(r,9,False,DARK,"Courier New")
doc.add_paragraph("El resultado se genera en la carpeta dist/. Para publicarlo, esa carpeta debe servirse mediante Apache, Nginx, Vercel, Netlify u otro servicio compatible con aplicaciones SPA.")

doc.add_heading("7. Estado actual",0)
doc.add_heading("Funciones disponibles",1)
add_bullets(["Tres rutas navegables y diseño responsive.","Validación básica del formulario de acceso.","Cambio entre Inicio y Descubrir.","Tarjetas con animación de interés y rotación de perfiles.","Feed, comunicados, eventos y recomendaciones demostrativas.","Dashboard administrativo y confirmación visual de borrador."])
doc.add_heading("Funciones pendientes",1)
add_bullets(["Autenticación real y recuperación de contraseña.","Conexión segura con PostgreSQL o Supabase.","Persistencia de publicaciones, likes, matches y mensajes.","Chat y notificaciones en tiempo real.","Protección de rutas por sesión y rol.","Administración real de empleados, departamentos y permisos.","Carga segura de multimedia y documentos.","Navegación móvil completa y pruebas de accesibilidad."])
callout("ESTADO DEL PRODUCTO", "La interfaz es un prototipo funcional de alta fidelidad. Sirve para validar experiencia y alcance, pero aún no debe utilizarse con datos reales de empleados.")

doc.add_heading("8. Hoja de ruta recomendada",0)
add_table(["Fase","Prioridad","Entregable"],[
    ("1. Fundamentos","Alta","Variables de entorno, cliente Supabase y migraciones verificadas."),("2. Identidad","Alta","Login real, sesión persistente, roles y rutas protegidas."),("3. Comunidad","Alta","Perfiles, intereses, publicaciones y comunicados persistentes."),("4. Conexiones","Alta","Likes recíprocos, matches, lista de conexiones y bloqueo."),("5. Conversación","Media","Chat en tiempo real, lectura y notificaciones."),("6. Administración","Media","CRUD de empleados, métricas reales y moderación."),("7. Calidad","Alta","Pruebas, accesibilidad, seguridad, privacidad y despliegue.")],[1.35,1.0,4.35])
doc.add_heading("Criterios mínimos antes de producción",1)
add_bullets(["Políticas de acceso a datos por usuario y rol.","Hash de contraseñas y gestión segura de sesiones.","Consentimiento y reglas de privacidad para perfiles y matching.","Moderación, denuncia, bloqueo y retención de contenido.","Validación de archivos, límites de almacenamiento y antivirus.","Pruebas automatizadas de los flujos críticos.","Monitoreo, respaldos y plan de recuperación."])
doc.add_heading("Conclusión",1)
doc.add_paragraph("Nexo ya cuenta con una dirección visual clara y una arquitectura frontend sencilla de extender. El siguiente objetivo debe ser sustituir los datos demostrativos por servicios reales, comenzando por identidad, autorización y políticas de seguridad. Después, el modelo entregado permite implementar matching, feed y chat de forma incremental sin rediseñar la experiencia principal.")

# Document metadata
props=doc.core_properties; props.title="Guía de Nexo Corporativo"; props.subject="Estructura, funcionamiento y hoja de ruta"; props.author="Nexo Corporativo"; props.keywords="Nexo, aplicación corporativa, arquitectura, matching, comunicación"
doc.save(OUT)
print(OUT)
