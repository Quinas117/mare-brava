# ------------------------------------------------ O Craque
c=Pessoa('craque',dict(gender=1,age=.52,muscle=.8,weight=.42,race=dict(african=.35,asian=.05,caucasian=.6)),dict(noseWidth=.35,noseHump=.4,chinWidth=.4,lips=.35,headWidth=.15,earSize=.2,cheekbones=.2),
  ['short01','eyebrow003','elvs_crude_t-shirt_male','shoes06'],.36,barba=.5,cabelo=(.06,.04,.03))
comuns(c,(.075,.05,.035))
cal=Pessoa.__new__(Pessoa)
tmp=Pessoa('tmpc',dict(gender=1,age=.52,muscle=.8,weight=.42,race=dict(african=.35,asian=.05,caucasian=.6)),dict(noseWidth=.35),['toigo_wool_pants'],.3)
sh=tmp.itens['toigo_wool_pants'];sh.parent=c.arm;sh.name='calcoes';sh.modifiers['arm'].object=c.arm;c.itens['calcoes']=sh
corta(sh,(0,0,.60),(0,0,-1))
def solto(co):return .004+.03*max(0,min(1,(.92-co.z)/.3))
afasta(sh,solto)
pinta(sh,S+'calcoes.png',lambda x,y,z:np.where((np.abs(y-.0)<.022)[:,None],[[.05,.17,.52]],[[.86,.87,.88]]),1024,'toigo_wool_pants.jpg');poe(sh,mat('tecido_calcoes',tex=S+'calcoes.png',rug=.85))
cam=c.itens['elvs_crude_t-shirt_male'];afasta(cam,lambda co:.006+.009*max(0,min(1,(co.z-1.36)/.04))+(.022*max(0,min(1,(1.12-co.z)/.2)) if abs(co.x)<.25 else 0))
for v in cam.data.vertices:
    if v.co.z<1.02 and abs(v.co.x)<.26:v.co.z-=.07*min(1,(1.02-v.co.z)/.08)

def pesos(ob,de,para):
    G={g.index:g.name for g in ob.vertex_groups};q=ob.vertex_groups[para]
    for v in ob.data.vertices:
        w=sum(g.weight for g in v.groups if G[g.group] in de)
        if w:
            q.add([v.index],w,'ADD')
            for n in de:ob.vertex_groups[n].remove([v.index])
pesos(cam,('thigh_l','thigh_r'),'pelvis')
def listas(x,y,z):
    b=(((z>1.17)&(z<1.245))|((z>1.03)&(z<1.10)))&(np.abs(x)<.235);return np.where(b[:,None],[[.88,.89,.9]],[[.035,.13,.5]])
pinta(cam,S+'camisola.png',listas,2048,'elvs_crude_t-shirt_male.jpg');poe(cam,mat('tecido_camisola',tex=S+'camisola.png',rug=.8))
mei=copia(c.pele,'meias');corta(mei,(0,0,.07),(0,0,-1));corta(mei,(0,0,.455),(0,0,1));afasta(mei,.008);corta(c.pele,(0,0,.43),(0,0,-1));mm=mei.modifiers.new('e','SOLIDIFY');mm.thickness=.006
pinta(mei,S+'meias.png',lambda x,y,z:np.where((z>.41)[:,None],[[.035,.13,.5]],[[.86,.87,.88]]),1024);poe(mei,mat('tecido_meias',tex=S+'meias.png',rug=.9))
poe(c.itens['shoes06'],mat('chuteiras',tex=imagem('shoes06.jpg'),rug=.4))
mm=cam.modifiers.new('e','SOLIDIFY');mm.thickness=.012;mm.offset=-1
for o in tmp.arm.children:bpy.data.objects.remove(o)
bpy.data.objects.remove(tmp.arm)
# ------------------------------------------------ Bola
def bola():
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1);o=bpy.context.object;o.name='bola';bm=bmesh.new();bm.from_mesh(o.data)
    bmesh.ops.bevel(bm,geom=bm.verts[:],offset=100/3,offset_type='PERCENT',segments=1,affect='VERTICES');bmesh.ops.dissolve_limit(bm,angle_limit=.01,verts=bm.verts,edges=bm.edges)
    for f in bm.faces:f.material_index=1 if len(f.verts)==5 else 0
    r=bmesh.ops.inset_individual(bm,faces=bm.faces[:],thickness=.012);base=bm.faces[:]
    for f in base:f.tag=f in set(r['faces'])
    bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=5,use_grid_fill=True);bmesh.ops.triangulate(bm,faces=bm.faces)
    bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.12],cuts=1);bmesh.ops.triangulate(bm,faces=bm.faces)
    for v in bm.verts:
        junta=any(f.tag for f in v.link_faces) if False else False;v.co=v.co.normalized()*.115
    bm.to_mesh(o.data);bm.free();o.data.materials.append(mat('couro_branco',cor=(.85,.84,.8),rug=.45));o.data.materials.append(mat('couro_azul',cor=(.02,.06,.25),rug=.45))
    for f in o.data.polygons:f.use_smooth=True
    return o
b=bola();b.location=(-.10,-.62,.115)
