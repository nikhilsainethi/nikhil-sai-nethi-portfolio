import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh,time
pose=sys.argv[sys.argv.index('--')+1]; walking=pose.startswith('walk-'); pose=pose.removeprefix('walk-'); t0=time.time(); S=reset(); S.gravity=(0,0,-9.81)
# joints; explorer faces +Y, camera is behind at -Y
J=dict(pel=(0,0,.97),wst=(0,.0,1.12),chs=(0,.0,1.33),nk=(0,.01,1.50),hd=(0,.035,1.60),top=(0,.03,1.70),low=(0,0,.80),hb=(0,-.005,1.61),ht=(0,-.03,1.735),
 hl=(-.095,0,.92),kl=(-.115,.13,.50),al=(-.115,.17,.09),hr=(.095,0,.92),kr=(.115,.0,.49),ar=(.125,-.25,.13),
 sl=(-.18,0,1.43),el=(-.275,-.07,1.165),wl=(-.285,.03,.92),sr=(.18,0,1.43),er=(.28,-.02,1.165),wr=(.34,.17,.985))
if pose=='phone': J.update(er=(.345,.06,1.22),wr=(.42,.24,1.43))
if pose=='case': J.update(el=(-.27,-.03,1.16),wl=(-.30,-.02,.90),er=(.275,-.05,1.165),wr=(.29,.05,.92))
if pose=='plain': J.update(er=(.275,.03,1.165),wr=(.29,.12,.93))
if walking:  # upright, feet together: walk.py moves this figure
    import gait
    J.update(kl=(-.092,.012,.50),al=(-.088,0,.09),kr=(.092,.012,.50),ar=(.088,0,.09))
    for s_,k in (('l',-1),('r',1)):
        J['e'+s_],J['w'+s_]=gait.arm(J['s'+s_],s_,pose,0)
        if s_=='l' or pose=='plain': J['e'+s_]=(k*.282,0,1.16); J['w'+s_]=(k*.318,.045,.905)  # held clear of the coat while it is fitted
def skin(name,edges,rad,sub=2,vox=None):
    ks=[]; [ks.append(k) for e in edges for k in e if k not in ks]; me=bpy.data.meshes.new(name); me.from_pydata([J[k] for k in ks],[(ks.index(a),ks.index(b)) for a,b in edges],[]); o=link(bpy.data.objects.new(name,me)); m=o.modifiers.new('s','SKIN'); m.use_smooth_shade=True
    for i,k in enumerate(ks): r=rad[k]; me.skin_vertices[0].data[i].radius=r if hasattr(r,'__len__') else (r,r)
    me.skin_vertices[0].data[0].use_root=True; o.modifiers.new('u','SUBSURF').levels=sub
    if vox: v=o.modifiers.new('v','REMESH'); v.mode='VOXEL'; v.voxel_size=vox; v.use_smooth_shade=True; sm=o.modifiers.new('sm','SMOOTH'); sm.iterations=6; sm.factor=.5
    return apply(o)
def apply(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; return o
spine=[('pel','wst'),('wst','chs'),('chs','nk'),('nk','hd'),('hd','top')]; legs=[('pel','hl'),('hl','kl'),('kl','al'),('pel','hr'),('hr','kr'),('kr','ar')]; arms=[('chs','sl'),('sl','el'),('el','wl'),('chs','sr'),('sr','er'),('er','wr')]
R=dict(pel=(.155,.115),wst=(.14,.105),chs=(.17,.12),nk=.06,hd=.095,top=.07,hl=.09,kl=.06,al=.045,hr=.09,kr=.06,ar=.045,sl=.07,el=.045,wl=.032,sr=.07,er=.045,wr=.032)
body=skin('body',spine+legs+arms,R,2,.02)
# coat volume -> open garment
RC=dict(low=(.25,.225),pel=(.235,.205),wst=(.195,.16),chs=(.205,.15),nk=.135,hb=(.152,.168),ht=(.10,.12),sl=.098,el=.074,wl=.066,sr=.098,er=.074,wr=.066)
coat=skin('coat',[('low','pel'),('pel','wst'),('wst','chs'),('chs','nk'),('nk','hb'),('hb','ht')]+arms,RC,2,.0135)
bm=bmesh.new(); bm.from_mesh(coat.data)
def beyond(p,w,e): d=(Vector(J[w])-Vector(J[e])).normalized(); return (p-Vector(J[w])).dot(d)>-.012 and (p-Vector(J[w])).length<.14
dele=[v for v in bm.verts if v.co.z<.90 and abs(v.co.x)<.262 and abs(v.co.y)<.25 and not any((v.co-Vector(J[w])).length<.1 for w in ('wl','wr')) or beyond(v.co,'wl','el') or beyond(v.co,'wr','er') or (v.co.z>1.53 and v.co.y>.09)]
bmesh.ops.delete(bm,geom=dele,context='VERTS')
# extrude skirt
hem=[e for e in bm.edges if e.is_boundary and all(abs(v.co.z-.905)<.03 and abs(v.co.x)<.275 and not any((v.co-Vector(J[w])).length<.09 for w in ('wl','wr')) for v in e.verts)]
rows=24
for i in range(rows):
    g=bmesh.ops.extrude_edge_only(bm,edges=hem); vs=[x for x in g['geom'] if isinstance(x,bmesh.types.BMVert)]; hem=[x for x in g['geom'] if isinstance(x,bmesh.types.BMEdge)]
    for v in vs:
        a=math.atan2(v.co.y,v.co.x); k=1.012+.007*math.sin(a*9+1); v.co.x*=k; v.co.y=v.co.y*k; v.co.z=.90-.0142*(i+1)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(coat.data); bm.free()
trs=skin('trousers',legs,dict(pel=(.16,.12),hl=.118,kl=.088,al=.07,hr=.118,kr=.088,ar=.07),2,.013)
bm=bmesh.new(); bm.from_mesh(trs.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>.93 or (v.co-Vector(J['al'])).length<.09 and v.co.z<.13 or (v.co-Vector(J['ar'])).length<.09 and v.co.z<(.13 if walking else .17)],context='VERTS'); bm.to_mesh(trs.data); bm.free()
def collide(o,out=.006): o.modifiers.new('c','COLLISION'); o.collision.thickness_outer=out; o.collision.cloth_friction=12; o.collision.damping=.6
def cloth(o,shrink=-.05,bend=.6,mass=.35,tens=18,self_=True,q=7,press=None,pin=None,dist=.006,grav=1):
    m=o.modifiers.new('cl','CLOTH'); s=m.settings; s.quality=q; s.mass=mass; s.tension_stiffness=s.compression_stiffness=tens; s.shear_stiffness=tens*.5; s.bending_stiffness=bend; s.shrink_min=shrink; s.tension_damping=s.compression_damping=12; s.air_damping=2.5; s.effector_weights.gravity=grav
    if press: s.use_pressure=True; s.uniform_pressure_force=press
    if pin: s.vertex_group_mass=pin; s.pin_stiffness=1
    k=m.collision_settings; k.distance_min=dist; k.use_self_collision=self_; k.self_distance_min=.005; k.collision_quality=3; m.point_cache.frame_end=200; return m
def sim(n):
    for i in range(1,n+1): S.frame_set(i)
collide(body)
S.frame_end=200
cloth(trs,-.06,.35,.3); g=trs.vertex_groups.new(name='p'); g.add([v.index for v in trs.data.vertices if v.co.z>.89],1,'REPLACE'); trs.modifiers['cl'].settings.vertex_group_mass='p'
coat.hide_viewport=True; sim(26); apply(trs); S.frame_set(1); coat.hide_viewport=False; collide(trs,.008); 
cloth(coat,-.04,2.2,.4); sim(40); apply(coat); S.frame_set(1); print('coat',len(coat.data.vertices),time.time()-t0,flush=True)
collide(coat,.004)
# scarf: loop round the neck and two tails in the breeze
def strip(name,path,w,n,cols=9,twist=0):
    V=[];F=[]
    for i in range(n):
        p,wd=path(i/(n-1)); wd=Vector(wd).normalized()
        for j in range(cols): V.append(Vector(p)+wd*w*(j/(cols-1)-.5))
    F=[(i*cols+j,i*cols+j+1,(i+1)*cols+j+1,(i+1)*cols+j) for i in range(n-1) for j in range(cols-1)]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); uv=me.uv_layers.new(); uv.data.foreach_set('uv',[c for l in me.loops for c in ((l.vertex_index%cols)/cols*.3,(l.vertex_index//cols)/n*2)]); return link(bpy.data.objects.new(name,me))
def loop(t): a=t*2*math.pi*2.05-1.7; r=.172+.014*t; return (math.cos(a)*r,.01+math.sin(a)*r*.98,1.488+.025*math.sin(a*1.5)+.02*t),(math.cos(a)*.55,math.sin(a)*.55,1)
sc=strip('scarf',loop,.13,150,11)
def tail(k):
    def g(t): return (-.15-.74*t+.02*k,-.13-.10*t-.05*k,1.47+.05*math.sin(t*4+k)-.10*t-.03*k),(.15,.35,1)
    return g
ta=[strip(f'scarftail{k}',tail(k),.095,60,13) for k in (0,1)]
for o in ta: g=o.vertex_groups.new(name='p'); g.add(list(range(13*3)),1,'REPLACE')
cloth(sc,-.04,.4,.25,12,q=6); [cloth(o,-.03,.12,.12,10,pin='p',grav=.55,q=5) for o in ta]
bpy.ops.object.effector_add(type='WIND',location=(2,0,1.4),rotation=(0,math.radians(-90),0)); w=bpy.context.object; w.field.strength=70; w.field.noise=3; bpy.ops.object.effector_add(type='TURBULENCE',location=(0,0,1.4)); tb=bpy.context.object; tb.field.strength=6; tb.field.size=.4
sc.modifiers['cl'].settings.effector_weights.wind=0; sc.modifiers['cl'].settings.effector_weights.turbulence=0
sim(30); [apply(o) for o in [sc]+ta]; S.frame_set(1); bpy.data.objects.remove(w); bpy.data.objects.remove(tb); print('scarf',time.time()-t0,flush=True)
# rucksack: inflated canvas panels
def pillow(name,size,loc,rot=(0,0,0),press=3,sh=-.03,cuts=34,rnd=.22,frames=16):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name=name; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=cuts,use_grid_fill=True)
    for v in bm.verts:
        p=v.co*2; q=Vector((p.x*math.sqrt(max(0,1-p.y**2/2-p.z**2/2+p.y**2*p.z**2/3)),p.y*math.sqrt(max(0,1-p.z**2/2-p.x**2/2+p.z**2*p.x**2/3)),p.z*math.sqrt(max(0,1-p.x**2/2-p.y**2/2+p.x**2*p.y**2/3)))); p=p.lerp(q,rnd); v.co=Vector((p.x*size[0]/2,p.y*size[1]/2,p.z*size[2]/2))
    bm.to_mesh(o.data); bm.free(); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); g=o.vertex_groups.new(name='p'); g.add([v.index for v in o.data.vertices if sum(abs(abs(c)-s/2)<s*.06 for c,s in zip(v.co,size))>=2],1,'REPLACE')
    cloth(o,sh,.8,.3,14,self_=False,press=press,grav=.6,pin='p',q=5); o.modifiers['cl'].settings.pin_stiffness=.25; o['f']=frames; o.matrix_world=Matrix.LocRotScale(Vector(loc),Euler(rot),None); return o
lean=math.radians(4); by=-.255
bag=[pillow('bag',(.33,.17,.42),(0,by-.02,1.20),(lean,0,0),3.4,-.045),pillow('bagpocket',(.23,.07,.19),(0,by-.125,1.095),(lean,0,0),3,-.04,24),pillow('bagsideL',(.075,.13,.22),(-.195,by-.02,1.10),(lean,0,0),2.5,-.04,20),pillow('bagsideR',(.075,.13,.22),(.195,by-.02,1.10),(lean,0,0),2.5,-.04,20)]
bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.062,depth=.44,location=(0,by-.0,1.462),rotation=(0,math.pi/2,0)); roll=bpy.context.object; roll.name='bagroll'
sim(16); [apply(o) for o in bag]; S.frame_set(1)
# flap: strip draped over the top
def flap(t): a=t; y=by+.075-.205*min(1,t*1.9) ; z=1.418-.0*t if t<.52 else 1.418-(t-.52)*.52; return (0,y if t<.52 else by-.128-.012*math.sin((t-.52)*6),z+.012*math.sin(min(1,t*1.9)*math.pi)),(1,0,0)
fl=strip('bagflap',flap,.345,34,25); so=fl.modifiers.new('so','SOLIDIFY'); so.thickness=.006; ss=fl.modifiers.new('u','SUBSURF'); ss.levels=ss.render_levels=1
straps=[]
def band(name,pts,w,wd=(1,0,0),th=.005):
    n=40; ps=[Vector(p) for p in pts]
    def at(t):
        u=t*(len(ps)-1); i=min(int(u),len(ps)-2); a=u-i; p0,p1,p2,p3=ps[max(0,i-1)],ps[i],ps[i+1],ps[min(len(ps)-1,i+2)]; return .5*((2*p1)+(p2-p0)*a+(2*p0-5*p1+4*p2-p3)*a*a+(3*p1-p0-3*p2+p3)*a**3)
    o=strip(name,lambda t:(at(t),wd),w,n,4); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=th; s.offset=1; b=o.modifiers.new('b','BEVEL'); b.width=.0012; b.segments=2; straps.append(o); return o
for sx in (-1,1):
    band('strapF',[(sx*.085,by-.04,1.428),(sx*.085,by-.12,1.412),(sx*.085,by-.150,1.33),(sx*.085,by-.158,1.22),(sx*.085,by-.172,1.12)],.024)
    band('strapS',[(sx*.10,by+.05,1.40),(sx*.115,-.12,1.50),(sx*.125,-.01,1.528),(sx*.135,.10,1.46),(sx*.15,.15,1.30),(sx*.17,.08,1.10),(sx*.15,by+.08,1.03)],.045)
    band('strapR',[(sx*.12,by+.066,1.462),(sx*.12,by+.045,1.512),(sx*.12,by-.0,1.529),(sx*.12,by-.046,1.51),(sx*.12,by-.068,1.462),(sx*.12,by-.05,1.415)],.02)
    bpy.ops.mesh.primitive_torus_add(major_radius=.016,minor_radius=.0028,location=(sx*.085,by-.168,1.205),rotation=(math.pi/2,0,0)); k=bpy.context.object; k.name='buckle'; k.scale=(1,1,.8)
# boots + gloves
bt={('l' if '_l_' in o.name else 'r'):o for o in asset('rubber_boots','rubber_boots_[lr]_LOD0')}
for s_,an,kn,rx in (('l','al','kl',0),('r','ar','kr',0 if walking else math.radians(-24))):
    a=Vector(J[an]); o=inst(bt[s_],(a.x,a.y+(.0 if s_=='l' or walking else .02),0 if s_=='l' or walking else .055),(rx,0,math.pi if False else 0),(1.12,1.08,.78)); o.name='boot_'+s_
def glove(w,e,curl):
    d=(Vector(J[w])-Vector(J[e])).normalized(); side=Vector((1 if w=='wr' else -1,0,0)); fw=d.cross(side).normalized(); nm=fw if fw.y>0 else -fw; ob=[]; W=Vector(J[w])
    mb=bpy.data.metaballs.new('g'); mb.resolution=mb.render_resolution=.006; o=link(bpy.data.objects.new('glove',mb))
    def ball(p,r): x=mb.elements.new(); x.co=p; x.radius=r
    for i in range(8): ball(W-d*.03+d*.012*i,.046)
    for i in range(6): ball(W+d*(.055+.006*i)+nm*(.012*(i%3-1)),.05)
    for f_ in range(4):
        o0=W+d*.095+nm*(-.032+.021*f_); 
        for i in range(9): a=curl*i/8; ball(o0+d*(.0085*i*math.cos(a))-side*(.0085*i*math.sin(a)),.0185)
    for i in range(7): ball(W+d*(.045+.007*i)+nm*(.045+.004*i)-side*.006*i,.02)
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); q=link(bpy.data.objects.new('glove',me)); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return q
glove('wl','el',1.9); glove('wr','er',1.9)
# held item
grip=Vector(J['wr'])+(Vector(J['wr'])-Vector(J['er'])).normalized()*.10+Vector((-.03,0,0))
if pose=='lantern':
    for o in asset('Lantern_01'): n=inst(o,(grip.x,grip.y,grip.z-.33),(0,0,.4),1.12); n.name='item_'+o.name
if pose=='phone':
    bpy.ops.mesh.primitive_cube_add(size=1,location=grip+Vector((-.0,-.02,.05)),rotation=(math.radians(-14),0,.12)); p=bpy.context.object; p.scale=(.076,.009,.158); p.name='item_phone'
if pose=='case':
    q=Vector(J['wl'])+Vector((-.01,.0,-.10))
    for o in asset('vintage_suitcase','_01_'): n=inst(o,(q.x,q.y,q.z-.545),(0,0,math.pi/2),1); n.name='item_case'
# materials
def dirt(m,c,amt=.35,scale=9,low=None):
    nz=m.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale; nz.inputs['Detail'].default_value=8; nz.inputs['Roughness'].default_value=.65; tc=m.n('ShaderNodeTexCoord'); m.lk(tc.outputs['Object'],nz.inputs['Vector']); r=m.n('ShaderNodeMapRange'); r.inputs[1].default_value=.38; r.inputs[2].default_value=.68; r.inputs[3].default_value=1-amt; r.inputs[4].default_value=1.12; m.lk(nz.outputs[0],r.inputs[0]); v=r.outputs[0]
    if low:
        sp=m.n('ShaderNodeSeparateXYZ'); m.lk(tc.outputs['Object'],sp.inputs[0]); r2=m.n('ShaderNodeMapRange'); r2.inputs[1].default_value=low[0]; r2.inputs[2].default_value=low[1]; r2.inputs[3].default_value=.45; r2.inputs[4].default_value=1; m.lk(sp.outputs[2],r2.inputs[0]); mu=m.n('ShaderNodeMath',operation='MULTIPLY'); m.lk(v,mu.inputs[0]); m.lk(r2.outputs[0],mu.inputs[1]); v=mu.outputs[0]
    x=m.n('ShaderNodeVectorMath',operation='SCALE'); m.lk(c,x.inputs[0]); m.lk(v,x.inputs['Scale']); return x.outputs[0]
def fabric(name,tex,scale,tint,rough=None,sheen=.25,low=None,hsv=None,amt=.35):
    m=M(name); c,r,n,h=m.tex(tex,scale,box=True,coord='Object',tint=tint,hsv=hsv,normal=.9)
    for x in m.N:
        if x.type=='MIX': x.label='tint'
    m.use(dirt(m,c,amt,low=low),r,n); m.b.inputs['Sheen Weight'].default_value=sheen; m.b.inputs['Sheen Roughness'].default_value=.5
    return m.m
mats=dict(coat=fabric('coat','caban',3.2,(.115,.078,.046),low=(.42,.75),hsv=(.5,.0,1.7)),trousers=fabric('trousers','denim_fabric',3.5,(.10,.092,.08),low=(.1,.6),hsv=(.5,.15,1.3)),scarf=fabric('scarf','caban',6,(.42,.012,.012),sheen=.6,hsv=(.5,0,1.6),amt=.3),bag=fabric('bag','hessian_230',5,(.72,.40,.07),hsv=(.5,0,1.35),amt=.45),roll=fabric('roll','poly_wool_herringbone',5,(.30,.27,.2),hsv=(.5,.0,1.6)),leather=fabric('leather','brown_leather',6,(.55,.42,.34),sheen=0),glove=fabric('glove','brown_leather',7,(.38,.27,.2),sheen=0))
boot=M('boot',Roughness=.62); c,r,n,h=boot.tex('brown_leather',4,box=True,coord='Object',tint=(.42,.32,.26)); boot.use(dirt(boot,c,.5,14,low=(-.02,.25)),r,n)
brass=M('brass',Metallic=1.0,Roughness=.35); brass.b.inputs['Base Color'].default_value=(.55,.38,.16,1)
for o in list(S.collection.all_objects):
    nm=o.name
    if nm.startswith('body'):
        if walking: o.hide_render=True; o.modifiers.clear()
        else: bpy.data.objects.remove(o)
        continue
    k='scarf' if nm.startswith('scarf') else 'roll' if nm.startswith('bagroll') else 'bag' if nm.startswith('bag') else 'leather' if nm.startswith('strap') else nm.split('.')[0] if nm.split('.')[0] in mats else None
    m=mats.get(k) or (boot.m if nm.startswith('boot') else brass.m if nm.startswith('buckle') else None)
    if m and o.type=='MESH': o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons)); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    if nm.split('.')[0] in ('coat','trousers','scarf','scarftail0','scarftail1'):
        a=o.modifiers.new('so','SOLIDIFY'); a.thickness=.004; b=o.modifiers.new('u','SUBSURF'); b.levels=1; b.render_levels=1
S['rest']={k:list(v) for k,v in J.items()}
bpy.ops.wm.save_as_mainfile(filepath=f'{ROOT}/blend/explorer_{"walk-" if walking else ""}{pose}.blend'); print('saved',time.time()-t0,flush=True)
# look
cycles(700,900,48); camera((0.5,-4.6,1.35),(0,0,.93),60); lamp((3,-3,4),260,(1,.95,.85),kind='AREA',size=2,look=(0,0,1)); lamp((-3,2,3),320,(.7,.85,1),kind='AREA',size=2,look=(0,0,1)); bpy.ops.mesh.primitive_plane_add(size=20); w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.3,.32,.35,1)
shoot(f'{ROOT}/out/ex_{"walk-" if walking else ""}{pose}.jpg'); print('done',time.time()-t0)
