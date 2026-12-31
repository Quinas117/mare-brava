"""Ler e gravar .glb e trocar uma animação dentro deles, sem tocar no resto. Só precisa de numpy; serve golpes.py e quedas.py."""
import json,struct
def le_glb(f):
    d=open(f,'rb').read();n=struct.unpack('<I',d[12:16])[0];return json.loads(d[20:20+n]),d[20+n+8:]
def grava_glb(f,j,b):
    b+=b'\0'*(-len(b)%4);j['buffers'][0]['byteLength']=len(b);t=json.dumps(j,separators=(',',':')).encode();t+=b' '*(-len(t)%4)
    open(f,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(t)+len(b))+struct.pack('<I4s',len(t),b'JSON')+t+struct.pack('<I4s',len(b),b'BIN\0')+b)
def arruma(f,j,b):
    """grava, deitando fora os dados que já ninguém usa"""
    usa=set()
    for m in j.get('meshes',[]):
        for p in m['primitives']:usa|=set(p['attributes'].values())|({p['indices']} if 'indices' in p else set())
    for s in j.get('skins',[]):usa.add(s['inverseBindMatrices'])
    for a in j['animations']:
        for s in a['samplers']:usa|={s['input'],s['output']}
    usa=sorted(usa);na={i:k for k,i in enumerate(usa)};nv={};views=[];nb=bytearray();acs=[]
    for i in usa:
        a=dict(j['accessors'][i]);v=a['bufferView']
        if v not in nv:
            w=dict(j['bufferViews'][v]);o=w.get('byteOffset',0);nb.extend(b'\0'*(-len(nb)%4));w['byteOffset']=len(nb);nb.extend(b[o:o+w['byteLength']]);nv[v]=len(views);views.append(w)
        a['bufferView']=nv[v];acs.append(a)
    j['accessors'],j['bufferViews']=acs,views
    for m in j.get('meshes',[]):
        for p in m['primitives']:
            p['attributes']={k:na[x] for k,x in p['attributes'].items()}
            if 'indices' in p:p['indices']=na[p['indices']]
    for s in j.get('skins',[]):s['inverseBindMatrices']=na[s['inverseBindMatrices']]
    for a in j['animations']:
        for s in a['samplers']:s['input'],s['output']=na[s['input']],na[s['output']]
    grava_glb(f,j,bytes(nb))
def troca(f,novo,nb,nome):
    """põe a animação do ficheiro novo no lugar da que tem este nome, ou junta-a"""
    j,b=le_glb(f);b=bytearray(b[:j['buffers'][0]['byteLength']]);nos={n.get('name'):i for i,n in enumerate(j['nodes'])};an=novo['animations'][0];mapa={}
    def acc(i):
        if i not in mapa:
            a=dict(novo['accessors'][i]);v=novo['bufferViews'][a['bufferView']];b.extend(b'\0'*(-len(b)%4));o=v.get('byteOffset',0);j['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=v['byteLength']));b.extend(nb[o:o+v['byteLength']]);a['bufferView']=len(j['bufferViews'])-1;j['accessors'].append(a);mapa[i]=len(j['accessors'])-1
        return mapa[i]
    A=dict(name=nome,samplers=[dict(s,input=acc(s['input']),output=acc(s['output'])) for s in an['samplers']],channels=[dict(sampler=c['sampler'],target=dict(c['target'],node=nos[novo['nodes'][c['target']['node']]['name']])) for c in an['channels'] if novo['nodes'][c['target']['node']].get('name') in nos])
    k=[i for i,x in enumerate(j['animations']) if x['name']==nome]
    if k:j['animations'][k[0]]=A
    else:j['animations'].append(A)
    arruma(f,j,bytes(b))
