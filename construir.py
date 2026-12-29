#!/usr/bin/env python3
"""Construye el sitio de Capa Oculta en docs/. Uso: python3 construir.py
Cada edición es un archivo contenido/ediciones/N.json. No requiere instalar nada."""
import json,html,re,shutil,sys
from pathlib import Path
R=Path(__file__).parent;P=R/'plantilla';OUT=R/'docs'
C=json.loads((R/'contenido/config.json').read_text('utf8'))
URL='https://'+C['dominio'];SEC={'ia':'Derecho e IA','dp':'Protección de datos personales'}
MES='ene feb mar abr may jun jul ago sep oct nov dic'.split()
GR=[('Input','',r'^(Qué|PDF)'),('Capa oculta','h',r'^(Lo que|Estado|Alcance)'),('Output','o',r'^Por qué')]
e=lambda t:html.escape(t,quote=True)
def fecha(f):a,m,d=f.split('-');return f'{int(d)} {MES[int(m)-1]} {a}'
def plano(t):return html.unescape(re.sub(r'<[^>]+>','',t))
LOGO='<svg width="{0}" height="{0}" viewBox="0 0 160 160" aria-hidden="true"><rect width="160" height="160" rx="28" fill="#1C3157"/><g transform="translate(12 12) scale(.85)"><path d="M126 42A60 60 0 1 0 126 118" fill="none" stroke="#fff" stroke-width="15" stroke-linecap="round"/><circle cx="80" cy="80" r="26" fill="none" stroke="#7FD1C8" stroke-width="14"/></g></svg>'
MARCA='Capa <span class="lt">Oculta</span>'
def pagina(ruta,titulo,desc,cuerpo,activa=''):
    nav=''.join(f'<a href="{u}"{" class=sub" if k=="sus" else ""}{" aria-current=page" if k==activa else ""}>{t}</a>' for k,u,t in(('ini','/','Inicio'),('edi','/ediciones/','Ediciones'),('ace','/acerca/','Acerca de'),('sus','/suscribirse/','Suscribirse')))
    h=f'''<!DOCTYPE html>
<html lang="es-CL">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{URL}{ruta}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Capa Oculta"><meta property="og:locale" content="es_CL">
<meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{URL}{ruta}"><meta property="og:image" content="{URL}/portada.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/logo.svg" type="image/svg+xml">
<link rel="alternate" type="application/atom+xml" title="Capa Oculta" href="/feed.xml">
<link rel="stylesheet" href="/estilo.css">
</head>
<body>
<header><div class="wrap">
<a class="brand" href="/">{LOGO.format(34)}<span>{MARCA}</span></a>
<nav aria-label="Principal">{nav}</nav>
</div></header>
<main>
{cuerpo}
</main>
<footer><div class="wrap">
<div class="sig">{LOGO.format(40)}<div><b>{MARCA}</b><p>Una publicación de Christian Nicolai</p><p class="small">Abogado · Magíster en Derecho (LLM UC)<br>Diplomado en Derecho e Inteligencia Artificial (UC)<br>Diplomado en Propiedad Intelectual e Industrial (UC)</p></div></div>
<div><p>Ediciones preparadas y enviadas automáticamente con IA (Claude), sin revisión humana previa: revisa la fuente original antes de citar. Informa y resume; no es asesoría legal.</p><p><a href="/suscribirse/">Suscribirse</a> · <a href="/acerca/">Acerca de</a> · <a href="/privacidad/">Privacidad</a> · <a href="/feed.xml">RSS</a></p></div>
</div></footer>
</body>
</html>
'''
    h=re.sub(r'N° (?=\d)','N°\u00a0',h)
    f=OUT/(ruta.strip('/')+'/index.html' if ruta!='/404' else '404.html').lstrip('/');f.parent.mkdir(parents=True,exist_ok=True);f.write_text(h,'utf8')
def revisar(x,f):
    for k in('numero','fecha','esencial','piezas','estudiar'):assert k in x,f'{f}: falta "{k}"'
    for p in x['piezas']:
        assert p['seccion'] in SEC,f'{f}: sección desconocida {p["seccion"]}'
        assert re.match(r'https?://',p['enlace']),f'{f}: enlace no válido en "{p["titulo"]}"'
        n=[a for a,_ in p['parrafos']]
        for g,_,q in GR:assert any(re.match(q,a) for a in n),f'{f}: falta {g} en "{p["titulo"]}"'
        assert any(a.startswith('Lo que') for a in n),f'{f}: la capa oculta de "{p["titulo"]}" solo trae el alcance'
        assert all(any(re.match(q,a) for _,_,q in GR) for a in n),f'{f}: párrafo sin parte en "{p["titulo"]}"'
        for _,t in p['parrafos']:
            assert not re.search(r'<(?!/?a\b)[a-z!/]',t,re.I) and 'javascript:' not in t.lower(),f'{f}: HTML no permitido'
            m=re.search(r'\bLey \d{2}\.\d{3}',t);assert not m,f'{f}: escribir "Ley N°" en {m and m[0]}'
E=[]
for f in (R/'contenido/ediciones').glob('*.json'):
    x=json.loads(f.read_text('utf8'));revisar(x,f.name);E.append(x)
E.sort(key=lambda x:-x['numero']);assert len({x['numero'] for x in E})==len(E),'número repetido'
if OUT.exists():shutil.rmtree(OUT)
OUT.mkdir()
for f in('estilo.css','logo.svg','portada.png'):shutil.copy(P/f,OUT/f)
shutil.copytree(P/'fuentes',OUT/'fuentes')
(OUT/'CNAME').write_text(C['dominio']+'\n');(OUT/'.nojekyll').write_text('')
T=lambda n:(P/n).read_text('utf8')
u=lambda x:f'/ediciones/{x["numero"]}/'
def cuerpo_edicion(x):
    k=0;o=''
    for s,nom in SEC.items():
        o+=f'<h2 class="sh">{nom}</h2>';ps=[p for p in x['piezas'] if p['seccion']==s]
        if not ps:o+='<p>Esta vez no hubo piezas en esta sección.</p>'
        for p in ps:
            k+=1;o+=f'<div class="piece"><h3><a href="{e(p["enlace"])}">{k}. {e(p["titulo"])}</a></h3><p class="meta">{e(p["ficha"])}</p>'
            for g,c,q in GR:
                pp=[(a,b) for a,b in p['parrafos'] if re.match(q,a)]
                if pp:o+=f'<div class="io {c}"><span>{g}</span><div>'+''.join(f'<p><b>{e(a)}</b> {b}</p>' for a,b in pp)+'</div></div>'
            o+='</div>'
    return o
def estudiar(x):return f'<div class="study"><h2>Para estudiar</h2><p>{x["estudiar"]["lectura"]}</p><ol>'+''.join(f'<li>{q}</li>' for q in x['estudiar']['preguntas'])+'</ol></div>'
orden=lambda x:[p for s in SEC for p in x['piezas'] if p['seccion']==s]
D='Newsletter gratuito de derecho, inteligencia artificial y datos personales, desde Chile. Abrimos la red neuronal de la IA desde el derecho.'
L=E[0]
ult=f'<div class="k">Última edición · N° {L["numero"]} · {fecha(L["fecha"])}</div><h2>Lo esencial</h2><p>{re.split(r'\.\s+(?=[A-ZÁÉÍÓÚÑ¿“«])',L["esencial"])[0].rstrip(".")}.</p><ol>'+''.join(f'<li>{e(p["titulo"])}</li>' for p in orden(L))+f'</ol><a class="btn" href="{u(L)}">Leer la edición N° {L["numero"]}</a>'
car=''.join(f'<div class="card"><div class="k">N° {x["numero"]} · {fecha(x["fecha"])}</div><span><span class="tag">{SEC[p["seccion"]]}</span></span><h3><a href="{u(x)}">{e(p["titulo"])}</a></h3><p>{e(p["ficha"])}</p></div>' for x,p in [(x,p) for x in E for p in orden(x)][:6])
pagina('/','Capa Oculta · Derecho, IA y datos personales',D,T('inicio.html').replace('{{red}}',T('red.svg')).replace('{{ultima}}',ult).replace('{{piezas}}',car),'ini')
filas=''.join(f'<div class="row"><div><div class="n">N° {x["numero"]}</div><div class="d">{fecha(x["fecha"])}</div></div><div>'+''.join(f'<div class="it" data-s="{p["seccion"]}" style="margin-bottom:12px"><h3><a href="{u(x)}">{e(p["titulo"])}</a></h3><p><span class="tag">{SEC[p["seccion"]]}</span>{e(p["ficha"])}</p></div>' for p in orden(x))+'</div></div>' for x in E)
pagina('/ediciones/','Ediciones · Capa Oculta','Todas las ediciones de Capa Oculta, con filtro por derecho e IA y por protección de datos personales.',f'''<div class="band"><div class="wrap">
<h1 class="sec-t">Ediciones</h1>
<div class="filters" id="filtros" hidden><button type="button" data-f="" aria-pressed="true">Todas las piezas</button><button type="button" data-f="ia" aria-pressed="false">Derecho e IA</button><button type="button" data-f="dp" aria-pressed="false">Protección de datos</button></div>
<div class="list">{filas}</div>
<p class="note">Las ediciones N° 1 a 3 salieron por correo con el nombre anterior, Considerando. En el sitio, su capa oculta está ampliada respecto del correo.</p>
</div></div>
<script>{{const c=document.getElementById('filtros');c.hidden=false;c.addEventListener('click',v=>{{const b=v.target.closest('button');if(!b)return;for(const x of c.children)x.setAttribute('aria-pressed',x===b);for(const r of document.querySelectorAll('.row')){{let n=0;for(const i of r.querySelectorAll('.it')){{i.hidden=!!b.dataset.f&&i.dataset.s!==b.dataset.f;n+=!i.hidden}}r.hidden=!n}}}})}}</script>''','edi')
for i,x in enumerate(E):
    pr=E[i+1] if i+1<len(E) else None;nx=E[i-1] if i else None;n=x['numero']
    pagina(u(x),f'Capa Oculta N° {n} · {fecha(x["fecha"])}',plano(x['esencial'])[:220].rsplit(' ',1)[0]+'…',f'<div class="band"><div class="wrap"><article><div class="date">N° {n} · {fecha(x["fecha"])}</div><h1>Capa Oculta N° {n}</h1><div class="ess"><h2>Lo esencial</h2><p>{x["esencial"]}</p></div>{cuerpo_edicion(x)}{estudiar(x)}<p class="note">Esta edición informa y resume; no es asesoría legal. Preparada automáticamente con IA (Claude), sin revisión humana previa: revisa la fuente original antes de citar.</p><div class="pn"><span>'+(f'<a href="{u(pr)}">← N° {pr["numero"]} · {fecha(pr["fecha"])}</a>' if pr else '')+'</span><span>'+(f'<a href="{u(nx)}">N° {nx["numero"]} · {fecha(nx["fecha"])} →</a>' if nx else '')+'</span></div></article></div></div>','edi')
pagina('/acerca/','Acerca de · Capa Oculta','Qué es Capa Oculta, por qué se llama así, cómo se prepara y quién lo publica.',T('acerca.html'),'ace')
con=C['contacto'];pagina('/privacidad/','Política de privacidad · Capa Oculta','Qué datos se tratan al suscribirse a Capa Oculta, para qué y cómo ejercer tus derechos.',T('privacidad.html').replace('{{contacto}}',f'<a href="mailto:{e(con)}">{e(con)}</a>' if con else '[correo de contacto]'))
F,G=C['formulario_suscripcion'],C['formulario_baja']
panel=(f'<p><a class="btn" href="{e(F)}">Abrir el formulario</a></p><p>El formulario es de Google. Solo pide tu correo y, si quieres, tu nombre, y se usan según la <a href="/privacidad/">política de privacidad</a>.</p>' if F else '<p><b>La suscripción abre pronto.</b></p><p>Mientras tanto puedes leer todas las <a href="/ediciones/">ediciones</a> o seguirlas por <a href="/feed.xml">RSS</a>.</p>')+(f'<p>¿Quieres dejar de recibirlo? <a href="{e(G)}">Darme de baja</a>.</p>' if G else '')
pagina('/suscribirse/','Suscribirse · Capa Oculta','Recibe Capa Oculta por correo los lunes, miércoles y viernes. Es gratis.',f'''<div class="band soft"><div class="wrap subbox"><div>
<h1 class="sec-t">Recibe Capa Oculta por correo</h1>
<p>Tres ediciones por semana, lunes, miércoles y viernes, con lo más relevante en derecho e IA y en protección de datos personales. Gratis, y te puedes dar de baja cuando quieras.</p>
<p>También puedes leer todas las ediciones en este sitio, sin suscribirte.</p></div>
<div class="panel">{panel}</div></div></div>''','sus')
pagina('/404','Página no encontrada · Capa Oculta','Esta página no existe.','<div class="band"><div class="wrap"><article><h1>Esta capa no existe</h1><p>La dirección cambió o está mal escrita. Puedes volver al <a href="/">inicio</a> o buscar en las <a href="/ediciones/">ediciones</a>.</p></article></div></div>')
iso=lambda f:f+'T08:00:00-03:00'
(OUT/'feed.xml').write_text(f'<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="es-CL"><title>Capa Oculta</title><subtitle>{e(D)}</subtitle><link href="{URL}/"/><link rel="self" href="{URL}/feed.xml"/><id>{URL}/</id><updated>{iso(L["fecha"])}</updated><author><name>Christian Nicolai</name></author>'+''.join(f'<entry><title>Capa Oculta N° {x["numero"]} · {fecha(x["fecha"])}</title><link href="{URL}{u(x)}"/><id>{URL}{u(x)}</id><updated>{iso(x["fecha"])}</updated><summary>{e(plano(x["esencial"]))}</summary><content type="html">{e(cuerpo_edicion(x)+estudiar(x))}</content></entry>' for x in E[:20])+'</feed>\n','utf8')
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="utf-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{URL}{r}</loc></url>' for r in['/','/ediciones/','/acerca/','/suscribirse/','/privacidad/']+[u(x) for x in E])+'</urlset>\n')
(OUT/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n')
print(f'Listo: {len(E)} ediciones, última N° {L["numero"]}.')
for k in('contacto','formulario_suscripcion','formulario_baja'):
    if not C[k]:print('PENDIENTE en contenido/config.json:',k)
