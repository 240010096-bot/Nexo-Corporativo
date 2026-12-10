from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path

ROOT=Path(__file__).parents[1]
OUT=ROOT/"Reporte_Tecnico_Nexo_UPVE.docx"
ER=ROOT/"assets/report/diagrama_er_nexo.png"
PURPLE="6552D9"; DARK="17132A"; MUTED="676272"; SOFT="F0EDFF"; LINE="D8D3E3"; WHITE="FFFFFF"; RED="FFF0F0"; BLUE="EAF5FF"
doc=Document(); sec=doc.sections[0]
sec.page_width=Inches(8.5); sec.page_height=Inches(11); sec.top_margin=Inches(.78); sec.bottom_margin=Inches(.72); sec.left_margin=Inches(.82); sec.right_margin=Inches(.82); sec.header_distance=Inches(.3); sec.footer_distance=Inches(.35)

def font(run,size=10.5,bold=False,color=DARK,name="Aptos"):
    run.font.name=name; run.font.size=Pt(size); run.bold=bold; run.font.color.rgb=RGBColor.from_string(color)
    rf=run._element.get_or_add_rPr().rFonts; rf.set(qn("w:ascii"),name); rf.set(qn("w:hAnsi"),name)

normal=doc.styles["Normal"]; normal.font.name="Aptos"; normal.font.size=Pt(10.5); normal.font.color.rgb=RGBColor.from_string(DARK); normal.paragraph_format.space_after=Pt(6); normal.paragraph_format.line_spacing=1.16
for name,size,before,after,color in [("Title",29,0,10,DARK),("Subtitle",14,0,9,MUTED),("Heading 1",18,16,8,PURPLE),("Heading 2",14,12,6,DARK),("Heading 3",11.5,9,4,PURPLE)]:
    s=doc.styles[name]; s.font.name="Aptos Display"; s.font.size=Pt(size); s.font.bold=name!="Subtitle"; s.font.color.rgb=RGBColor.from_string(color); s.paragraph_format.space_before=Pt(before); s.paragraph_format.space_after=Pt(after); s.paragraph_format.keep_with_next=True
if "Kicker" not in doc.styles:
    s=doc.styles.add_style("Kicker",WD_STYLE_TYPE.PARAGRAPH); s.font.name="Aptos"; s.font.size=Pt(9); s.font.bold=True; s.font.color.rgb=RGBColor.from_string(PURPLE); s.paragraph_format.space_after=Pt(7)

def shade(cell,color):
    pr=cell._tc.get_or_add_tcPr(); el=pr.find(qn("w:shd"))
    if el is None: el=OxmlElement("w:shd"); pr.append(el)
    el.set(qn("w:fill"),color)
def cell_margins(cell):
    pr=cell._tc.get_or_add_tcPr(); mar=pr.first_child_found_in("w:tcMar")
    if mar is None: mar=OxmlElement("w:tcMar"); pr.append(mar)
    for edge,val in (("top",75),("start",120),("bottom",75),("end",120)):
        e=OxmlElement(f"w:{edge}"); e.set(qn("w:w"),str(val)); e.set(qn("w:type"),"dxa"); mar.append(e)
def set_cell(cell,text,bold=False,color=DARK,size=8.8):
    cell.text=""; p=cell.paragraphs[0]; p.paragraph_format.space_after=Pt(0); p.paragraph_format.line_spacing=1.06
    font(p.add_run(str(text)),size,bold,color); cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER; cell_margins(cell)
def widths(table,vals):
    table.autofit=False; table.alignment=WD_TABLE_ALIGNMENT.CENTER
    grid=table._tbl.tblGrid
    for c in list(grid): grid.remove(c)
    for v in vals:
        e=OxmlElement("w:gridCol"); e.set(qn("w:w"),str(int(v*1440))); grid.append(e)
    for row in table.rows:
        for i,c in enumerate(row.cells):
            c.width=Inches(vals[i]); w=c._tc.get_or_add_tcPr().find(qn("w:tcW")); w.set(qn("w:w"),str(int(vals[i]*1440))); w.set(qn("w:type"),"dxa")
def table(headers,rows,vals):
    t=doc.add_table(rows=1,cols=len(headers)); t.style="Table Grid"; widths(t,vals)
    tr=t.rows[0]._tr.get_or_add_trPr(); rep=OxmlElement("w:tblHeader"); rep.set(qn("w:val"),"true"); tr.append(rep)
    for i,h in enumerate(headers): set_cell(t.rows[0].cells[i],h,True,WHITE,9); shade(t.rows[0].cells[i],PURPLE)
    for rix,row in enumerate(rows):
        cs=t.add_row().cells
        for i,v in enumerate(row): set_cell(cs[i],v); shade(cs[i],WHITE if rix%2==0 else "F9F8FB")
    doc.add_paragraph().paragraph_format.space_after=Pt(1); return t
def bullets(items):
    for text in items:
        p=doc.add_paragraph(style="List Bullet"); p.paragraph_format.left_indent=Inches(.32); p.paragraph_format.first_line_indent=Inches(-.18); p.paragraph_format.space_after=Pt(3); font(p.add_run(text),10.2)
def numbers(items):
    for index,text in enumerate(items, start=1):
        p=doc.add_paragraph(); p.paragraph_format.left_indent=Inches(.38); p.paragraph_format.first_line_indent=Inches(-.2); p.paragraph_format.space_after=Pt(4); font(p.add_run(f"{index}.  {text}"),10.2)
def callout(label,text,fill=SOFT):
    t=doc.add_table(rows=1,cols=1); widths(t,[6.76]); c=t.cell(0,0); shade(c,fill); cell_margins(c); c.text=""; p=c.paragraphs[0]; p.paragraph_format.space_after=Pt(0); font(p.add_run(label+"  "),10,True,PURPLE); font(p.add_run(text),10)
    doc.add_paragraph().paragraph_format.space_after=Pt(1)
def code(text):
    t=doc.add_table(rows=1,cols=1); widths(t,[6.76]); c=t.cell(0,0); shade(c,"F5F3F8"); cell_margins(c); c.text=""; p=c.paragraphs[0]; p.paragraph_format.space_after=Pt(0); font(p.add_run(text),8.3,False,DARK,"Courier New"); doc.add_paragraph().paragraph_format.space_after=Pt(1)
def placeholder(title,detail):
    t=doc.add_table(rows=1,cols=1); widths(t,[6.76]); c=t.cell(0,0); shade(c,"FFF7E8"); cell_margins(c); c.text=""; p=c.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(20); p.paragraph_format.space_after=Pt(20); font(p.add_run(title+"\n"),11,True,"8A651C"); font(p.add_run(detail),9,False,"725F39")
def pagebreak(): doc.add_page_break()
def page_field(p):
    p.alignment=WD_ALIGN_PARAGRAPH.RIGHT; font(p.add_run("UPVE · NEXO  |  "),8,True,MUTED); f=OxmlElement("w:fldSimple"); f.set(qn("w:instr"),"PAGE"); p._p.append(f)

h=sec.header.paragraphs[0]; h.text="UNIVERSIDAD POLITÉCNICA DEL VALLE DEL ÉVORA  ·  BASES DE DATOS EN LA NUBE"; font(h.runs[0],7.5,True,MUTED)
page_field(sec.footer.paragraphs[0])

# Portada
p=doc.add_paragraph("UNIVERSIDAD POLITÉCNICA DEL VALLE DEL ÉVORA",style="Kicker"); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
for _ in range(2): doc.add_paragraph("")
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; font(p.add_run("✦"),34,True,PURPLE)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; font(p.add_run("Nexo Corporativo"),30,True,DARK,"Aptos Display")
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; font(p.add_run("Red social interna basada en Supabase y PostgreSQL"),15,False,MUTED,"Aptos Display")
doc.add_paragraph("")
table(["Dato académico","Información"],[
 ("Programa educativo","Licenciatura en Ingeniería en Tecnologías de la Información e Innovación Digital"),("Asignatura","Bases de Datos en la Nube · O-BDEN-3"),("Unidad","Unidad I · Bases de datos relacionales en la nube"),("Docente","M.G.T.I. César Octavio Altamirano González"),("Evidencia","Implementación y administración de una BD relacional en la nube"),("Fecha","6 de octubre de 2026")],[1.8,4.96])
doc.add_paragraph("")
table(["Integrante","Matrícula"],[("[NOMBRE COMPLETO 1]","[MATRÍCULA 1]"),("[NOMBRE COMPLETO 2]","[MATRÍCULA 2]"),("[NOMBRE COMPLETO 3]","[MATRÍCULA 3]"),("[NOMBRE COMPLETO 4]","[MATRÍCULA 4]"),("[NOMBRE COMPLETO 5]","[MATRÍCULA 5]")],[4.5,2.26])
callout("ANTES DE ENTREGAR", "Sustituir los cinco nombres y matrículas; insertar las capturas reales indicadas en amarillo; exportar este archivo a PDF.","FFF7E8")
pagebreak()

doc.add_heading("Resumen ejecutivo",0)
doc.add_paragraph("Nexo Corporativo es una plataforma social privada para empresas que combina descubrimiento de personas por afinidad, publicaciones breves, comunicados oficiales y mensajería. La solución utiliza una base relacional PostgreSQL administrada por Supabase, un frontend React y políticas de seguridad diferenciadas.")
doc.add_heading("Cumplimiento de la evidencia",1)
table(["Componente","Implementación"],[
 ("Modelo relacional","11 tablas con PK, FK, CHECK, DEFAULT y tipos ENUM."),("Nube","Proyecto Supabase PostgreSQL identificado por qfxuhiudxslodtjroewi."),("Seguridad","Roles Read-Only, Read-Write y Full-Admin-equivalente, además de RLS."),("Aplicación","Login React con Supabase Auth, registro, recuperación y rutas protegidas."),("Administración","Scripts ejecutables desde DBeaver y consultas de verificación.")],[2.0,4.76])
doc.add_heading("Contenido",1)
bullets(["1. Introducción y planteamiento del problema","2. Arquitectura y diseño relacional","3. Gestión de seguridad y roles","4. Integración con la aplicación de autenticación","5. Pruebas y evidencias","6. Conclusiones individuales y grupal","Anexos: scripts, matriz y guía de exposición"])

pagebreak(); doc.add_heading("1. Introducción y planteamiento del problema",0)
doc.add_heading("1.1 Contexto",1)
doc.add_paragraph("En organizaciones medianas y grandes, los empleados suelen relacionarse únicamente con su equipo inmediato. Esto limita el intercambio de conocimiento, dificulta la integración de nuevo personal y dispersa los comunicados entre correo, chats y herramientas no institucionales.")
doc.add_heading("1.2 Problema",1)
doc.add_paragraph("La empresa requiere un canal privado que permita descubrir compañeros con intereses comunes, establecer conexiones consentidas, conversar y consultar publicaciones o comunicados oficiales. Al manejar identidad laboral, relaciones sociales y mensajes, la solución necesita integridad referencial, control de acceso y trazabilidad.")
doc.add_heading("1.3 Objetivo general",1)
doc.add_paragraph("Diseñar e implementar una solución relacional en Supabase que soporte una comunidad corporativa, administre usuarios con privilegios diferenciados y valide credenciales reales desde una aplicación web.")
doc.add_heading("1.4 Objetivos específicos",1)
bullets(["Construir un modelo normalizado de al menos diez tablas.","Aplicar PK, FK, CHECK, DEFAULT y tipos controlados.","Crear perfiles PostgreSQL de lectura, operación y administración.","Implementar autenticación segura con Supabase Auth y RLS.","Demostrar login exitoso y fallido sin usar datos estáticos."])
doc.add_heading("1.5 Justificación de Supabase",1)
doc.add_paragraph("Supabase ofrece PostgreSQL administrado, autenticación, API REST, sesiones y Row Level Security. Esta combinación conserva las ventajas relacionales —consistencia, normalización y SQL— y reduce la carga operativa de desplegar infraestructura propia. La clave pública del frontend no sustituye la seguridad: las políticas RLS determinan qué puede consultar o modificar cada sesión.")

pagebreak(); doc.add_heading("2. Arquitectura y diseño relacional",0)
doc.add_heading("2.1 Arquitectura de la solución",1)
table(["Capa","Tecnología","Responsabilidad"],[
 ("Presentación","React + TypeScript + Vite","Login y experiencias de empleado/administrador."),("Cliente de datos","supabase-js","Sesiones, registro, recuperación y consultas autenticadas."),("Servicios","Supabase Auth/API","Identidad, tokens y API segura."),("Datos","PostgreSQL","Modelo relacional, restricciones, roles y RLS."),("Administración","DBeaver","DDL, usuarios, permisos, pruebas y diagrama E-R.")],[1.35,1.75,3.66])
doc.add_heading("2.2 Modelo entidad-relación",1)
doc.add_picture(str(ER),width=Inches(6.7)); p=doc.paragraphs[-1]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER
p=doc.add_paragraph("Figura 1. Modelo lógico de Nexo derivado del DDL PostgreSQL."); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.runs[0].italic=True; font(p.runs[0],8.5,False,MUTED)
callout("EVIDENCIA FINAL", "La rúbrica solicita un diagrama exportado directamente desde DBeaver. Esta figura es técnicamente equivalente, pero debe sustituirse por la exportación de DBeaver antes de entregar.","FFF7E8")

pagebreak(); doc.add_heading("2.3 Diccionario de tablas",0)
rows=[
 ("usuarios_auth","Credenciales lógicas y estado de cuenta.","usuario_id UUID","email UNIQUE; estado; intentos >= 0"),("departamentos","Catálogo organizacional.","departamento_id BIGINT","nombre/código UNIQUE; código 2–5 mayúsculas"),("empleados","Identidad institucional.","empleado_id UUID","FK auth/departamento; rol ENUM"),("perfiles_matching","Preferencias sociales.","perfil_id BIGINT","empleado UNIQUE; distancia 1–500"),("intereses","Catálogo de hobbies.","interes_id INT","nombre UNIQUE; categoría"),("perfil_intereses","Relación M:N perfil/interés.","perfil_id + interes_id","afinidad 1–5"),("interacciones_matching","Likes y matches.","interaccion_id BIGINT","emisor ≠ receptor; par UNIQUE"),("publicaciones","Feed corporativo.","publicacion_id BIGINT","contenido 1–280; tipo ENUM"),("publicaciones_media","Archivos adjuntos.","media_id BIGINT","FK publicación; orden > 0"),("salas_chat","Conversaciones.","sala_id BIGINT","interacción UNIQUE; grupo opcional"),("mensajes","Mensajería.","mensaje_id BIGINT","FK sala/emisor; contenido no vacío")]
table(["Tabla","Propósito","PK","Integridad principal"],rows,[1.45,2.0,1.35,1.96])
doc.add_heading("2.4 Integridad y normalización",1)
bullets(["Los catálogos evitan repetir departamentos e intereses.","Las relaciones M:N se resuelven mediante perfil_intereses.","ON DELETE CASCADE elimina dependencias sin dejar registros huérfanos.","Los ENUM controlan estados de cuenta, roles, publicaciones e interacción.","CHECK valida dominios, rangos y contenido antes de almacenar datos.","DEFAULT asigna fechas y estados iniciales de forma consistente."])

pagebreak(); doc.add_heading("2.5 Script DDL",0)
doc.add_paragraph("El DDL completo se entrega en database/01_schema.sql. El orden de ejecución recomendado es:")
numbers(["Crear los cinco tipos ENUM.","Crear usuarios_auth y departamentos.","Crear empleados y perfiles_matching.","Crear intereses y perfil_intereses.","Crear matching, publicaciones y multimedia.","Crear salas_chat y mensajes."])
code("CREATE TABLE publicaciones (\n  publicacion_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,\n  autor_id UUID NOT NULL REFERENCES empleados(empleado_id) ON DELETE CASCADE,\n  tipo_publicacion tipo_publicacion_enum DEFAULT 'POST_EMPLEADO' NOT NULL,\n  contenido TEXT NOT NULL,\n  es_oficial BOOLEAN DEFAULT FALSE NOT NULL,\n  creado_en TIMESTAMPTZ DEFAULT NOW() NOT NULL,\n  CONSTRAINT check_longitud_contenido CHECK (char_length(contenido) BETWEEN 1 AND 280)\n);")
doc.add_heading("Archivos SQL entregados",1)
table(["Archivo","Finalidad"],[("database/01_schema.sql","Esquema relacional completo."),("database/02_auth_and_rls.sql","Integración Auth, trigger de perfiles y políticas RLS."),("database/03_roles_and_permissions.sql","Tres perfiles de privilegio y usuarios de prueba."),("database/04_role_tests.sql","Pruebas positivas y negativas en DBeaver.")],[2.8,3.96])

pagebreak(); doc.add_heading("3. Gestión de seguridad y roles",0)
doc.add_heading("3.1 Principio de mínimo privilegio",1)
doc.add_paragraph("Cada actor recibe únicamente los permisos necesarios. Los usuarios de infraestructura se reservan para DBeaver y pruebas administrativas; el navegador nunca contiene contraseñas PostgreSQL ni service_role.")
doc.add_heading("3.2 Matriz de permisos",1)
table(["Rol","Usuario prueba","SELECT","INSERT","UPD.","DELETE","DDL"],[
 ("nexo_read_only","nexo_auditor","Sí","No","No","No","No"),("nexo_read_write","nexo_app_user","Sí","Sí","Sí","Sí","No"),("nexo_full_admin","nexo_dba","Sí","Sí","Sí","Sí","Sí*")],[1.45,1.45,.65,.65,.65,.65,.66])
doc.add_paragraph("* DDL total dentro del esquema public. Supabase administrado no concede SUPERUSER real; el aislamiento protege los esquemas internos de la plataforma.")
doc.add_heading("3.3 Creación de perfiles",1)
code("CREATE ROLE nexo_read_only NOLOGIN;\nCREATE ROLE nexo_read_write NOLOGIN;\nCREATE ROLE nexo_full_admin NOLOGIN;\n\nGRANT SELECT ON ALL TABLES IN SCHEMA public TO nexo_read_only;\nGRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO nexo_read_write;\nGRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO nexo_full_admin;")
doc.add_heading("3.4 Row Level Security",1)
doc.add_paragraph("RLS complementa los privilegios de tabla. Una sesión autenticada consulta su propio perfil; el rol de aplicación ADMIN_RRHH puede consultar información administrativa mediante una función SECURITY DEFINER que evita recursión de políticas.")
placeholder("CAPTURA PENDIENTE · ROLES EN DBEAVER","Insertar resultado de pg_roles y matriz de privilegios después de ejecutar database/03_roles_and_permissions.sql.")

pagebreak(); doc.add_heading("4. Integración con la aplicación de autenticación",0)
doc.add_heading("4.1 Configuración segura",1)
table(["Variable","Uso","Exposición"],[
 ("VITE_SUPABASE_URL","Endpoint público del proyecto.","Permitida en frontend"),("VITE_SUPABASE_ANON_KEY","Clave pública/publishable.","Permitida; limitada por RLS"),("Contraseña PostgreSQL","DBeaver y administración.","Prohibida en frontend"),("service_role","Procesos backend privilegiados.","Prohibida en frontend")],[2.1,2.45,2.21])
doc.add_heading("4.2 Flujo de autenticación",1)
numbers(["El usuario escribe un correo del dominio permitido y una contraseña de al menos ocho caracteres.","supabase-js envía las credenciales por HTTPS a Supabase Auth.","Auth valida el usuario y devuelve una sesión; la contraseña nunca llega a las tablas públicas.","La aplicación consulta empleados para recuperar nombre, puesto y rol.","ProtectedRoute permite /app y reserva /admin para ADMIN_RRHH.","Al cerrar sesión, Supabase elimina la sesión local y las rutas vuelven al login."])
doc.add_heading("4.3 Fragmento relevante",1)
code("const { data, error } = await supabase.auth.signInWithPassword({\n  email: email.trim().toLowerCase(),\n  password,\n});\nif (error) throw error;\n// AuthContext recupera empleados.rol y ProtectedRoute autoriza la ruta.")
doc.add_heading("4.4 Manejo de respuestas",1)
table(["Escenario","Respuesta visible"],[("Credencial correcta","Sesión válida, recuperación de nombre/rol y redirección según permisos."),("Credencial incorrecta","Acceso denegado y mensaje “Correo o contraseña incorrectos”."),("Correo no permitido","Validación local y trigger PostgreSQL rechazan el dominio."),("Cuenta sin confirmar","Mensaje para confirmar el enlace recibido por correo."),("Configuración incompleta","Alerta que solicita la clave pública de Supabase.")],[2.0,4.76])

doc.add_heading("5. Pruebas y evidencias",0)
doc.add_heading("5.1 Casos de prueba",1)
table(["ID","Prueba","Resultado esperado"],[
 ("AUTH-01","Correo y contraseña válidos","Bienvenida y acceso según rol."),("AUTH-02","Contraseña incorrecta","Alerta y permanencia en login."),("AUTH-03","Dominio no permitido","Registro rechazado."),("AUTH-04","Acceso directo a /admin como empleado","Redirección a /app."),("ROLE-01","SELECT con nexo_auditor","Operación permitida."),("ROLE-02","INSERT con nexo_auditor","Permiso denegado."),("ROLE-03","CRUD con nexo_app_user","Operaciones permitidas."),("ROLE-04","CREATE TABLE con nexo_app_user","Permiso denegado."),("ROLE-05","DDL en public con nexo_dba","Operación permitida.")],[.7,2.45,3.61])
placeholder("CAPTURA PENDIENTE · LOGIN EXITOSO","Usar una cuenta Gmail confirmada. La imagen debe mostrar el nombre y rol recuperados desde Supabase.")
placeholder("CAPTURA PENDIENTE · LOGIN FALLIDO","Intentar una contraseña incorrecta y capturar la alerta visible, sin mostrar contraseñas reales.")
placeholder("CAPTURA PENDIENTE · PRUEBAS DE ROLES","Mostrar en DBeaver un SELECT exitoso y una operación denegada para Read-Only.")
doc.add_heading("5.2 Resultado de compilación",1)
doc.add_paragraph("El proyecto React se verificó mediante npm run build. Vite completó la transformación y generación de dist/ sin errores de TypeScript ni de empaquetado.")

pagebreak(); doc.add_heading("6. Conclusiones",0)
doc.add_heading("6.1 Conclusión grupal",1)
doc.add_paragraph("El proyecto demostró que una solución social corporativa requiere coordinar identidad, integridad relacional y autorización. PostgreSQL permitió expresar reglas del negocio directamente en el esquema, mientras que Supabase redujo el esfuerzo de infraestructura. La separación entre roles PostgreSQL, roles de aplicación y políticas RLS fue esencial para evitar privilegios excesivos.")
doc.add_heading("6.2 Conclusiones individuales",1)
for i in range(1,6):
    doc.add_heading(f"Integrante {i} · [NOMBRE]",2)
    doc.add_paragraph("[Redactar de 80 a 120 palabras sobre: reto técnico atendido, aprendizaje sobre PostgreSQL/Supabase, contribución personal y mejora futura.]")
callout("REQUISITO ACADÉMICO", "Las conclusiones individuales deben ser escritas por cada integrante; no conviene presentar reflexiones genéricas generadas por una sola persona.","FFF7E8")

pagebreak(); doc.add_heading("Anexo A · Guía de demostración presencial",0)
table(["Tiempo","Responsable","Contenido"],[
 ("0:00–1:30","Integrante 1","Problema, objetivo y arquitectura."),("1:30–4:00","Integrante 2","Modelo relacional y diagrama E-R."),("4:00–6:30","Integrante 3","Roles y pruebas de permisos en DBeaver."),("6:30–9:00","Integrante 4","Login exitoso/fallido y rutas protegidas."),("9:00–11:00","Integrante 5","Resultados, seguridad y conclusiones."),("11:00–12:00","Equipo","Cierre y preparación para preguntas.")],[1.0,1.35,4.41])
doc.add_heading("Lista de verificación",1)
bullets(["Supabase y DBeaver abiertos antes de iniciar.","Tres conexiones guardadas: auditor, app y DBA.","Cuenta de autenticación confirmada y perfil creado.","Consultas de prueba preparadas sin contraseñas visibles.","Servidor React activo y URL comprobada.","Plan alterno: capturas del login y resultados SQL."])

pagebreak(); doc.add_heading("Anexo B · Archivos entregables",0)
table(["Entregable","Ubicación"],[
 ("Código fuente","Nexo-corporativo/src/"),("DDL","database/01_schema.sql"),("Auth y RLS","database/02_auth_and_rls.sql"),("Roles","database/03_roles_and_permissions.sql"),("Pruebas","database/04_role_tests.sql"),("Matriz","docs/MATRIZ_PERMISOS.md"),("Diagrama","assets/report/diagrama_er_nexo.png"),("Reporte editable","Reporte_Tecnico_Nexo_UPVE.docx")],[2.1,4.66])
doc.add_heading("Orden de instalación",1)
numbers(["Ejecutar 01_schema.sql.","Ejecutar 02_auth_and_rls.sql.","Ejecutar 03_roles_and_permissions.sql.","Asignar contraseñas privadas a los tres usuarios de prueba.","Ejecutar 04_role_tests.sql desde conexiones separadas.","Configurar .env.local y ejecutar npm run dev."])

props=doc.core_properties; props.title="Reporte técnico Nexo Corporativo"; props.subject="Unidad I · Bases de datos relacionales en la nube"; props.author="Equipo Nexo · UPVE"; props.keywords="Supabase, PostgreSQL, DBeaver, React, autenticación, roles"
doc.save(OUT); print(OUT)
