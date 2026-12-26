import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
A=sys.argv[sys.argv.index('--')+1:]; FILM=A[0]=='film'; S=reset(); FILM or cycles(1920,1080,int(A[1]),scale=int(A[0])); r=random.Random(6); R=r.uniform
TX,TY=13.2,50; CX,CY=2.05,4.4   # the tower, and the field computer beside the path
def H(x,y):
    e=.35*fbm(x,y,.1,3)+.05*fbm(x,y,.7,3); hill=3.0*math.exp(-((x-TX)**2+(y-TY)**2)/90); d=max(0,y-9-.25*abs(x)); fall=-.0058*d**2.05 if d<62 else -.0058*62**2.05-(d-62)*.5
    return (e+hill*1.0+fall*(1-math.exp(-((x-TX)**2+(y-TY)**2)/150)))
z0=H(0,0); h=lambda x,y:H(x,y)-z0
g=grid('near',-44,48,-12,86,.32,h); m=M('gr'); c,ro,n,_=m.tex('forrest_ground_01',.4,hsv=(.5,.8,.5),bump=.5); m.use(c,ro,n); g.data.materials.append(m.m)
gr=asset('grass_medium_01','LOD1$'); g2=asset('grass_medium_02','_[a-e]$'); sh=asset('shrub_01','_[a-d]_LOD0$')
def F(n,x0,x1,y0,y1,s0,s1,k,clear=0): 
    P=[]
    for _ in range(n):
        x,y=R(x0,x1),R(y0,y1)
        if abs(x-.02*y)<clear or math.hypot(x-CX,y-CY)<.62 or (CX-.75<x<CX+.35 and CY-2.2<y<CY) or fbm(x,y,.6,2,3)<R(-.5,.3): continue
        P.append(((x,y,h(x,y)-.01),(R(-.15,.15),R(-.15,.15),R(0,6.3)),R(s0,s1),r.randrange(k)))
    return P
scatter('g1',gr,F(19000,-7,7,-7,13,1.2,2.6,len(gr),.35)); scatter('g2',g2,F(10500,-9,9,-7,17,1.1,2.4,len(g2),.3)); scatter('g3',gr,F(12000,-24,28,9,36,2,4,len(gr))); scatter('g4',gr,F(9000,2,26,34,56,2.5,5,len(gr))); scatter('s',sh,F(420,-12,12,-5,18,1.4,3,len(sh),1.6))
ja=asset('jacaranda_tree','tree_LOD1$')[0]; ts=asset('tree_small_02','small_02_LOD1$')[0]; i1=asset('island_tree_01','tree_01_LOD1$')[0]
for x,y,s,rz,o in [(-9.5,7,.72,1,ja),(-6.6,3.2,1.25,2,ts),(17,16,.62,4,ja),(12.5,9,1.4,1,ts),(-14,20,.8,3,ja)]: inst(o,(x,y,h(x,y)-.1),(0,0,rz),s)
# tower
st=steel('galv',(.50,.53,.55),.45,.12); bz=h(TX,TY)-.2; HT=18.5; lattice('mast',(TX,TY,bz),(TX,TY,bz+HT),3.4,.9,13,st,.07,brace=.5); top=bz+HT
tube('ladder',[((TX-.25,TY-1.7+1.25*i/60,bz+HT*i/60),(TX+.25,TY-1.7+1.25*i/60,bz+HT*i/60)) for i in range(0,60)]+[((TX+s*.25,TY-1.7,bz),(TX+s*.25,TY-.45,bz+HT)) for s in (-1,1)],.022,st)
wh=M('radome',Roughness=.42); wh.b.inputs['Base Color'].default_value=(.72,.73,.72,1); S_=[]
for lvl in (3.0,6.4):
    z=top-lvl; w=.95+lvl*.07; S_+= [((TX+w*math.cos(a),TY+w*math.sin(a),z+dz),(TX+w*math.cos(a+math.pi/3),TY+w*math.sin(a+math.pi/3),z+dz),.04) for a in [i*math.pi/3 for i in range(6)] for dz in (-.7,.7)]
    for i in range(9):
        a=i*2*math.pi/9+.2; x,y=TX+(w+.28)*math.cos(a),TY+(w+.28)*math.sin(a); bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=(0,0,a)); o=bpy.context.object; o.scale=(.13,.32,2.1); o.data.materials.append(wh.m); b=o.modifiers.new('b','BEVEL'); b.width=.03; b.segments=3; S_.append(((TX+w*math.cos(a),TY+w*math.sin(a),z+.5),(x,y,z+.5),.03))
tube('ringst',S_,.04,st)
for zz,rr,a in ((9.2,.75,-2.0),(11.4,.5,-1.2),(8.4,.45,.6)):
    d=Vector((math.cos(a),math.sin(a),0)); w=1.0+zz*.055; bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=rr,depth=.42,location=(TX+d.x*w,TY+d.y*w,top-zz),rotation=d.to_track_quat('Z','Y').to_euler()); o=bpy.context.object; o.data.materials.append(wh.m); b=o.modifiers.new('b','BEVEL'); b.width=.05; b.segments=3
tube('rod',[((TX,TY,top),(TX,TY,top+2.6))],.04,st); bpy.ops.mesh.primitive_uv_sphere_add(radius=.17,location=(TX,TY,top+.35)); bpy.context.object.data.materials.append(emit('beacon',(1,.05,.02),90)); lamp((TX,TY-.3,top+.6),1500,(1,.10,.05),.2)
# cabinet with a lit window
boxes('hut',[(TX+3.4,TY-2.2,h(TX+3.4,TY-2.2)-.3,2.6,2.2,2.5,.2)],windows('hutw',(.18,.19,.19),.9,5,2.6,2.6,(.55,.85),(.35,.75),((1,.72,.4),)*3))
# signal bubbles: thin shells of light around the antennas
WV=[]
for i,(rad,st_) in enumerate([(3.4,4.2),(6.8,2.7),(11,1.8),(16.4,1.15),(23,.75),(31,.5)]):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=rad,location=(TX,TY,top-3.4)); o=bpy.context.object; o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); m=bpy.data.materials.new('wave'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.clear(); ot=N.new('ShaderNodeOutputMaterial'); mx=N.new('ShaderNodeAddShader'); tr=N.new('ShaderNodeBsdfTransparent'); em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=(.25,1,.86,1); lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.70; mr.inputs[2].default_value=1; mr.interpolation_type='SMOOTHERSTEP'; L.new(lw.outputs['Facing'],mr.inputs[0]); mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=st_*.30; WV.append((mu.inputs[1],st_*.30)); L.new(mr.outputs[0],mu.inputs[0]); L.new(mu.outputs[0],em.inputs[1]); L.new(tr.outputs[0],mx.inputs[0]); L.new(em.outputs[0],mx.inputs[1]); L.new(mx.outputs[0],ot.inputs[0]); o.data.materials.append(m); o.visible_shadow=False; o.visible_diffuse=False; o.visible_volume_scatter=False
# valley and city, lit in rings spreading from the tower
def V(x,y): return h(TX,TY)-52+7*fbm(x,y,.008,4)+max(0,y-900)*.09*(1+.4*fbm(x,y,.004,3))
va=grid('valley',-1300,1300,84,2100,18,lambda x,y:V(x,y)-(4 if y<120 else 0)); vm=M('val',Roughness=.95); vm.b.inputs['Base Color'].default_value=(.012,.022,.022,1); va.data.materials.append(vm.m)
def band(x,y): d=math.hypot(x-TX,y-TY); return .5+.5*math.cos((d**.72)*.21)
bx=[]
for _ in range(5200):
    y=170+1500*r.random()**1.2; x=R(-1,1)*(60+y*.72); 
    if r.random()>.12+.88*band(x,y)**2: continue
    core=math.exp(-((x+230)**2)/(2*200**2)-((y-900)**2)/(2*240**2)); hh=R(4,11)+core*R(5,75)*(r.random()**1.5+.1); bx.append((x,y,V(x,y)-1,R(7,20),R(7,20),hh,R(0,1.5)))
boxes('city',bx,windows('cityw',(.03,.045,.05),.34,4.5,3.4,3.4,cols=((1,.60,.25),(1,.78,.48),(.55,1,.92)))); src=[]
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); s1=bpy.context.object; s1.data.materials.append(emit('l1',(1,.62,.28),60)); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); s2=bpy.context.object; s2.data.materials.append(emit('l2',(.45,1,.88),60)); P=[]
for _ in range(34000):
    y=130+1900*r.random()**1.3; x=R(-1,1)*(60+y*.75); b=band(x,y)
    if r.random()>.04+.96*b**9: continue
    P.append(((x,y,V(x,y)+R(3,7)),(0,0,0),(.07+.00042*y)*R(.5,1.5),0 if r.random()<.45 else 1))
scatter('lights',[s1,s2],P); s1.hide_render=s2.hide_render=True
for o in (s1,s2): o.location=(0,0,-500); o.hide_render=False
# explorer with the phone
COAT=(.030,.060,.064)
if FILM: import film; e=film.walker('phone',COAT); first,last=film.walk(A[1],e,lambda y:.02*y,h)
else: e=explorer((0,0,0),math.radians(-6),'phone',COAT)
bpy.context.view_layer.update(); ph=next(o for o in bpy.data.objects if o.name.startswith('item_phone')); mw=ph.matrix_world.copy()
p=ui('<div style="background:linear-gradient(#0c5a5c,#04262e);width:380px;height:790px;color:#eafffb;text-align:center;padding-top:150px"><div style="display:flex;gap:16px;justify-content:center;align-items:flex-end;height:260px">'+''.join(f'<i style="width:38px;height:{70+i*46}px;background:#a5ffe6;border-radius:8px"></i>' for i in range(5))+'</div><div style="font-size:120px;font-weight:800;margin-top:34px">5G</div><div style="font-size:34px">Signal found</div></div>','phone',380,790)
bk=M('phonebody',Metallic=.6,Roughness=.3); bk.b.inputs['Base Color'].default_value=(.02,.02,.025,1); ph.data.materials.clear(); ph.data.materials.append(bk.m); scn=panel((0,0,0),(0,0,0),1,1,screen('phs',p,5)); scn.matrix_world=mw@Matrix.LocRotScale(Vector((0,-.52,0)),Euler((math.pi/2,0,0)),Vector((.93,.96,1))); q=mw@Vector((0,-14,0)); pl_=lamp(q,9,(.45,1,.9),.05)
if FILM:
    hand=ph.parent
    while not hand.name.startswith('in-hand'): hand=hand.parent
    film.carry(hand,[scn,pl_])
    # signals leave the tower twice during the walk, and the city lights up under each one
    for i,(level,most) in enumerate(WV):
        film.key(level,'default_value',[most*(.55+.75*(.5+.5*math.cos(2*math.pi*(2*f/last-i/6)))**2) for f in range(last+1)],first)
    for o in (s1,s2):
        mt=o.data.materials[0]; N=mt.node_tree.nodes; L=mt.node_tree.links; b_=next(n for n in N if n.type=='BSDF_PRINCIPLED'); g_=N.new('ShaderNodeNewGeometry'); at_=N.new('ShaderNodeVectorMath'); at_.operation='DISTANCE'; at_.inputs[1].default_value=(TX,TY,h(TX,TY)-50); L.new(g_.outputs['Position'],at_.inputs[0])
        def mt_(op,a,b=0):
            x=N.new('ShaderNodeMath'); x.operation=op
            for i,v in enumerate((a,b)):
                if hasattr(v,'node'): L.new(v,x.inputs[i])
                else: x.inputs[i].default_value=v
            return x
        away=mt_('SUBTRACT',mt_('MULTIPLY',mt_('POWER',at_.outputs['Value'],.72).outputs[0],.07).outputs[0],0); film.key(away.inputs[1],'default_value',[4*math.pi*f/last for f in range(last+1)],first)
        w_=mt_('MAXIMUM',mt_('COSINE',away.outputs[0]).outputs[0],0); L.new(mt_('ADD',mt_('MULTIPLY',mt_('MULTIPLY',w_.outputs[0],w_.outputs[0]).outputs[0],62).outputs[0],34).outputs[0],b_.inputs['Emission Strength'])
# the field computer, open on an equipment case
from computers import console,laptop
cz=h(CX,CY); MC=[o for o in asset('old_military_crate','_a$') if 'cloth' not in o.name]; mid=next(o for o in MC if o.name.startswith('old_military_crate_a')).location.copy()
from computers import on_top
for i in range(2):   # two of them, so it clears the grass
    q=Euler((0,0,.12+.11*i)); bx_=[inst(o,Vector((CX,CY,cz+.10+.285*i))+q.to_matrix()@(o.location-mid),q[:],1) for o in MC]
at_=laptop('field',(CX,CY-.03,max(on_top(o,CX,CY,.45) for o in bx_ if 'lid' in o.name or 'lid' in o.data.name)),math.radians(10),console('Nokia','Software Engineer','2020 to 2021','#8dffe6','#032a2c'),4.5,(.4,1,.88),6,rugged=True,scale=1.5)
world(f'{LIB}/hdri/qwantani_dusk_2_4k.hdr',200 if FILM or len(A)<4 else float(A[3]),.15,.13,.5,(.26,.66,1.0))
sun((.62,-.42,-.5),1.3,(.55,.80,1),1.5); lt=[lamp((-3.2,3.2,3.4),170,(.42,.9,1),.6,look=(0,0,1))]; lamp((TX-4,TY-7,h(TX-4,TY-7)+.6),1700,(.55,1,.92),.4,'SPOT',look=(TX,TY,bz+13)); lamp((TX+5,TY-6,h(TX+5,TY-6)+.6),1500,(.6,.95,1),.4,'SPOT',look=(TX,TY,bz+9)); lamp((TX,TY-2,top-3.4),1500,(.3,1,.85),1.0)
fog((2700,2300,90),(0,1150,-14),.0005,(.75,.95,1),.55,grad=(-24,14,.18)); fog((60,40,16),(0,14,6),.0045,(.8,1,1),.6)
lt.append(lamp((2.6,-3.6,3.0),70,(.75,.86,1),1.2,look=(0,0,1))); FILM and film.carry(e,lt); print('built',flush=True)
if FILM: film.run('first-signal',A[1:],{'console':at_,'tower':(TX,TY,top-6.6)},.72,first)
else: camera((-.5,-7.5,1.38),(.62,4,2.25),35,2.8,7.6); finish(A[2],.72)
