#!/usr/bin/env python3
"""Convierte el correo enviado de una edición en contenido/ediciones/N.json.
Uso: python3 importar.py correo.json   (o un archivo .html con el cuerpo del correo)
Copia el texto tal cual; no resume ni corrige. No requiere instalar nada."""
import html,json,re,sys
from pathlib import Path
from urllib.parse import unquote
MES='ene feb mar abr may jun jul ago sep oct nov dic'.split()
SEC={'DERECHO E IA':'ia','PROTECCIÓN DE DATOS PERSONALES':'dp'}
def cuerpo(t):
    try:x=json.loads(t)
    except ValueError:return t
    def busca(v):
        if isinstance(v,dict):
            if isinstance(v.get('htmlBody'),str):return v['htmlBody']
            v=list(v.values())
        if isinstance(v,list):
            for w in v:
                r=busca(w)
                if r:return r
        if isinstance(v,str) and '"htmlBody"' in v:
            try:return busca(json.loads(v))
            except ValueError:pass
    r=busca(x);assert r,'el archivo no trae htmlBody'
    return r
def enlace(u):
    """Quita la redirección que Gmail agrega a los enlaces."""
    u=html.unescape(u);m=re.match(r'https?://www\.google\.com/url\?q=(.*?)(?:&(?:source|ust|usg|sa)=.*)?$',u)
    return unquote(m[1]) if m else u
def texto(t):return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',t))).strip()
def rico(t):
    """Deja solo texto y enlaces."""
    def tag(m):
        a=re.match(r'<a\b[^>]*href="([^"]*)"',m[0],re.I)
        if a:
            u=enlace(a[1]);assert re.match(r'https?://|mailto:',u),f'enlace no válido: {u}'
            return f'<a href="{html.escape(u)}">'
        return '</a>' if m[0].lower()=='</a>' else ''
    t=re.sub(r'<[^>]+>',tag,t)
    t=''.join(p if p.startswith('<') else html.escape(html.unescape(p),quote=False) for p in re.split(r'(<[^>]+>)',t))
    t=re.sub(r'\bLey (?=\d{1,2}\.\d{3})','Ley N° ',t)
    return re.sub(r'\s+',' ',t).strip()
def edicion(h):
    m=re.search(r'>\s*N°\s*(\d+)\s*·\s*(\d{1,2}) (\w{3}) (\d{4})\s*<',html.unescape(h));assert m,'no se encontró "N° X · D mmm AAAA"'
    x={'numero':int(m[1]),'fecha':f'{m[4]}-{MES.index(m[3].lower())+1:02d}-{int(m[2]):02d}'}
    m=re.search(r'Lo esencial</h2>\s*(.*?)<div',h,re.S);assert m,'no se encontró "Lo esencial"'
    x['esencial']=' '.join(rico(p) for p in re.findall(r'<p\b[^>]*>(.*?)</p>',m[1],re.S))
    ini,fin=m.end(1),h.index('Para estudiar</div>')
    sec=None;x['piezas']=[]
    for b in re.finditer(r'<div\b[^>]*>(.*?)</div>|<h3\b[^>]*>(.*?)</h3>|<p\b[^>]*>(.*?)</p>',h[ini:fin],re.S):
        if b[1] is not None:
            if texto(b[1]).upper() in SEC:sec=SEC[texto(b[1]).upper()];pz=None
        elif b[2] is not None:
            a=re.search(r'href="([^"]*)"',b[2]);assert a and sec,'pieza sin enlace o sin sección'
            pz={'seccion':sec,'titulo':re.sub(r'^\d+\.\s*','',texto(b[2])),'enlace':enlace(a[1]),'ficha':'','parrafos':[]};x['piezas'].append(pz)
        elif pz is not None:
            t=re.sub(r'^\s*<span\b[^>]*>\s*(?:Input|Capa oculta|Output)\s*</span>\s*(?:<br\s*/?>)?','',b[3],flags=re.I)
            r=re.match(r'\s*<b\b[^>]*>(.*?)</b>(.*)$',t,re.S)
            if not pz['ficha']:pz['ficha']=texto(t)
            elif r:pz['parrafos'].append([texto(r[1]),rico(r[2])])
            else:
                assert pz['parrafos'],f'párrafo sin etiqueta en "{pz["titulo"]}"';pz['parrafos'][-1][1]+=' '+rico(t)
    assert x['piezas'],'la edición no tiene piezas'
    f=h[fin:];f=f[:f.index('</ol>')]
    x['estudiar']={'lectura':' '.join(rico(p) for p in re.findall(r'<p\b[^>]*>(.*?)</p>',f,re.S)),'preguntas':[rico(p) for p in re.findall(r'<li\b[^>]*>(.*?)</li>',f,re.S)]}
    return x
if __name__=='__main__':
    x=edicion(cuerpo(Path(sys.argv[1]).read_text('utf8')))
    s=Path(__file__).parent/f'contenido/ediciones/{x["numero"]}.json'
    if s.exists():sys.exit(f'La edición N° {x["numero"]} ya está en el sitio; no se cambió nada.')
    s.write_text(json.dumps(x,ensure_ascii=False,indent=1)+'\n','utf8')
    print(f'Creada {s.name}: N° {x["numero"]}, {x["fecha"]}, {len(x["piezas"])} piezas.')
