import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
A=sys.argv[sys.argv.index('--')+1:]; FILM=A[0]=='film'; TALL=FILM and A[1]=='tall'; S=reset(); FILM or cycles(1920,1080,int(A[1]),scale=int(A[0])); r=random.Random(12); R=r.uniform
WZ=-2.6
# pier deck: separate worn planks
dm=[]
for k in range(3):
    m=M(f'deck{k}'); c,ro,n,_=m.tex('weathered_planks',.55,box=True,coord='Object',bump=.5,hsv=(.5,.75,(.62,.75,.5)[k]))
    m.use(c,ro,n); mr=m.n('ShaderNodeMapRange'); mr.inputs[3].default_value=.22; mr.inputs[4].default_value=.85; m.lk(ro,mr.inputs[0]); m.lk(mr.outputs[0],m.b.inputs['Roughness']); dm.append(m.m)
y=-9.5; X0,X1=-6.6,7.4
while y<10.5:
    x=X0
    while x<X1:
        L_=min(R(2.6,4.6),X1-x+R(0,.12)); bpy.ops.mesh.primitive_cube_add(size=1,location=(x+L_/2,y,-.035+R(-.003,.003)),rotation=(R(-.004,.004),R(-.0008,.0008),R(-.002,.002))); o=bpy.context.object; o.scale=(L_-.012,.193,.07); o.data.materials.append(r.choice(dm)); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); b=o.modifiers.new('b','BEVEL'); b.width=.008; b.segments=2; o.data.transform(Matrix.Translation((R(0,9),R(0,9),0))); o.location.x-=0; v=o.data.vertices; cx=sum(q.co.x for q in v)/len(v); cy=sum(q.co.y for q in v)/len(v); o.location=o.location-Vector((cx,cy,0)); x+=L_
    y+=.202
pw=asset('modular_wooden_pier','poles')
beam=M('beam'); c,ro,n,_=beam.tex('brown_planks_05',.5,box=True,coord='Object',bump=.6,hsv=(.5,.7,.4)); beam.use(c,ro,n)
boxes('edge',[(0.4,10.65,-.1,14.4,.32,.30,0),(-6.75,.5,-.1,.32,20.4,.30,0),(7.55,.5,-.1,.32,20.4,.30,0)],beam.m); tube('piles',[((x,10.8,-5),(x,10.8,1.0),.17) for x in (-6.6,-2.4,2.2,7.2)]+[((-6.9,y,-5),(-6.9,y,.95),.17) for y in (6,1.5,-3)]+[((7.7,y,-5),(7.7,y,.95),.17) for y in (6,1.5)],.17,beam.m,sides=20)
rp=M('rope',Roughness=.95); rp.b.inputs['Base Color'].default_value=(.32,.25,.15,1); sg=[]
for (a,b) in [((-6.6,10.8),(-2.4,10.8)),((-2.4,10.8),(2.2,10.8)),((2.2,10.8),(7.2,10.8)),((-6.9,6),(-6.6,10.8)),((-6.9,1.5),(-6.9,6)),((7.7,6),(7.2,10.8))]:
    for s in range(20): t0,t1=s/20,(s+1)/20; f=lambda t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,.82-.34*(1-(2*t-1)**2)); sg.append((f(t0),f(t1),.026))
tube('rope',sg,.026,rp.m,sides=8)
# crates, barrels, lamp
W2=asset('wooden_crate_02'); W1=asset('wooden_crate_01'); MC=asset('old_military_crate','_a$'); BA=asset('wine_barrel_01')
def put(obs,x,y,z,rz,s,off=0): 
    return [inst(o,Vector((x,y,z))+Matrix.Rotation(rz,3,'Z')@((o.location-Vector((off,0,0)))*s),(0,0,rz),s) for o in obs]
for x,y,z,rz,s in [(4.9,5.2,0,.2,1.75),(5.1,5.3,.88,.35,1.6),(6.3,6.4,0,1.4,1.75),(5.9,3.6,0,1.1,1.5)]: put(W2,x,y,z,rz,s)
for x,y,z,rz,s in [(3.75,6.4,0,.6,1.7),(6.1,3.6,.74,.3,1.5)]: put(W1,x,y,z,rz,s)
for x,y,s in [(6.6,4.7,1.05),(3.5,7.6,1.05),(6.9,7.7,1.0)]: put(BA,x,y,0,R(0,6),s)
SL=asset('street_lamp_01')[0]
for x,y in [(-3.6,6.4),(-6.1,-2.5)]: inst(SL,(x,y,0),(0,0,.3),1.12); lamp((x,y,3.72),150,(1,.62,.28),.10); 
bpy.ops.mesh.primitive_uv_sphere_add(radius=.07,location=(-3.6,6.4,3.70)); bpy.context.object.data.materials.append(emit('bulb',(1,.6,.25),70))
# brick warehouses along the left quay
fz={o.name:o for o in asset('modular_factory_facade','^(wall_window_tall_large_0[1-3]|window_tall_large_0[1-3]|wall_window_centered_large_01|window_centered_large_01|wall_pier_standard_01|cornice0[12]_standard_standard_01|crown_standard_standard_01|wall_door_garage_centered_01|door_garage_centered_01|base_standard_standard_01)$')}
rl=emit('room',(1,.58,.24),5.5); rd=M('roomd'); rd.b.inputs['Base Color'].default_value=(.01,.01,.012,1); RM=[]
bpy.ops.mesh.primitive_plane_add(size=1); pl=bpy.context.object; pl.data.materials.append(rl); pl.hide_render=True; bpy.ops.mesh.primitive_plane_add(size=1); pd=bpy.context.object; pd.data.materials.append(rd.m); pd.hide_render=True
def facade(org,ang,bays,fl,lit=.4,z=0,style='tall'):
    Q=Matrix.Rotation(ang,3,'Z'); o3=Vector(org)
    def P(n,x,zz,yy=0): inst(fz[n],o3+Q@Vector((x,yy,zz)),(0,0,ang),1)
    for f_ in range(fl):
        for b in range(bays):
            x=(b+1)*3; zz=z+.75+f_*3
            if f_==0 and b%4==1 and b+1<bays: P('wall_door_garage_centered_01',x+3,zz-.0); P('door_garage_centered_01',x+3,zz); continue
            if f_==0 and b%4==2: continue
            k=r.choice('123'); n='tall_large_0'+k if style=='tall' else 'centered_large_01'; P('wall_window_'+n,x,zz); P('window_'+n,x,zz); on=r.random()<lit; q=(pl if on else pd).copy(); link(q); q.hide_render=False; q.matrix_world=Matrix.Translation(o3+Q@Vector((x-1.5,.42,zz+1.6)))@Q.to_4x4()@Euler((math.pi/2,0,0)).to_matrix().to_4x4()@Matrix.Diagonal((2.9,2.7,1,1))
    for b in range(bays):
        x=(b+1)*3; P('base_standard_standard_01',x,z); P('cornice01_standard_standard_01',x,z+3.75); P('cornice02_standard_standard_01',x,z+.75+fl*3-.2); P('crown_standard_standard_01',x,z+.75+fl*3)
    for b in range(0,bays+1,2):
        for f_ in range(fl): P('wall_pier_standard_01',b*3,z+.75+f_*3,-.0)
bk=M('brick'); c,ro,n,_=bk.tex('mossy_brick',.35,box=True,coord='Object',hsv=(.5,.8,.6)); bk.use(c,ro,n); qz=WZ+2.2; st=M('quay'); c,ro,n,_=st.tex('mossy_stone_wall',.28,box=True,coord='Object',hsv=(.5,.6,.55)); st.use(c,ro,n)
qx=-13.0; boxes('quay',[(qx-20,40,-6,40+4,100,6+qz,0)],st.m)
facade((qx-1.5,14,0),math.pi/2,9,4,.45,qz); boxes('b1',[(qx-1.5-7,14+13.5,qz,13,26.8,12.6,0)],bk.m); facade((qx-15.5,14,0),0,4,4,.4,qz); 
facade((qx-2.5,45,0),math.pi/2,8,5,.42,qz,'c'); boxes('b2',[(qx-2.5-7,57,qz,13,23.8,15.6,0)],bk.m)
rt=M('rooftop',Roughness=.8); rt.b.inputs['Base Color'].default_value=(.03,.028,.028,1); boxes('chim',[(qx-5,24,qz+12.5,1.3,1.3,3.4,0),(qx-6,35,qz+12.5,1.3,1.3,2.8,0),(qx-6,55,qz+15.5,1.5,1.5,3.8,0)],bk.m)
for k in range(5): lamp((qx-.6,18+k*7,qz+3.4),130,(1,.6,.28),.15)
# cranes
cs=steel('crane',(.05,.085,.10),.5,.18); hz=steel('hook',(.5,.5,.5),.35,.2)
cabg=emit('cabg',(1,.62,.30),1.6)
def crane(x,y,H_,out,back,ang,load=None):
    Q=Matrix.Rotation(ang,3,'Z'); b=Vector((x,y,WZ+1.5)); [lattice('leg',b+Vector((sx*2.6,sy*2.6,0)),b+Vector((sx*.9,sy*.9,H_*.35)),.55,.55,6,cs,.05) for sx in (-1,1) for sy in (-1,1)]; lattice('mast',b+Vector((0,0,H_*.33)),b+Vector((0,0,H_)),1.8,1.6,12,cs,.075); t=b+Vector((0,0,H_)); lattice('jib',t+Q@Vector((-back,0,0)),t+Q@Vector((out,0,1.2)),1.5,.7,20,cs,.055); lattice('apex',t,t+Vector((0,0,5.5)),1.5,.3,4,cs,.05)
    ap=t+Vector((0,0,5.5)); tube('ties',[(ap,t+Q@Vector((out*.86,0,1.6)),.035),(ap,t+Q@Vector((out*.45,0,1.4)),.035),(ap,t+Q@Vector((-back,0,.6)),.035)],.035,cs); boxes('cab',[(t.x+1.6*math.cos(ang),t.y+1.6*math.sin(ang)-1.2,t.z-2.3+zz,w_,w_+.1,hh,ang) for zz,hh,w_ in ((0,.75,1.4),(1.55,.25,1.5))],rt.m); boxes('cabg',[(t.x+1.6*math.cos(ang),t.y+1.6*math.sin(ang)-1.2,t.z-1.6,1.3,1.4,.9,ang)],cabg); boxes('cabm',[(t.x+1.6*math.cos(ang)+dx*math.cos(ang)-dy*math.sin(ang),t.y+1.6*math.sin(ang)-1.2+dx*math.sin(ang)+dy*math.cos(ang),t.z-1.6,.08,.08,.95,ang) for dx in (-.65,0,.65) for dy in (-.7,.7)],rt.m); cw=t+Q@Vector((-back+1,0,-2)); boxes('cw',[(cw.x,cw.y,cw.z+.5,2.6,.5,1.5,ang),(cw.x+.9*math.cos(ang),cw.y+.9*math.sin(ang),cw.z+.7,.35,1.5,1.3,ang)],rt.m)
    return lambda d:t+Q@Vector((d,0,.2+1.2*d/out))
j=crane(17,42,21,24,9,math.radians(197)); jp=j(17); lz=9.4; crate=Vector((jp.x,jp.y,lz+1.1)); ld=put(W2,jp.x,jp.y,lz,.5,4.4); cb_=tube('cable',[((0,0,0),(0,0,-1),.03),((.3,0,0),(.3,0,-1),.03)],.03,hz); cb_.location=jp; cb_.scale.z=jp.z-lz-4.4
ld+=[tube('sling',[((jp.x,jp.y,lz+4.5),(jp.x+a,jp.y+b,lz+2.1),.025) for a in (-1,1) for b in (-2,2)],.03,hz),boxes('hk',[(jp.x+.15,jp.y,lz+4.2,.5,.35,.7,0)],hz)]
def lift(first,last):   # the crate rises while it slides out towards the clouds
    global crate
    import film; e=link(bpy.data.objects.new('load',None)); e.location=crate; film.carry(e,ld); at=[(j(14.5+5*film.smooth(f/last)),-2.4+5.2*film.smooth(f/last)) for f in range(-1,last+2)]
    film.key(e,'location',[(p.x,p.y,crate.z+up) for p,up in at],first-1); film.key(cb_,'location',[p.copy() for p,_ in at],first-1); film.key(cb_,'scale',[(1,1,p.z-lz-4.4-up) for p,up in at],first-1); crate=e
j=crane(-3.5,96,24,26,10,math.radians(12)); jp=j(15); put(W2,jp.x,jp.y,11,1.0,4.4); tube('cable',[(jp,(jp.x,jp.y,15.4),.05)],.05,hz)
# boat
B0_=set(S.objects)
hl=M('hull',Roughness=.35); hl.b.inputs['Base Color'].default_value=(.36,.03,.02,1); wb=M('wb',Roughness=.4); wb.b.inputs['Base Color'].default_value=(.7,.68,.62,1)
b=lathe('hullm',[(-7,1.1,.6),(-6.8,1.9,.3),(-3,2.3,0),(2,2.3,0),(5,1.6,.35),(7,.7,.8),(8.2,.05,1.2)],hl.m,32); b.scale=(1,1,.75); b.location=(13.5,26,WZ+.35); b.rotation_euler=(0,0,math.radians(78)); boxes('cabin',[(15.2,26.4,WZ+1.6,4.2,2.6,2.3,math.radians(-12))],windows('cb',(.7,.68,.62),1,3,1.4,2.3,(.2,.8),(.45,.85),((1,.75,.45),)*3)); tube('bm',[((12.5,26,WZ+1.5),(12.5,26,WZ+8),.07),((12.5,26,WZ+7.6),(18,27,WZ+3.6),.02),((12.5,26,WZ+7.6),(7,25,WZ+2),.02)],.07,wb.m); BT=[o for o in S.objects if o not in B0_]
# skyline
sk=[windows(f'sky{k}',(.035,.04,.055),(.16,.26,.10)[k],2.6,3.0,3.6,(.30,.70),(.30,.68),seed=k,glass=.05) for k in range(3)]; L3=[[],[],[]]
for _ in range(330):
    x=R(-620,760); y=R(620,1050); c_=math.exp(-((x-90)/190)**2)+.55*math.exp(-((x+330)/110)**2); L3[r.randrange(3)].append((x,y,-3,R(20,46),R(20,46),R(9,30)+c_*R(8,95)*R(.4,1),R(-.5,.5)))
L3[0]+= [(205,760,-3,38,24,212,.5),(-40,820,-3,42,42,190,0)]; L3[2]+=[(95,800,-3,34,34,150,.2),(-330,850,-3,40,36,128,.3)]
for m,l in zip(sk,L3): boxes('sk',l,m)
cl=[(12,300)]; ct=M('stone',Roughness=.7); ct.b.inputs['Base Color'].default_value=(.42,.38,.33,1); boxes('customs',[(64,560,-3,19,19,104,.1),(64,560,101,14,14,17,.1),(64,560,118,8,8,10,.1)],sk[1]); ck=ui('<svg width="600" height="600" viewBox="-300 -300 600 600"><rect x="-300" y="-300" width="600" height="600" fill="#e8c98c"/><circle r="270" fill="#f6dfa8" stroke="#3a2f22" stroke-width="16"/>'+''.join(f'<rect x="-8" y="-250" width="16" height="52" fill="#3a2f22" transform="rotate({i*30})"/>' for i in range(12))+'<rect x="-13" y="-140" width="26" height="160" fill="#2a2018" transform="rotate(200)"/><rect x="-9" y="-215" width="18" height="235" fill="#2a2018" transform="rotate(48)"/></svg>','clock',600,600); V_=[(63+5*math.cos(i*math.pi/24),549.3,92+5*math.sin(i*math.pi/24)) for i in range(48)]; me=bpy.data.meshes.new('ck'); me.from_pydata(V_,[],[tuple(range(48))]); uv=me.uv_layers.new(); uv.data.foreach_set('uv',[x for l in me.loops for x in (.5+.46*math.cos(l.vertex_index*math.pi/24),.5+.46*math.sin(l.vertex_index*math.pi/24))]); me.materials.append(screen('ck',ck,1.5,.6)); link(bpy.data.objects.new('ck',me))
boxes('shore',[(40,860,-4,2200,560,1.8,0)],rt.m); water(WZ,-1500,1500,-60,900,(.01,.022,.032),(.55,2.2),.42,.05,flow=.012)
# cloud banks with cargo half sunk into them
for i,(x,y,z,sz,cs_) in enumerate([(-15,88,31,(19,9,6.2),[((.36,.03,.02),1.5,.42,.05)]),(13,100,39,(23,10,7.2),[((.02,.20,.20),-7,-.35,.0),((.50,.30,.04),4.5,.22,-.04)]),(44,92,28,(18,9,6),[((.42,.13,.03),-4,.5,.03)])]):
    cloudpuff((x,y,z-4),sz,.9,i+3,30,.5,glow=.085); 
    for c,dx,a_,tl in cs_: o=container(c,(x+dx,y-4.2,z-.2),a_,1.25); o.rotation_euler=(tl,tl*.6,a_)
COAT=(.016,.032,.085)
if FILM:
    import film; e=film.walker('plain',COAT); first,last=film.walk(A[1],e,lambda y:film.STRAIGHT*y,lambda x,y:0); lift(first,last)
    bo=link(bpy.data.objects.new('boat',None)); bo.location=(13.5,26,WZ); film.carry(bo,BT); film.key(bo,'rotation_euler',[(0,math.radians(1.3*math.sin(f/13)),0) for f in range(last+1)],first); film.key(bo,'location',[(13.5,26,WZ+.035*math.sin(f/10+1)) for f in range(last+1)],first)
else: explorer((0,0,0),math.radians(-4),'plain',COAT)
from computers import console,post
at_=post('dock',(2.3,4.4,0),math.radians(9),console('Verisk','Software Co-op','Sep to Dec 2023','#a5ece2','#0a1c33'),3.4,(.6,.95,.9),7)
sun((-.86,-.12,-.13),4.2,(1,.52,.28),1.2); S.cycles.volume_bounces=2
world(f'{LIB}/hdri/small_harbour_sunset_8k.hdr',180 if FILM or len(A)<4 else float(A[3]),.34,.42,1.25,(.80,.88,1.15)); lt=[lamp((-3,-5,6),240,(1,.72,.48),1.0,look=(0,0,1))]; FILM and film.carry(e,lt)
fog((3000,1300,240),(0,600,100),.00055,(.86,.90,1),.6)
print('built',flush=True)
if FILM: film.run('cargo',A[1:],{'console':at_,'crates':crate},.35,first,volume_bounces=2)
else: camera((-.5,-7.5,1.42),(.62,4,2.35),35,4,7.6); finish(A[2],.35)
