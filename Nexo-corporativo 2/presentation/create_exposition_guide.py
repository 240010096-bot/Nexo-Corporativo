from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path

ROOT=Path(__file__).parent
OUT=ROOT/"output/Guion_Exposicion_Nexo_Corporativo.docx"
doc=Document(); sec=doc.sections[0]
sec.top_margin=Inches(.72);sec.bottom_margin=Inches(.68);sec.left_margin=Inches(.82);sec.right_margin=Inches(.82)
INK="17132A"; PURPLE="6552D9"; CORAL="E86558"; MUTED="625D6E"; PALE="F4F1FB"; WHITE="FFFFFF"; LINE="D9D5E2"

styles=doc.styles
styles['Normal'].font.name='Aptos';styles['Normal'].font.size=Pt(10.5);styles['Normal'].font.color.rgb=RGBColor.from_string(INK)
styles['Normal'].paragraph_format.space_after=Pt(6);styles['Normal'].paragraph_format.line_spacing=1.12
for name,size,color in [('Title',27,INK),('Subtitle',14,MUTED),('Heading 1',19,INK),('Heading 2',14,PURPLE),('Heading 3',11.5,CORAL)]:
    s=styles[name];s.font.name='Aptos Display';s.font.size=Pt(size);s.font.bold=name!='Subtitle';s.font.color.rgb=RGBColor.from_string(color);s.paragraph_format.space_before=Pt(12);s.paragraph_format.space_after=Pt(6);s.paragraph_format.keep_with_next=True

def shade(c,color):
    p=c._tc.get_or_add_tcPr();e=p.find(qn('w:shd'))
    if e is None:e=OxmlElement('w:shd');p.append(e)
    e.set(qn('w:fill'),color)
def margins(c):
    p=c._tc.get_or_add_tcPr();m=p.first_child_found_in('w:tcMar')
    if m is None:m=OxmlElement('w:tcMar');p.append(m)
    for edge,val in [('top',100),('start',120),('bottom',100),('end',120)]:
        x=OxmlElement(f'w:{edge}');x.set(qn('w:w'),str(val));x.set(qn('w:type'),'dxa');m.append(x)
def table(headers,rows,widths):
    t=doc.add_table(rows=1,cols=len(headers));t.style='Table Grid';t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
    for i,h in enumerate(headers):
        c=t.rows[0].cells[i];c.width=Inches(widths[i]);c.text=h;shade(c,PURPLE);margins(c)
        for r in c.paragraphs[0].runs:r.font.color.rgb=RGBColor.from_string(WHITE);r.bold=True;r.font.size=Pt(9)
    for ri,row in enumerate(rows):
        cells=t.add_row().cells
        for i,v in enumerate(row):
            cells[i].width=Inches(widths[i]);cells[i].text=str(v);shade(cells[i],WHITE if ri%2==0 else PALE);margins(cells[i]);cells[i].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for r in cells[i].paragraphs[0].runs:r.font.size=Pt(9)
    doc.add_paragraph('')
def speech(text):
    p=doc.add_paragraph();p.paragraph_format.left_indent=Inches(.25);p.paragraph_format.right_indent=Inches(.15);p.paragraph_format.space_after=Pt(8)
    r=p.add_run(text);r.italic=True;r.font.color.rgb=RGBColor.from_string(MUTED)
def bullets(items):
    for x in items:doc.add_paragraph(x,style='List Bullet')
def new_page_heading(text):
    doc.paragraphs[-1].add_run().add_break(WD_BREAK.PAGE)
    spacer=doc.add_paragraph('')
    spacer.paragraph_format.space_after=Pt(0)
    spacer.paragraph_format.line_spacing=Pt(36)
    p=doc.add_heading(text,0)
    p.paragraph_format.space_before=Pt(36)
    return p

# Portada
p=doc.add_paragraph('NEXO CORPORATIVO',style='Subtitle');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph('')
p=doc.add_paragraph('Guion para la exposición',style='Title');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
p=doc.add_paragraph('Aplicación social corporativa, base de datos en la nube y administración de roles',style='Subtitle');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph('')
table(['Dato','Información'],[
('Duración','10 a 12 minutos'),('Participantes','5 integrantes'),('Demostraciones','Login correcto, login fallido y denegación Read-Only'),('Tecnologías','React, Supabase Auth, PostgreSQL y DBeaver')],[1.8,4.8])
doc.add_heading('Propósito del documento',1)
doc.add_paragraph('Este guion distribuye la presentación entre cinco integrantes. Cada sección incluye el contenido sugerido, una transición y los puntos que deben demostrarse. El texto sirve como apoyo; conviene explicarlo con naturalidad en lugar de leerlo palabra por palabra.')
doc.add_heading('Distribución',1)
table(['Integrante','Diapositivas','Tema','Tiempo'],[
('1','1 a 3','Problema, objetivo y funciones','2 min'),('2','4 y 5','Recorrido y autenticación','2 min'),('3','6 y 7','Modelo relacional e integridad','2 min'),('4','8 a 10','Roles y pruebas en DBeaver','3 min'),('5','11 y 12','Nube, arquitectura y conclusión','2 a 3 min')],[1.0,1.1,3.3,1.2])

new_page_heading('Integrante 1');doc.add_paragraph('Diapositivas 1 a 3  |  Presentación, problema, objetivo y funciones')
doc.add_heading('Diapositiva 1  Portada',1)
speech('Buenos días. Nuestro proyecto se llama Nexo Corporativo. Es una red social interna para empresas que combina funciones de descubrimiento por afinidad, publicaciones breves y comunicación corporativa. Los empleados pueden conocer compañeros con intereses similares, establecer conexiones, conversar y consultar comunicados oficiales. También mostraremos cómo usamos Supabase y PostgreSQL para manejar autenticación, información y permisos.')
doc.add_heading('Diapositiva 2  Problema y objetivo',1)
speech('El problema identificado es que los empleados suelen conocer únicamente a las personas de su departamento. Los comunicados también quedan repartidos entre correos, grupos y otras herramientas. Nuestro objetivo fue crear una aplicación privada donde los empleados puedan conectar por intereses, conversar y consultar información oficial desde un mismo lugar.')
doc.add_heading('Por qué se necesita una base en la nube',2)
speech('Nexo debe estar disponible para empleados ubicados en diferentes áreas y lugares. Una base local dependería de una computadora encendida y complicaría el acceso simultáneo. Supabase centraliza la información y permite que todos consulten los mismos datos mediante internet.')
doc.add_heading('Diapositiva 3  Funciones principales',1)
speech('Nexo permite descubrir empleados, enviar likes, generar un match cuando existe interés mutuo, conversar mediante salas privadas, publicar contenido y consultar comunicados oficiales. El match requiere la aceptación de ambas personas y los comunicados se distinguen de una publicación normal.')
doc.add_heading('Transición',2);speech('Mi compañero explicará cómo entra el usuario y cómo avanza desde el login hasta una conexión.')

new_page_heading('Integrante 2');doc.add_paragraph('Diapositivas 4 y 5  |  Recorrido del usuario y autenticación')
doc.add_heading('Diapositiva 4  Recorrido del empleado',1)
speech('El recorrido comienza en el login. Supabase Auth comprueba el correo y la contraseña. Cuando la cuenta es válida, la aplicación recupera el perfil con nombre, puesto y rol. Después, el empleado puede descubrir personas, enviar un like y obtener un match. Cuando existe interés mutuo puede crearse una sala de chat. Las rutas también están protegidas: un empleado entra a /app y ADMIN_RRHH puede entrar a /admin.')
doc.add_heading('Diapositiva 5  Login correcto e incorrecto',1)
speech('Cuando las credenciales son correctas, Supabase genera una sesión y el sistema recupera desde PostgreSQL el nombre y el rol. La pantalla muestra una bienvenida. Cuando la contraseña es incorrecta, no se crea la sesión y aparece la alerta Credenciales inválidas. Las contraseñas no se guardan en tablas públicas; Supabase Auth las administra de forma segura.')
doc.add_heading('Evidencias',2)
bullets(['Captura del acceso exitoso con nombre y rol.','Captura del acceso rechazado con la alerta roja.'])
doc.add_heading('Transición',2);speech('Para que estas funciones trabajen correctamente, organizamos la información en un modelo relacional.')

new_page_heading('Integrante 3');doc.add_paragraph('Diapositivas 6 y 7  |  Modelo relacional e integridad')
doc.add_heading('Diapositiva 6  Modelo relacional',1)
speech('La base tiene 11 tablas. usuarios_auth y empleados representan la identidad. perfiles_matching, intereses, perfil_intereses e interacciones_matching soportan el descubrimiento y los matches. publicaciones y publicaciones_media almacenan el feed. salas_chat y mensajes guardan las conversaciones. Las llaves foráneas mantienen conectadas estas entidades.')
doc.add_heading('Forma sencilla de explicar el diagrama',2)
bullets(['Identidad: usuarios, empleados y departamentos.','Afinidad: perfiles, intereses e interacciones.','Contenido: publicaciones y archivos.','Conversación: salas y mensajes.'])
doc.add_heading('Diapositiva 7  Integridad',1)
speech('PostgreSQL evita datos incorrectos. Las llaves primarias identifican registros y las llaves foráneas conservan las relaciones. CHECK limita la longitud de publicaciones y evita que una persona se dé like a sí misma. DEFAULT asigna fechas y estados. ENUM limita roles y tipos. Estas reglas se aplican a cualquier conexión, no solamente al frontend.')
doc.add_heading('Relación con la nube',2)
speech('Como la base está en Supabase, las mismas reglas se aplican a React, la API y DBeaver. Todos trabajan con una fuente central de información.')
doc.add_heading('Transición',2);speech('Además de proteger los datos, separamos los permisos según la función de cada usuario.')

new_page_heading('Integrante 4');doc.add_paragraph('Diapositivas 8 a 10  |  Roles PostgreSQL y pruebas en DBeaver')
doc.add_heading('Diapositiva 8  Dos niveles de roles',1)
speech('Existen roles de aplicación y roles de PostgreSQL. EMPLEADO, LIDER y ADMIN_RRHH controlan pantallas y funciones dentro de Nexo. Read-Only, Read-Write y Full Admin controlan operaciones directas sobre la base. ADMIN_RRHH no puede eliminar tablas y nexo_dba no necesita un perfil social.')
doc.add_heading('Diapositiva 9  Matriz de privilegios',1)
table(['Usuario','Rol','Permisos','Uso'],[
('nexo_auditor','Read-Only','SELECT','Auditoría y reportes'),('nexo_app_user','Read-Write','SELECT, INSERT, UPDATE, DELETE','Backend'),('nexo_dba','Full Admin','DML, CREATE, ALTER, DROP','Administración de public')],[1.4,1.2,2.2,1.8])
speech('Supabase reserva el superusuario real. Por eso nexo_dba representa el máximo nivel administrativo dentro del esquema public del proyecto.')
doc.add_heading('Diapositiva 10  Pruebas',1)
speech('En DBeaver creamos tres conexiones. nexo_auditor puede hacer SELECT, pero un INSERT devuelve permission denied. nexo_app_user ejecuta operaciones CRUD, pero no puede crear tablas. nexo_dba puede ejecutar CREATE, ALTER y DROP. Las pruebas temporales terminan con ROLLBACK para no dejar datos de prueba.')
doc.add_heading('Transición',2);speech('Para terminar, explicaremos por qué usamos una base en la nube y cómo protegemos la contraseña PostgreSQL.')

new_page_heading('Integrante 5');doc.add_paragraph('Diapositivas 11 y 12  |  Nube, arquitectura y conclusión')
doc.add_heading('Por qué la base en la nube es necesaria',1)
speech('Nexo está diseñada para varios empleados conectados al mismo tiempo. Todos deben consultar los mismos perfiles, publicaciones, matches, mensajes y comunicados. PostgreSQL en Supabase funciona como una fuente central. Cuando una persona publica, las demás pueden consultar el cambio. Cuando dos likes coinciden, el sistema puede detectar el match y crear una conversación.')
doc.add_heading('Ventajas',2)
bullets(['Disponibilidad desde distintas ubicaciones y dispositivos.','Información centralizada y actualizada.','Acceso simultáneo para varios empleados.','Autenticación, cifrado, roles y políticas RLS.','Administración remota mediante DBeaver o SQL Editor.','Capacidad de crecer sin instalar una base en cada dispositivo.'])
doc.add_heading('Diapositiva 11  Arquitectura segura',1)
speech('React envía las credenciales a Supabase Auth. Supabase valida la identidad y devuelve un token. React envía el token a la API privada. La API verifica la sesión y consulta PostgreSQL mediante nexo_app_user. La contraseña Read-Write vive únicamente en el servidor y nunca se expone en React.')
doc.add_heading('Diapositiva 12  Conclusión',1)
speech('Nexo combina una experiencia social corporativa con una base relacional en la nube. Supabase Auth administra la identidad, PostgreSQL mantiene relaciones e integridad y los roles separan las responsabilidades. Las evidencias muestran un login correcto, un login fallido y la denegación de un INSERT para Read-Only. Gracias por su atención.')

new_page_heading('Demostración final')
doc.add_heading('1  Login exitoso',1);bullets(['Abrir la aplicación.','Iniciar sesión con una cuenta confirmada.','Mostrar el nombre y rol recuperados.'])
doc.add_heading('2  Login fallido',1);bullets(['Cerrar sesión.','Usar un correo válido y una contraseña incorrecta.','Mostrar la alerta Credenciales inválidas.'])
doc.add_heading('3  Denegación Read-Only',1)
doc.add_paragraph('Desde la conexión nexo_auditor en DBeaver:')
p=doc.add_paragraph();r=p.add_run("SELECT current_user;\n\nINSERT INTO public.intereses (nombre, categoria)\nVALUES ('Prueba auditor', 'Prueba');");r.font.name='Courier New';r.font.size=Pt(9);r.font.color.rgb=RGBColor.from_string(PURPLE)
doc.add_paragraph('El resultado esperado es permission denied for table intereses.')
doc.add_heading('Recomendaciones',1)
bullets(['No mostrar contraseñas en capturas ni durante la exposición.','Tener abiertas la aplicación y las conexiones de DBeaver antes de comenzar.','Preparar capturas como respaldo si falla la conexión.','No leer todo el contenido; explicar la idea principal y utilizar ejemplos.'])

new_page_heading('Preguntas probables')
qa=[
('¿Por qué utilizaron Supabase?','Porque ofrece PostgreSQL administrado, autenticación y RLS en la misma plataforma, sin mantener un servidor físico propio.'),
('¿Por qué se necesita una base en la nube?','Porque varios empleados necesitan consultar y modificar la misma información desde diferentes dispositivos y ubicaciones.'),
('¿Cuál es la diferencia entre ADMIN_RRHH y nexo_dba?','ADMIN_RRHH controla funciones de la aplicación. nexo_dba administra PostgreSQL desde DBeaver.'),
('¿Por qué no guardan la contraseña en usuarios_auth?','Supabase Auth administra las contraseñas. La tabla pública conserva solamente la referencia y el estado.'),
('¿Por qué React no usa directamente nexo_app_user?','Porque su contraseña quedaría visible en el navegador. La API privada conserva esa credencial en el servidor.'),
('¿Cómo se genera un match?','Cuando existen interacciones de interés en ambos sentidos, el estado cambia a MATCH y puede crearse una sala.'),
('¿Por qué Full Admin no es un superusuario real?','Supabase reserva la administración total de la instancia. nexo_dba administra los objetos del esquema public.'),
('¿La aplicación funciona sin internet?','La interfaz podría abrir localmente, pero no podría autenticar ni sincronizar datos con los demás empleados.')]
for q,a in qa:
    doc.add_heading(q,2);doc.add_paragraph(a)

# Footer
for section in doc.sections:
    f=section.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    run=f.add_run('Nexo Corporativo  ·  Guion de exposición');run.font.size=Pt(8);run.font.color.rgb=RGBColor.from_string(MUTED)

OUT.parent.mkdir(parents=True,exist_ok=True)
doc.core_properties.title='Guion de exposición de Nexo Corporativo';doc.core_properties.author='Equipo Nexo'
doc.save(OUT)
print(OUT)
