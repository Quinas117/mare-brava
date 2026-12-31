"""Escreve os .import de realista/gente/: texturas comprimidas para a placa gráfica e modelos sem reduções automáticas
(os fios de cabelo têm largura zero no ficheiro e desapareciam). Correr antes de `godot --headless --import`."""
import os,re,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../realista/');G=R+'gente/'
def modelo(f):return open(G+f+'.import').read()
def escreve(f,t,**k):
    t=re.sub(r'uid=.*\n','',t);t=re.sub(r'path(\.s3tc)?=.*\n','',t);t=re.sub(r'(source_file=).*',rf'\1"res://realista/gente/{f}"',t);t=re.sub(r'dest_files=.*\n','',t);t=re.sub(r'metadata=\{.*?\n\}\n','',t,flags=re.S);t=re.sub(r'generator_parameters=\{.*?\n\}\n','',t,flags=re.S)
    for a,b in k.items():
        a=a.replace('__','/');assert re.search('^'+a+'=.*$',t,re.M),a;t=re.sub('^'+a+'=.*$',f'{a}={b}',t,flags=re.M)
    open(G+f+'.import','w').write(t)
for f in sorted(os.listdir(G)):
    if os.path.exists(G+f+'.import') and '--tudo' not in sys.argv:continue
    if f.endswith('_perto.glb'):escreve(f,modelo('craque_perto.glb'))
    elif f.endswith('.glb'):escreve(f,modelo('craque.glb'),meshes__generate_lods='false',meshes__create_shadow_meshes='false')
    elif f.endswith(('.png','.jpg')) :escreve(f,modelo('craque_pele.jpg'),compress__normal_map='1' if '_n.' in f else '2')
