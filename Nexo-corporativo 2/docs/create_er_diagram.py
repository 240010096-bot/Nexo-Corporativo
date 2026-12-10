from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

OUT = Path(__file__).parents[1] / "assets" / "report" / "diagrama_er_nexo.png"
W, H = 1800, 1180
img = Image.new("RGB", (W, H), "#F8F7FB")
d = ImageDraw.Draw(img)

def font(size, bold=False):
    base = "/System/Library/Fonts/Supplemental/Arial"
    return ImageFont.truetype(base + (" Bold.ttf" if bold else ".ttf"), size)

TITLE = font(42, True); SUB = font(21); HEAD = font(22, True); BODY = font(17)
purple = "#6552D9"; ink = "#17132A"; muted = "#6F6A7C"; line = "#9E96B1"

d.text((60, 38), "Nexo Corporativo · Diagrama Entidad–Relación", fill=ink, font=TITLE)
d.text((60, 92), "Modelo lógico derivado del DDL PostgreSQL · 11 tablas", fill=muted, font=SUB)

entities = {
 "usuarios_auth": (70,180,["PK usuario_id UUID","email UNIQUE","estado","ultimo_inicio_sesion"]),
 "departamentos": (70,430,["PK departamento_id","nombre UNIQUE","codigo_area UNIQUE"]),
 "empleados": (450,235,["PK/FK empleado_id","FK departamento_id","nombre · apellido","puesto · rol"]),
 "perfiles_matching": (830,125,["PK perfil_id","FK empleado_id UNIQUE","biografia","visibilidad_matching"]),
 "intereses": (1210,90,["PK interes_id","nombre UNIQUE","categoria"]),
 "perfil_intereses": (1210,325,["PK/FK perfil_id","PK/FK interes_id","nivel_afinidad"]),
 "interacciones_matching": (780,540,["PK interaccion_id","FK emisor_id","FK receptor_id","es_like · estado"]),
 "publicaciones": (450,645,["PK publicacion_id","FK autor_id","tipo_publicacion","contenido · es_oficial"]),
 "publicaciones_media": (70,850,["PK media_id","FK publicacion_id","url_archivo","tipo_medio · orden"]),
 "salas_chat": (1160,620,["PK sala_id","FK interaccion_id UNIQUE","es_grupo","nombre_grupo"]),
 "mensajes": (1160,880,["PK mensaje_id","FK sala_id","FK emisor_id","contenido · leido"]),
}

boxes={}
for name,(x,y,fields) in entities.items():
    width=340; height=64+len(fields)*29
    boxes[name]=(x,y,width,height)
    d.rounded_rectangle((x,y,x+width,y+height),radius=15,fill="white",outline="#D8D3E3",width=3)
    d.rounded_rectangle((x,y,x+width,y+50),radius=15,fill=purple)
    d.rectangle((x,y+35,x+width,y+50),fill=purple)
    d.text((x+16,y+12),name,fill="white",font=HEAD)
    for i,f in enumerate(fields):
        color=purple if f.startswith("PK") else ink
        d.text((x+16,y+62+i*29),f,fill=color,font=BODY)

def anchor(name, side):
    x,y,w,h=boxes[name]
    return {"l":(x,y+h//2),"r":(x+w,y+h//2),"t":(x+w//2,y),"b":(x+w//2,y+h)}[side]

def relation(a,sa,b,sb,label="1 : N"):
    p1=anchor(a,sa); p2=anchor(b,sb)
    mx=(p1[0]+p2[0])//2
    pts=[p1,(mx,p1[1]),(mx,p2[1]),p2]
    d.line(pts,fill=line,width=4,joint="curve")
    d.ellipse((p1[0]-5,p1[1]-5,p1[0]+5,p1[1]+5),fill=purple)
    d.polygon([(p2[0],p2[1]),(p2[0]-12,p2[1]-7),(p2[0]-12,p2[1]+7)],fill=purple)
    d.text((mx+6,(p1[1]+p2[1])//2-12),label,fill=muted,font=font(14,True))

relation("usuarios_auth","r","empleados","l","1 : 1")
relation("departamentos","r","empleados","l")
relation("empleados","r","perfiles_matching","l","1 : 1")
relation("perfiles_matching","r","perfil_intereses","l")
relation("intereses","b","perfil_intereses","t")
relation("empleados","r","interacciones_matching","l","1 : N (2 roles)")
relation("empleados","b","publicaciones","t")
relation("publicaciones","l","publicaciones_media","r")
relation("interacciones_matching","r","salas_chat","l","0..1 : 1")
relation("salas_chat","b","mensajes","t")
relation("empleados","b","mensajes","l")

d.text((70,1115),"PK = llave primaria   ·   FK = llave foránea   ·   Las relaciones reflejan ON DELETE del script DDL",fill=muted,font=SUB)
OUT.parent.mkdir(parents=True,exist_ok=True)
img.save(OUT,quality=95)
print(OUT)
