import bpy,math,random,os,re,sys
from mathutils import Vector,Matrix,Euler,noise
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.environ.get('JOURNEY_WORK') or HERE+'/.work'; LIB=ROOT+'/scans'
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene
def coll(name,hide=False):
    c=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    if hide: c.hide_render=c.hide_viewport=True
    return c
def link(o,c=None): (c or bpy.context.scene.collection).objects.link(o); return o
def cycles(w=1920,h=1080,samples=256,vol_steps=1.0,scale=100):
    s=bpy.context.scene; s.render.engine='CYCLES'; p=bpy.context.preferences.addons.get('cycles')
    if not p: bpy.ops.preferences.addon_enable(module='cycles'); p=bpy.context.preferences.addons['cycles']
    p=p.preferences; p.compute_device_type='METAL'; p.get_devices()
    for d in p.devices: d.use=d.type=='METAL'
    c=s.cycles; c.device='GPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.02
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.max_bounces=10; c.diffuse_bounces=4; c.glossy_bounces=4; c.transmission_bounces=8; c.volume_bounces=1; c.transparent_max_bounces=32
    c.sample_clamp_indirect=6; c.caustics_reflective=c.caustics_refractive=False; c.blur_glossy=1
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=scale; s.render.use_persistent_data=False
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    return s
def shoot(path,q=93):
    s=bpy.context.scene; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=q; s.render.filepath=path; bpy.ops.render.render(write_still=True)
# ---------- assets
_cache={}
def asset(i,pat='.*',no='geometry_nodes|geonodes'):
    key=(i,pat,no)
    if key in _cache: return _cache[key]
    p=f'{LIB}/{i}/{i}.blend'
    with bpy.data.libraries.load(p) as (a,b): b.objects=[n for n in a.objects if re.search(pat,n) and not re.search(no,n)]
    obs=[o for o in b.objects if o and o.type=='MESH']; _cache[key]=obs; return obs
def inst(o,loc=(0,0,0),rot=(0,0,0),s=1,c=None):
    n=o.copy(); n.parent=None; n.matrix_world=Matrix.LocRotScale(Vector(loc),Euler(rot),Vector((s,s,s)) if not hasattr(s,'__len__') else Vector(s)); link(n,c); return n
def srccoll(name,obs):
    c=bpy.data.collections.new(name)
    for o in obs:
        n=o.copy(); n.parent=None; n.location=(0,0,0); n.rotation_euler=(0,0,0); n.scale=(1,1,1); c.objects.link(n)
    return c
def scatter(name,obs,pts,c=None):
    """pts: list of (loc, rot euler, scale, idx)"""
    if not pts: return
    src=srccoll(name+'_src',obs); me=bpy.data.meshes.new(name); me.from_pydata([p[0] for p in pts],[],[]); 
    a=me.attributes.new('r','FLOAT_VECTOR','POINT'); b=me.attributes.new('s','FLOAT_VECTOR','POINT'); k=me.attributes.new('k','INT','POINT')
    a.data.foreach_set('vector',[x for p in pts for x in p[1]]); b.data.foreach_set('vector',[x for p in pts for x in ((p[2],)*3 if not hasattr(p[2],'__len__') else p[2])]); k.data.foreach_set('value',[p[3]%len(obs) for p in pts])
    o=link(bpy.data.objects.new(name,me),c); g=bpy.data.node_groups.new(name,'GeometryNodeTree')
    g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N=g.nodes; L=g.links; I=N.new('NodeGroupInput'); O=N.new('NodeGroupOutput'); ci=N.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value=src; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True
    ip=N.new('GeometryNodeInstanceOnPoints'); ip.inputs['Pick Instance'].default_value=True
    def at(nm,t):
        n=N.new('GeometryNodeInputNamedAttribute'); n.data_type=t; n.inputs['Name'].default_value=nm; return next(x for x in n.outputs if x.enabled and x.name=='Attribute')
    L.new(I.outputs[0],ip.inputs['Points']); L.new(ci.outputs[0],ip.inputs['Instance']); L.new(at('k','INT'),ip.inputs['Instance Index'])
    e=N.new('FunctionNodeEulerToRotation'); L.new(at('r','FLOAT_VECTOR'),e.inputs[0]); L.new(e.outputs[0],ip.inputs['Rotation']); L.new(at('s','FLOAT_VECTOR'),ip.inputs['Scale']); L.new(ip.outputs[0],O.inputs[0])
    m=o.modifiers.new('s','NODES'); m.node_group=g; return o
# ---------- materials
def img(p,data=False):
    i=bpy.data.images.load(p,check_existing=True)
    if data: i.colorspace_settings.name='Non-Color'
    return i
class M:
    def __init__(s,name,**k):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.N=s.t.nodes; s.L=s.t.links; s.b=next(n for n in s.N if n.type=='BSDF_PRINCIPLED'); s.out=next(n for n in s.N if n.type=='OUTPUT_MATERIAL')
        for a,v in k.items(): s.b.inputs[a.replace('_',' ')].default_value=v
    def n(s,t,**k):
        x=s.N.new(t)
        for a,v in k.items():
            if a.startswith('i_'): x.inputs[a[2:].replace('_',' ')].default_value=v
            else: setattr(x,a,v)
        return x
    def lk(s,a,b): s.L.new(a,b)
    def tex(s,id,scale=1,box=False,coord='UV',bump=.0,normal=1.0,tint=None,hsv=None,disp=0):
        d=f'{LIB}/tex/{id}/'; f=lambda n: next((d+n+e for e in ('.jpg','.png') if os.path.exists(d+n+e)),None)
        tc=s.n('ShaderNodeTexCoord'); mp=s.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3 if not hasattr(scale,'__len__') else scale; s.lk(tc.outputs[coord],mp.inputs[0])
        def T(n,data):
            p=f(n)
            if not p: return None
            x=s.n('ShaderNodeTexImage'); x.image=img(p,data)
            if box: x.projection='BOX'; x.projection_blend=.25
            s.lk(mp.outputs[0],x.inputs[0]); return x.outputs[0]
        c=T('diff',False)
        if hsv: h=s.n('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value,h.inputs['Saturation'].default_value,h.inputs['Value'].default_value=hsv; s.lk(c,h.inputs['Color']); c=h.outputs[0]
        if tint: x=s.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); x.inputs[0].default_value=1; s.lk(c,x.inputs[6]); x.inputs[7].default_value=(*tint,1); c=x.outputs[2]
        r=T('rough',True); nn=None
        if f('nor'): nm=s.n('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=normal; s.lk(T('nor',True),nm.inputs['Color']); nn=nm.outputs[0]
        h=T('disp',True) if (bump or disp) else None
        if h and bump: bp=s.n('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.03; s.lk(h,bp.inputs['Height']); nn and s.lk(nn,bp.inputs['Normal']); nn=bp.outputs[0]
        return c,r,nn,h
    def use(s,c,r=None,n=None): 
        s.lk(c,s.b.inputs['Base Color']); r and s.lk(r,s.b.inputs['Roughness']); n and s.lk(n,s.b.inputs['Normal']); return s
def emit(name,col,st): m=M(name); m.b.inputs['Emission Color'].default_value=(*col,1); m.b.inputs['Emission Strength'].default_value=st; m.b.inputs['Base Color'].default_value=(0,0,0,1); return m.m
def world(hdri,rot=0,st=1.0,cam=None,sat=1.0,tint=None):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; N=w.node_tree.nodes; L=w.node_tree.links; bg=next(n for n in N if n.type=='BACKGROUND'); o=next(n for n in N if n.type=='OUTPUT_WORLD')
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,math.radians(rot)); e=N.new('ShaderNodeTexEnvironment'); e.image=img(hdri); L.new(tc.outputs['Generated'],mp.inputs[0]); L.new(mp.outputs[0],e.inputs[0])
    hs=N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; L.new(e.outputs[0],hs.inputs['Color'])
    if tint:
        tm=N.new('ShaderNodeMix'); tm.data_type='RGBA'; tm.blend_type='MULTIPLY'; tm.inputs[0].default_value=1; tm.inputs[7].default_value=(*tint,1); L.new(hs.outputs[0],tm.inputs[6]); hs=tm; hso=tm.outputs[2]
    else: hso=hs.outputs[0]
    L.new(hso,bg.inputs[0]); bg.inputs[1].default_value=st
    if cam is not None:
        b2=N.new('ShaderNodeBackground'); L.new(hso,b2.inputs[0]); b2.inputs[1].default_value=cam; mx=N.new('ShaderNodeMixShader'); lp=N.new('ShaderNodeLightPath'); L.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); L.new(bg.outputs[0],mx.inputs[1]); L.new(b2.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0])
    return w
def sun(direction,st=4,col=(1,.86,.66),ang=.6):
    l=bpy.data.lights.new('sun','SUN'); l.energy=st; l.color=col; l.angle=math.radians(ang); o=link(bpy.data.objects.new('sun',l)); o.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler(); return o
def lamp(loc,e,col,r=.05,kind='POINT',size=1,look=None):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=col
    if kind=='AREA': l.size=size
    else: l.shadow_soft_size=r
    o=link(bpy.data.objects.new('l',l)); o.location=loc
    if look: o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def fog(size,loc,dens,col=(1,1,1),aniso=.5,grad=None,noise_scale=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=size; o.name='fog'; m=bpy.data.materials.new('fog'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.clear(); out=N.new('ShaderNodeOutputMaterial'); v=N.new('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value=(*col,1); v.inputs['Anisotropy'].default_value=aniso; v.inputs['Density'].default_value=dens; L.new(v.outputs[0],out.inputs['Volume'])
    if grad or noise_scale:
        g=N.new('ShaderNodeNewGeometry'); src=None
        if grad:
            sp=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],sp.inputs[0]); mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=grad[0]; mr.inputs[2].default_value=grad[1]; mr.inputs[3].default_value=dens; mr.inputs[4].default_value=dens*grad[2]; L.new(sp.outputs[2],mr.inputs[0]); src=mr.outputs[0]
        if noise_scale:
            nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=noise_scale; nz.inputs['Detail'].default_value=4; L.new(g.outputs['Position'],nz.inputs['Vector']); r2=N.new('ShaderNodeMapRange'); r2.inputs[1].default_value=.35; r2.inputs[2].default_value=.7; r2.inputs[3].default_value=.15; r2.inputs[4].default_value=1.8; L.new(nz.outputs[0],r2.inputs[0]); mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L.new(r2.outputs[0],mu.inputs[0])
            if src: L.new(src,mu.inputs[1])
            else: mu.inputs[1].default_value=dens
            src=mu.outputs[0]
        L.new(src,v.inputs['Density'])
    o.data.materials.append(m); return o
def camera(loc,look,lens=35,fstop=None,focus=None,shift=(0,0)):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.shift_x,c.shift_y=shift; c.clip_end=20000; o=link(bpy.data.objects.new('c',c)); o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=o
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus
    return o
def grid(name,x0,x1,y0,y1,step,fn,c=None):
    nx=int((x1-x0)/step)+1; ny=int((y1-y0)/step)+1; v=[(x0+i*step,y0+j*step,fn(x0+i*step,y0+j*step)) for j in range(ny) for i in range(nx)]; fa=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],fa); me.polygons.foreach_set('use_smooth',[True]*len(fa)); uv=me.uv_layers.new(); uv.data.foreach_set('uv',[c for l in me.loops for c in (v[l.vertex_index][0],v[l.vertex_index][1])]); return link(bpy.data.objects.new(name,me),c)
def fbm(x,y,s=1,o=4,z=0): return noise.fractal(Vector((x*s,y*s,z)),1,2,o)
def explorer(loc,rot=0,pose='lantern',coat=None,c=None):
    p=f'{ROOT}/blend/explorer_{pose}.blend'
    with bpy.data.libraries.load(p) as (a,b): b.objects=list(a.objects)
    e=bpy.data.objects.new('explorer',None); link(e,c); e.location=loc; e.rotation_euler=(0,0,rot)
    for o in b.objects:
        link(o,c); 
        if not o.parent: o.parent=e
    if coat:
        for m in bpy.data.materials:
            if m.name.startswith('coat'):
                for n in m.node_tree.nodes:
                    if n.label=='tint': n.inputs[7].default_value=(*coat,1)
    return e

# ---------- built things
def tube(name,segs,r,mat,c=None,sides=6):
    """segs: list of (a,b[,r])"""
    V=[];F=[]
    for sg in segs:
        a,b=Vector(sg[0]),Vector(sg[1]); rr=sg[2] if len(sg)>2 else r; d=(b-a).normalized(); u=d.orthogonal().normalized(); v=d.cross(u); n=len(V)
        for p in (a,b): V+= [p+(u*math.cos(2*math.pi*i/sides)+v*math.sin(2*math.pi*i/sides))*rr for i in range(sides)]
        F+=[(n+i,n+(i+1)%sides,n+sides+(i+1)%sides,n+sides+i) for i in range(sides)]+[tuple(n+i for i in reversed(range(sides))),tuple(n+sides+i for i in range(sides))]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); o=link(bpy.data.objects.new(name,me),c); me.materials.append(mat); return o
def boxes(name,L,mat,c=None,uvm=None):
    """L: (cx,cy,z0,w,d,h,rot)"""
    V=[];F=[];U=[]; r=random.Random(len(L))
    for b in L:
        cx,cy,z0,w,d,h=b[:6]; ro=b[6] if len(b)>6 else 0; n=len(V); co,si=math.cos(ro),math.sin(ro); P=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
        for z in (z0,z0+h): V+=[(cx+x*co-y*si,cy+x*si+y*co,z) for x,y in P]
        ou,ov=r.randrange(500),r.randrange(500)
        for i in range(4):
            j=(i+1)%4; F.append((n+i,n+j,n+4+j,n+4+i)); l=w if i%2==0 else d; U+=[(ou+i*40,ov),(ou+i*40+l,ov),(ou+i*40+l,ov+h),(ou+i*40,ov+h)]
        F.append((n+4,n+5,n+6,n+7)); U+=[(.01,.01)]*4
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); uv=me.uv_layers.new(); uv.data.foreach_set('uv',[x for u in U for x in u]); me.materials.append(mat); return link(bpy.data.objects.new(name,me),c)
def windows(name,wall=(.05,.055,.07),lit=.45,st=6,wx=3.0,wz=3.3,fx=(.18,.82),fz=(.25,.8),cols=((1,.62,.28),(1,.80,.55),(.65,.85,1)),glass=.12,seed=0):
    m=M(name,Roughness=.7); N,L=m.N,m.L; uv=m.n('ShaderNodeUVMap'); sp=m.n('ShaderNodeSeparateXYZ'); m.lk(uv.outputs[0],sp.inputs[0])
    def mt(op,a,b=None):
        x=m.n('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: m.lk(v,x.inputs[i])
        return x.outputs[0]
    u=mt('DIVIDE',sp.outputs[0],wx); v=mt('DIVIDE',sp.outputs[1],wz); fu,fv=mt('FRACT',u),mt('FRACT',v); win=mt('MULTIPLY',mt('MULTIPLY',mt('GREATER_THAN',fu,fx[0]),mt('LESS_THAN',fu,fx[1])),mt('MULTIPLY',mt('GREATER_THAN',fv,fz[0]),mt('LESS_THAN',fv,fz[1])))
    cb=m.n('ShaderNodeCombineXYZ'); m.lk(mt('FLOOR',u),cb.inputs[0]); m.lk(mt('FLOOR',v),cb.inputs[1]); cb.inputs[2].default_value=seed; wn=m.n('ShaderNodeTexWhiteNoise',noise_dimensions='3D'); m.lk(cb.outputs[0],wn.inputs['Vector']); sc=m.n('ShaderNodeSeparateColor'); m.lk(wn.outputs['Color'],sc.inputs[0])
    on=mt('MULTIPLY',win,mt('LESS_THAN',sc.outputs[0],lit)); cr=m.n('ShaderNodeValToRGB'); cr.color_ramp.interpolation='CONSTANT'; e=cr.color_ramp.elements; e[0].color=(*cols[0],1); e[1].color=(*cols[1],1); e[1].position=.45; e2=e.new(.82); e2.color=(*cols[2],1); m.lk(sc.outputs[1],cr.inputs[0])
    m.lk(cr.outputs[0],m.b.inputs['Emission Color']); m.lk(mt('MULTIPLY',mt('MULTIPLY',on,st),mt('ADD',mt('MULTIPLY',sc.outputs[2],.9),.2)),m.b.inputs['Emission Strength'])
    mx=m.n('ShaderNodeMix',data_type='RGBA'); m.lk(win,mx.inputs[0]); mx.inputs[6].default_value=(*wall,1); mx.inputs[7].default_value=(.01,.012,.016,1); m.lk(mx.outputs[2],m.b.inputs['Base Color']); ro=m.n('ShaderNodeMix'); m.lk(win,ro.inputs[0]); ro.inputs[2].default_value=.75; ro.inputs[3].default_value=glass; m.lk(ro.outputs[0],m.b.inputs['Roughness']); return m.m
def steel(name='steel',col=(.42,.45,.47),rough=.5,rust=.35):
    m=M(name,Metallic=.85,Roughness=rough); nz=m.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.4; nz.inputs['Detail'].default_value=9; g=m.n('ShaderNodeNewGeometry'); m.lk(g.outputs['Position'],nz.inputs['Vector']); r=m.n('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.40+.0; e[0].color=(.13,.055,.025,1); e[1].position=.40+rust*.4; e[1].color=(*col,1); m.lk(nz.outputs[0],r.inputs[0]); m.lk(r.outputs[0],m.b.inputs['Base Color']); return m.m
def lattice(name,base,top,w0,w1,n,mat,r=.05,axis=None,brace=.6):
    """square lattice mast from base to top"""
    a,b=Vector(base),Vector(top); d=(b-a).normalized(); u=(Vector((0,1,0)) if abs(d.y)<.9 else Vector((1,0,0))).cross(d).normalized(); v=d.cross(u); S_=[]
    def ring(t): c=a.lerp(b,t); w=(w0+(w1-w0)*t)/2; return [c+u*x*w+v*y*w for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
    pr=ring(0)
    for i in range(1,n+1):
        nx=ring(i/n)
        for k in range(4): j=(k+1)%4; S_+= [(pr[k],nx[k],r),(nx[k],nx[j],r*brace),(pr[k],nx[j],r*brace),(pr[j],nx[k],r*brace)]
        pr=nx
    return tube(name,S_,r,mat)
def ui(html,name,w,h):
    import subprocess
    p=f'{ROOT}/blend/{name}'; open(p+'.html','w').write('<style>*{margin:0;box-sizing:border-box}body{width:%dpx;height:%dpx;overflow:hidden;font-family:"Helvetica Neue",Arial,sans-serif}</style>'%(w,h)+html); subprocess.run(['/bin/bash',HERE+'/shot.sh',p+'.html',p+'.jpg',str(w),str(h),'1','95']); return p+'.jpg'
def screen(name,im,st=3,rough=.12):
    m=M(name,Roughness=rough); m.b.inputs['Base Color'].default_value=(.01,.01,.012,1); t=m.n('ShaderNodeTexImage'); t.image=img(im); m.lk(t.outputs[0],m.b.inputs['Emission Color']); m.b.inputs['Emission Strength'].default_value=st; return m.m
def panel(loc,rot,w,h,mat):
    bpy.ops.mesh.primitive_plane_add(size=1); o=bpy.context.object; o.location=loc; o.rotation_euler=rot; o.scale=(w,h,1); o.data.materials.append(mat); return o
def finish(out,exp=0,t0=None):
    bpy.context.scene.view_settings.exposure=exp; shoot(out); print('rendered',flush=True)

def recolor(obs,h=.5,s=1,v=1,tint=None,tag='rc',only='.'):
    seen={}; out=[]
    for o in obs:
        n=o.copy(); n.data=o.data.copy()
        for i,m in enumerate(n.data.materials):
            if not m or not re.search(only,m.name): continue
            if m.name not in seen:
                q=m.copy(); seen[m.name]=q; N=q.node_tree.nodes; L=q.node_tree.links
                for x in [x for x in N if x.type=='TEX_IMAGE' and x.image and x.image.colorspace_settings.name not in ('Non-Color','Raw','Linear') and not re.search('alpha|opacity|mask|nor|rough|_arm',x.image.name)]:
                    ls=list(x.outputs[0].links)
                    if not ls: continue
                    hs=N.new('ShaderNodeHueSaturation'); hs.inputs['Hue'].default_value=h; hs.inputs['Saturation'].default_value=s; hs.inputs['Value'].default_value=v; o_=hs.outputs[0]
                    if tint: t=N.new('ShaderNodeMix'); t.data_type='RGBA'; t.blend_type='MULTIPLY'; t.inputs[0].default_value=1; t.inputs[7].default_value=(*tint,1); L.new(hs.outputs[0],t.inputs[6]); o_=t.outputs[2]
                    for l in ls: L.new(o_,l.to_socket)
                    L.new(x.outputs[0],hs.inputs['Color'])
            n.data.materials[i]=seen[m.name]
        out.append(n)
    return out
def drift(m,mp,per_frame):
    """Slide a texture a fixed distance every frame."""
    l=mp.inputs['Location']
    for f in (0,120): l.default_value=[v*f for v in per_frame]; l.keyframe_insert('default_value',frame=f)
    linear(m.node_tree)
def linear(o):
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for k in curve.keyframe_points: k.interpolation='LINEAR'
def water(z,x0,x1,y0,y1,col=(.012,.03,.035),sc=(.35,1.6),st=.35,rough=.06,flow=0):
    bpy.ops.mesh.primitive_plane_add(size=1,location=((x0+x1)/2,(y0+y1)/2,z)); o=bpy.context.object; o.scale=(x1-x0,y1-y0,1); m=M('water',Roughness=rough); m.b.inputs['Base Color'].default_value=(*col,1); g=m.n('ShaderNodeNewGeometry'); prev=None
    for s_,d in ((sc[0],.35),(sc[1],.10),(sc[1]*4,.025)):
        mp=m.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(s_*.45,s_,1); m.lk(g.outputs['Position'],mp.inputs[0]); flow and drift(m.m,mp,(flow*s_*.3,flow*s_*(1 if d<.2 else -.7),flow*.35)); n=m.n('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=4; m.lk(mp.outputs[0],n.inputs['Vector']); b=m.n('ShaderNodeBump'); b.inputs['Strength'].default_value=st; b.inputs['Distance'].default_value=d; m.lk(n.outputs[0],b.inputs['Height'])
        if prev: m.lk(prev,b.inputs['Normal'])
        prev=b.outputs[0]
    m.lk(prev,m.b.inputs['Normal']); o.data.materials.append(m.m); return o
def lathe(name,prof,mat,seg=48,axis='Y'):
    V=[];F=[]
    for (t,r,dz) in prof:
        for i in range(seg): a=2*math.pi*i/seg; V.append((math.cos(a)*r,t,math.sin(a)*r+dz))
    n=len(prof)
    for i in range(n-1):
        for j in range(seg): k=(j+1)%seg; F.append((i*seg+j,i*seg+k,(i+1)*seg+k,(i+1)*seg+j))
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.materials.append(mat); return link(bpy.data.objects.new(name,me))
def wing(name,secs,mat):
    """secs: list of ((x,y,z) leading edge, chord, thickness, axis) ; airfoil in y (chord) and n"""
    P=[]; n=18
    for (p,c,t,ax) in secs:
        up=Vector(ax).normalized(); p=Vector(p)
        for i in range(n):
            a=2*math.pi*i/n; xx=.5-.5*math.cos(a); th=t*(1.48*math.sqrt(xx)-.63*xx-1.76*xx**2+1.42*xx**3-.51*xx**4)*(1 if a<math.pi else -.8); P.append(p+Vector((0,-c*xx,0))+up*th*2.5*.5)
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(secs)-1) for j in range(n)]+[tuple(range(n)),tuple((len(secs)-1)*n+i for i in range(n))]
    me=bpy.data.meshes.new(name); me.from_pydata(P,[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.materials.append(mat); return link(bpy.data.objects.new(name,me))
def airliner(loc,rot):
    """about 38 m long, nose toward +Y"""
    wt=M('white',Roughness=.28); wt.b.inputs['Base Color'].default_value=(.80,.81,.82,1); wt.b.inputs['Coat Weight'].default_value=.4
    tc=wt.n('ShaderNodeTexCoord'); sp=wt.n('ShaderNodeSeparateXYZ'); wt.lk(tc.outputs['Object'],sp.inputs[0])
    def mt(op,a,b=None):
        x=wt.n('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: wt.lk(v,x.inputs[i])
        return x.outputs[0]
    y,z=sp.outputs[1],sp.outputs[2]; fr=mt('FRACT',mt('DIVIDE',y,.53)); win=mt('MULTIPLY',mt('MULTIPLY',mt('GREATER_THAN',fr,.28),mt('LESS_THAN',fr,.72)),mt('MULTIPLY',mt('GREATER_THAN',z,.42),mt('LESS_THAN',z,.80))); win=mt('MULTIPLY',win,mt('MULTIPLY',mt('GREATER_THAN',y,-11.5),mt('LESS_THAN',y,13.4)))
    ck=mt('MULTIPLY',mt('MULTIPLY',mt('GREATER_THAN',y,16.3),mt('LESS_THAN',y,17.35)),mt('MULTIPLY',mt('GREATER_THAN',z,.45),mt('LESS_THAN',z,1.12))); win=mt('MAXIMUM',win,ck); mx=wt.n('ShaderNodeMix',data_type='RGBA'); wt.lk(win,mx.inputs[0]); mx.inputs[6].default_value=(.80,.81,.82,1); mx.inputs[7].default_value=(.012,.015,.02,1); wt.lk(mx.outputs[2],wt.b.inputs['Base Color'])
    gy=M('grey',Roughness=.35); gy.b.inputs['Base Color'].default_value=(.42,.44,.46,1); rd=M('red',Roughness=.3); rd.b.inputs['Base Color'].default_value=(.45,.012,.012,1); dk=M('dark',Roughness=.5); dk.b.inputs['Base Color'].default_value=(.02,.02,.022,1)
    pr=[(-19,.12,1.05),(-17,.55,.82),(-14.5,1.05,.52),(-11.5,1.55,.24),(-8,1.88,.05),(-5,1.97,0),(12,1.97,0),(14,1.88,-.03),(15.5,1.68,-.12),(16.8,1.36,-.26),(17.8,.98,-.42),(18.5,.55,-.55),(18.85,.2,-.62),(18.92,.01,-.64)]
    ob=[lathe('fus',pr,wt.m)]; U=(0,0,1)
    for s in (-1,1):
        ob+=[wing('wing',[((s*1.2,3.4,-1.0),7.4,.34,U),((s*5.6,.2,-.55),4.3,.2,U),((s*16.2,-5.6,.55),1.7,.07,U),((s*16.9,-6.3,1.1),1.3,.05,(-s*.7,0,.7)),((s*17.2,-7.3,2.7),.6,.03,(-s,0,.1))],gy.m),wing('stab',[((s*.6,-14.0,1.0),3.6,.14,U),((s*6.4,-17.6,1.5),1.4,.05,U)],gy.m)]
        e=lathe('eng',[(2.55,.80,0),(2.75,.93,0),(2.6,1.06,0),(1.6,1.13,0),(0,1.05,0),(-1.3,.72,0),(-1.35,.5,0),(-2.1,.24,0)],wt.m,40); e.location=(s*5.5,1.6,-1.95); f=lathe('fan',[(2.3,.8,0),(2.3,.02,0)],dk.m,40); f.location=e.location; ob+=[e,f,wing('pyl',[((s*5.5,2.6,-1.1),4,.1,(1,0,0)),((s*5.5,1.2,-.55),4,.1,(1,0,0))],gy.m)]
    ob+=[wing('fin',[((0,-11.6,1.5),5.8,.16,(1,0,0)),((0,-16.9,8.0),2.2,.07,(1,0,0))],rd.m)]
    e=bpy.data.objects.new('plane',None); link(e); e.location=loc; e.rotation_euler=rot
    for o in ob: o.parent=e
    return e
def container(col,loc,rot=0,s=1):
    n=60; V=[];F=[]; L_,W,H=6.06,2.44,2.59; m=M('cont',Roughness=.55,Metallic=.1); nz=m.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.2; nz.inputs['Detail'].default_value=9; tc=m.n('ShaderNodeTexCoord'); m.lk(tc.outputs['Object'],nz.inputs['Vector']); r=m.n('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.36; r.color_ramp.elements[0].color=(.10,.04,.018,1); r.color_ramp.elements[1].position=.44; r.color_ramp.elements[1].color=(*col,1); m.lk(nz.outputs[0],r.inputs[0]); m.lk(r.outputs[0],m.b.inputs['Base Color'])
    path=[]
    def side(a,b,k):
        a,b=Vector(a),Vector(b); d=(b-a); nn=Vector((d.y,-d.x)).normalized(); 
        for i in range(k):
            for t,o in ((0,0),(.3,0),(.5,.045),(.8,.045)): path.append(a+d*((i+t)/k)-nn*o)
    side((-L_/2,-W/2),(L_/2,-W/2),20); side((L_/2,-W/2),(L_/2,W/2),8); side((L_/2,W/2),(-L_/2,W/2),20); side((-L_/2,W/2),(-L_/2,-W/2),8); k=len(path)
    for z in (.1,H-.1): V+=[(p.x,p.y,z) for p in path]
    F=[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[tuple(k+i for i in range(k))]
    me=bpy.data.meshes.new('cont'); me.from_pydata(V,[],F); me.materials.append(m.m); o=link(bpy.data.objects.new('cont',me)); fr=boxes('fr',[(x,y,0,.17,.17,H,0) for x in (-L_/2,L_/2) for y in (-W/2,W/2)]+[(0,y,z,L_,.14,.15,0) for y in (-W/2,W/2) for z in (0,H-.15)]+[(x,0,z,.14,W,.15,0) for x in (-L_/2,L_/2) for z in (0,H-.15)],m.m); fr.parent=o
    o.location=loc; o.rotation_euler=(0,0,rot); o.scale=(s,)*3; return o
def cloudpuff(loc,size,dens=.5,seed=0,n=16,vox=.35,glow=.0):
    r=random.Random(seed); mb=[]
    for i in range(n):
        x=r.uniform(-1,1); y=r.uniform(-.7,.7); rr=(.62-.34*abs(x))*r.uniform(.75,1.15); bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,radius=rr*size[2],location=(x*size[0],y*size[1],rr*size[2]*r.uniform(.2,.75))); mb.append(bpy.context.object)
    for o in mb: o.select_set(True)
    bpy.context.view_layer.objects.active=mb[0]; bpy.ops.object.join(); o=bpy.context.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); v=o.modifiers.new('v','REMESH'); v.mode='VOXEL'; v.voxel_size=vox; tx=bpy.data.textures.new('c','CLOUDS'); tx.noise_scale=size[2]*.5; tx.noise_depth=5; d=o.modifiers.new('d','DISPLACE'); d.texture=tx; d.strength=size[2]*.55; d.mid_level=.5
    o.location=loc; m=bpy.data.materials.new('cloud'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.clear(); ot=N.new('ShaderNodeOutputMaterial'); pv=N.new('ShaderNodeVolumePrincipled'); pv.inputs['Anisotropy'].default_value=.35; pv.inputs['Color'].default_value=(.97,.97,1,1); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.6/size[2]; nz.inputs['Detail'].default_value=7; nz.inputs['Roughness'].default_value=.62; g=N.new('ShaderNodeNewGeometry'); L.new(g.outputs['Position'],nz.inputs['Vector']); mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.40; mr.inputs[2].default_value=.62; mr.inputs[3].default_value=.0; mr.inputs[4].default_value=dens; L.new(nz.outputs[0],mr.inputs[0]); L.new(mr.outputs[0],pv.inputs['Density']); pv.inputs['Emission Color'].default_value=(1,.60,.50,1); em=N.new('ShaderNodeMath'); em.operation='MULTIPLY'; em.inputs[1].default_value=glow; L.new(mr.outputs[0],em.inputs[0]); L.new(em.outputs[0],pv.inputs['Emission Strength']); L.new(pv.outputs[0],ot.inputs['Volume']); o.data.materials.clear(); o.data.materials.append(m); return o

def crowd(P,umb=.5,seed=3):
    """P: list of (x,y,z,rot,scale). People in long coats, half with umbrellas."""
    r=random.Random(seed); p=f'{ROOT}/blend/explorer_plain.blend'
    with bpy.data.libraries.load(p) as (a,b): b.objects=[n for n in a.objects if re.match('coat|trousers|boot_|glove',n)]
    src=list(b.objects); variants=[]
    for col in ((.010,.011,.014),(.030,.026,.022),(.012,.022,.034),(.055,.050,.045),(.045,.012,.012)):
        v=[]
        for o in src:
            n=o.copy(); n.data=o.data.copy()
            for i,m in enumerate(n.data.materials):
                if m and m.name.startswith('coat'):
                    q=m.copy(); n.data.materials[i]=q
                    for nd in q.node_tree.nodes:
                        if nd.label=='tint': nd.inputs[7].default_value=(*col,1)
            v.append(n)
        variants.append(v)
    um=[]
    for col in ((.012,.012,.014),(.02,.03,.05),(.30,.02,.02),(.25,.27,.28)):
        m=M('umb',Roughness=.35); m.b.inputs['Base Color'].default_value=(*col,1); V=[(0,0,.26)];F=[]; n=8; rg=5
        for j in range(1,rg+1):
            t=j/rg
            for i in range(n*4): a=2*math.pi*i/(n*4); sc=1-.07*abs(math.sin(a*n/2))*t; V.append((math.cos(a)*.56*t*sc,math.sin(a)*.56*t*sc,.26*(1-t**2.1)-.02*t*abs(math.cos(a*n/2))))
        for i in range(n*4): F.append((0,1+i,1+(i+1)%(n*4)))
        for j in range(rg-1):
            for i in range(n*4): a=1+j*n*4+i; b_=1+j*n*4+(i+1)%(n*4); F.append((a,a+n*4,b_+n*4,b_))
        me=bpy.data.meshes.new('umb'); me.from_pydata(V,[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.materials.append(m.m); um.append(me)
    st=steel('ustick',(.4,.4,.42),.3,.0)
    for x,y,z,rt,s in P:
        e=bpy.data.objects.new('person',None); link(e); e.location=(x,y,z); e.rotation_euler=(0,0,rt); e.scale=(s,)*3
        for o in r.choice(variants): n=o.copy(); link(n); n.parent=e
        if r.random()<umb: u=link(bpy.data.objects.new('umb',r.choice(um))); u.parent=e; u.location=(.10,.06,1.92); u.rotation_euler=(r.uniform(-.18,.18),r.uniform(-.18,.18),r.uniform(0,3)); t=tube('stick',[((.10,.06,1.92+.25),(.16,.10,1.15))],.009,st); t.parent=e
def smoke(name,base,h,r0,r1,lean,dens=.06,seed=0,up=0):
    V=[];F=[];n=20;k=28
    for i in range(k+1):
        t=i/k; c=Vector(base)+Vector((lean[0]*t**1.6+r1*.5*math.sin(t*7+seed)*t,lean[1]*t**1.6,h*t)); rr=r0+(r1-r0)*t**1.2
        for j in range(n): a=2*math.pi*j/n; w=1+.25*math.sin(3*a+t*13+seed); V.append((c.x+math.cos(a)*rr*w,c.y+math.sin(a)*rr*w,c.z))
    for i in range(k):
        for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    F+=[tuple(reversed(range(n))),tuple(k*n+j for j in range(n))]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); o=link(bpy.data.objects.new(name,me)); m=bpy.data.materials.new('smoke'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.clear(); ot=N.new('ShaderNodeOutputMaterial'); pv=N.new('ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value=(.85,.86,.9,1); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.2/r1; nz.inputs['Detail'].default_value=6; g=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeMapping'); L.new(g.outputs['Position'],mp.inputs[0]); L.new(mp.outputs[0],nz.inputs['Vector']); up and drift(m,mp,(0,0,-up)); mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.42; mr.inputs[2].default_value=.66; mr.inputs[3].default_value=0; mr.inputs[4].default_value=dens; L.new(nz.outputs[0],mr.inputs[0]); sz=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],sz.inputs[0]); fd=N.new('ShaderNodeMapRange'); fd.interpolation_type='SMOOTHSTEP'; fd.inputs[1].default_value=base[2]+h*.12; fd.inputs[2].default_value=base[2]+h*.97; fd.inputs[3].default_value=1; fd.inputs[4].default_value=0; L.new(sz.outputs[2],fd.inputs[0]); mm=N.new('ShaderNodeMath'); mm.operation='MULTIPLY'; L.new(mr.outputs[0],mm.inputs[0]); L.new(fd.outputs[0],mm.inputs[1]); L.new(mm.outputs[0],pv.inputs['Density']); L.new(pv.outputs[0],ot.inputs['Volume']); me.materials.append(m); return o
