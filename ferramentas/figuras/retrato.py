import sys;sys.argv=['x',sys.argv[1]];exec(open('/home/user/amostra/ferr/figuras.py').read())
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.use_denoising=False;s.render.resolution_x=s.render.resolution_y=432;s.render.film_transparent=True;s.view_settings.look='AgX - Medium High Contrast'
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;e=w.node_tree.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load('/home/user/src/skies/kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky_2k.hdr');w.node_tree.links.new(e.outputs[0],w.node_tree.nodes['Background'].inputs[0]);w.node_tree.nodes['Background'].inputs[1].default_value=1.2
L=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));L.data.energy=3.2;L.data.angle=.1;L.rotation_euler=(.8,.35,.2);s.collection.objects.link(L)
if Q=='padeira':
    for f,de in(('saia',0),('lenco',0)):
        a=np.asarray(Image.open(S+f+'.png').convert('RGB'),np.float32)/255;mx=a.max(2,keepdims=True);sat=(mx-a.min(2,keepdims=True))/(mx+1e-4);k=((sat-.45)/.15).clip(0,1);Image.fromarray(((a*(1-k)+mx*np.array([.06,.24,.72])/.62*k).clip(0,1)*255).astype(np.uint8)).save(S+f+'_azul.png')
    for m in bpy.data.materials:
        for n in m.node_tree.nodes if m.node_tree else []:
            if n.type=='TEX_IMAGE' and n.image.filepath.endswith(('saia.png','lenco.png')):n.image=bpy.data.images.load(n.image.filepath.replace('.png','_azul.png'))
        if m.name.startswith('linho_lenco2'):m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.02,.09,.45,1)
if Q=='craque':bola_o.location=(-.12,-.55,.115);ad.action=ac['atacar'];s.frame_set(8)
k=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(k);s.camera=k;k.location=(1.9,-4.2,1.5) if Q=='craque' else (-1.1,-4.4,1.6);A=(0,-.1,.93) if Q=='craque' else (-.14,-.1,1.0);k.rotation_euler=(Vector(A)-k.location).to_track_quat('-Z','Y').to_euler();k.data.lens=76 if Q=='craque' else 80
s.render.filepath=f'/home/user/amostra/figuras/carta_{Q}.png';bpy.ops.render.render(write_still=True)
