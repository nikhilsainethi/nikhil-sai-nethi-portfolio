import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
A=sys.argv[sys.argv.index('--')+1:]; FILM=A[0]=='film'; TALL=FILM and A[1]=='tall'; S=reset(); FILM or cycles(1920,1080,int(A[1]),scale=int(A[0])); r=random.Random(21); R=r.uniform
px=lambda y: .7*math.sin(y*.13)+.10*y if y>0 else .7*math.sin(y*.13)
TX,TY=10.6,41; CX,CY=2.0,2.75   # the tower, and the stump with the laptop
def H(x,y):
    e=.5*fbm(x,y,.08,3)+.07*fbm(x,y,.6,3); p=min(1,abs(x-px(y))/2.6); d=max(0,y-13); side=max(0,abs(x-px(y))-7)
    return e*(.3+.7*p)-.0065*d**1.95*(1-.86*math.exp(-((x-TX)**2+(y-TY)**2)/130))-.010*side**1.9+2.4*math.exp(-((x-TX)**2+(y-TY)**2)/110)
z0=H(0,0); h=lambda x,y:max(H(x,y)-z0,-70)
g=grid('near',-40,46,-12,74,.28,h); m=M('soil'); a=m.tex('forest_leaves_02',.42,hsv=(.485,1.15,1.05),bump=.6); b=m.tex('rocky_trail',.33,hsv=(.5,.8,.8),bump=.6); at=m.n('ShaderNodeAttribute',attribute_name='path')
def mix(x,y,t):
    n=m.n('ShaderNodeMix',data_type=t); m.lk(at.outputs['Fac'],n.inputs[0]); i=dict(RGBA=(6,7,2),FLOAT=(2,3,0),VECTOR=(4,5,1))[t]; m.lk(x,n.inputs[i[0]]); m.lk(y,n.inputs[i[1]]); return n.outputs[i[2]]
m.use(mix(a[0],b[0],'RGBA'),mix(a[1],b[1],'FLOAT'),mix(a[2],b[2],'VECTOR')); at_=g.data.attributes.new('path','FLOAT','POINT'); at_.data.foreach_set('value',[max(0,min(1,(.85-abs(v.co.x-px(v.co.y))+.4*fbm(v.co.x,v.co.y,1.4,3))*2)) for v in g.data.vertices]); g.data.materials.append(m.m)
# undergrowth, fallen leaves
gr=recolor(asset('grass_medium_02','_[a-e]$'),.47,.8,1.2,(1,.84,.55)); fe=recolor(asset('fern_02'),.43,1.0,1.1,only='fern'); ro=asset('rock_moss_set_01') 
def F(n,x0,x1,y0,y1,s0,s1,k,clear=.8,th=-.4):
    P=[]
    for _ in range(n):
        x,y=R(x0,x1),R(y0,y1)
        if (2.2<x<4.4 and 3.4<y<6.3) or math.hypot(x-CX,y-CY)<.75 or (CX-.7<x<CX+.4 and CY-2.4<y<CY): continue   # room for the trail sign and the stump
        if abs(x-px(y))<clear*R(.8,1.5) or fbm(x,y,.35,2,3)<R(th,th+.6): continue
        P.append(((x,y,h(x,y)-.015),(R(-.2,.2),R(-.2,.2),R(0,6.3)),R(s0,s1),r.randrange(k)))
    return P
scatter('g',gr,F(13300,-10,10,-7.4,21,.9,1.9,len(gr))); scatter('g2',gr,F(9000,-22,28,12,42,1.8,3.2,len(gr))); scatter('f',fe,F(500,-9,9,-5.5,20,.7,1.5,len(fe),1.3)); scatter('ro',ro,F(26,-9,9,-3,18,.5,1.1,len(ro),1.8,-.9))
lm=[]
for k,c in enumerate([(.62,.10,.02),(.72,.25,.03),(.75,.42,.06),(.36,.05,.02),(.40,.18,.06)]):
    q=M(f'lf{k}',Roughness=.55); q.b.inputs['Base Color'].default_value=(*c,1); q.b.inputs['Transmission Weight'].default_value=.0; q.b.inputs['Subsurface Weight'].default_value=.25; q.b.inputs['Subsurface Radius'].default_value=(.02,.01,.004)
    # maple-like leaf, slightly cupped
    O=[(0,-.5),(.07,-.28),(.34,-.36),(.26,-.16),(.52,.02),(.32,.06),(.40,.30),(.17,.20),(0,.52),(-.17,.20),(-.40,.30),(-.32,.06),(-.52,.02),(-.26,-.16),(-.34,-.36),(-.07,-.28)]
    me=bpy.data.meshes.new('leaf'); V=[(0,0,-.02)]+[(x,y,.16*(x*x+y*y)+.05*math.sin(x*5+k)) for x,y in O]; me.from_pydata(V,[],[(0,i+1,(i+1)%16+1) for i in range(16)]); me.materials.append(q.m); o=link(bpy.data.objects.new(f'leaf{k}',me)); o.location=(0,0,-400); lm.append(o)
scatter('fl',lm,[((x,y,h(x,y)+.018),(R(-.4,.4),R(-.4,.4),R(0,6.3)),R(.05,.095),r.randrange(5)) for x,y in ((R(-7,7),R(-7.2,17)) for _ in range(11400))])
air=[((R(-4.5,6),R(-4.6,14),R(.4,6)),(R(0,6),R(0,6),R(0,6)),R(.06,.10),r.randrange(5)) for _ in range(150)]+[((R(-1.6,1.4),R(-6.4,-5.0),R(.5,2.4)),(R(0,6),R(0,6),R(0,6)),R(.05,.07),r.randrange(5)) for _ in range(9)]; FILM or scatter('air',lm,air)
# autumn trees
LV='leaves|leaf'
def col(o,hh,s,v,t=None): return recolor([o],hh,s,v,t,only=LV)[0]
i1=asset('island_tree_01','tree_01_LOD1$')[0]; i2=asset('island_tree_02','tree_02_LOD1$')[0]; i3=asset('island_tree_03','tree_03_LOD1$')[0]; ja=asset('jacaranda_tree','tree_LOD1$')[0]; ts=asset('tree_small_02','small_02_LOD1$')[0]; fir=asset('fir_tree_01','_[abc]_LOD1$')
AU=[(.29,1.35,1.5),(.33,1.35,1.8),(.375,1.25,2.0),(.26,1.35,1.2),(.41,1.15,1.7)]
T=[[col(o,*c) for c in AU] for o in (i1,i2,i3,ja,ts)]
for x,y,s,rz,o in [(-6.4,4.2,1.75,1,T[0][1]),(-10.5,9.5,.62,2,T[3][0]),(-5.6,12.5,1.5,4,T[4][2]),(7.6,3.6,1.6,3.0,T[0][0]),(12.8,11,.66,1,T[3][2]),(-13,19,2.6,1,T[1][3]),(16,20,2.4,5,T[1][1]),(4.6,-1.6,.8,1,T[4][1]),(-20,24,.7,3,T[3][1]),(22,28,.75,2,T[3][4])]: inst(o,(x,y,h(x,y)-.12*s),(0,0,rz),s)
for x,y,s in [(-17,30,.72),(19,38,.8),(25,34,.9),(-24,36,.95),(14.5,42,.6)]: inst(r.choice(fir),(x,y,h(x,y)-.3),(0,0,R(0,6)),s)
# fire lookout tower
wd=M('wood'); c,ro_,n,_=wd.tex('weathered_planks',.6,box=True,coord='Object',bump=.6,hsv=(.5,.85,.75)); wd.use(c,ro_,n); rf=M('roof',Metallic=.5,Roughness=.45); rf.b.inputs['Base Color'].default_value=(.12,.05,.035,1); gl=M('lit',Roughness=.1); gl.b.inputs['Base Color'].default_value=(.02,.02,.02,1); gl.b.inputs['Emission Color'].default_value=(1,.60,.25,1); gl.b.inputs['Emission Strength'].default_value=5
bz=h(TX,TY)-.2; HT=9.6; w0,w1=2.7,1.75; sg=[]; cr=lambda t:[Vector((TX+sx*(w0+(w1-w0)*t),TY+sy*(w0+(w1-w0)*t),bz+HT*t)) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))]
P0=cr(0)
for i in range(1,5):
    P1=cr(i/4)
    for k in range(4): j=(k+1)%4; sg+=[(P0[k],P1[k],.15),(P1[k],P1[j],.085),(P0[k],P1[j],.06),(P0[j],P1[k],.06)]
    P0=P1
tube('legs',sg,.15,wd.m,sides=8); fz=bz+HT; D=2.75; C=1.85
boxes('deck',[(TX,TY,fz,2*D,2*D,.16,0)]+[(TX+sx*C,TY+sy*C,fz+.16,.16,.16,2.35,0) for sx in (-1,1) for sy in (-1,1)]+[(TX,TY+s*C,fz+.16,2*C,.09,.92,0) for s in (-1,1)]+[(TX+s*C,TY,fz+.16,.09,2*C,.92,0) for s in (-1,1)]+[(TX,TY+s*C,fz+2.36,2*C+.1,.14,.16,0) for s in (-1,1)]+[(TX+s*C,TY,fz+2.36,.14,2*C+.1,.16,0) for s in (-1,1)]+[(TX+q,TY+s*C,fz+1.0,.05,.10,1.4,0) for s in (-1,1) for q in (-.95,0,.95)]+[(TX+s*C,TY+q,fz+1.0,.10,.05,1.4,0) for s in (-1,1) for q in (-.95,0,.95)]+[(TX+sx*D*.97,TY+q*D*.97,fz+.1,.09,.09,1.05,0) for sx in (-1,1) for q in (-1,-.33,.33,1)]+[(TX+q*D*.97,TY+sy*D*.97,fz+.1,.09,.09,1.05,0) for sy in (-1,1) for q in (-.33,.33)]+[(TX,TY+s*D*.97,fz+zz,2*D,.05,.08,0) for s in (-1,1) for zz in (.55,1.07)]+[(TX+s*D*.97,TY,fz+zz,.05,2*D,.08,0) for s in (-1,1) for zz in (.55,1.07)],wd.m)
boxes('glow',[(TX,TY,fz+1.08,2*C-.25,2*C-.25,1.28,0)],gl.m); e_=2.7; zr=fz+2.5; me=bpy.data.meshes.new('roof'); me.from_pydata([(TX-e_,TY-e_,zr),(TX+e_,TY-e_,zr),(TX+e_,TY+e_,zr),(TX-e_,TY+e_,zr),(TX,TY,zr+1.45)],[],[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(3,2,1,0)]); me.materials.append(rf.m); link(bpy.data.objects.new('roof',me)); tube('mastr',[((TX,TY,zr+1.3),(TX,TY,zr+4.0),.03),((TX-.4,TY,zr+3.2),(TX+.4,TY,zr+3.2),.015)],.03,steel('m2')); lamp((TX,TY-3.4,fz+1.6),60,(1,.6,.28),.5)
# zigzag stairs
st=[]; 
for f_ in range(4):
    za,zb=bz+HT*f_/4,bz+HT*(f_+1)/4; w=w0+(w1-w0)*(f_+.5)/4; s=1 if f_%2==0 else -1
    for i in range(12): t=(i+.5)/12; st.append((TX-s*w*.8+s*2*w*.8*t,TY-w+.55,za+(zb-za)*t,.30,.85,.05,0))
    for q in (-.42,.42): sg2=((TX-s*w*.8,TY-w+.55+q,za),(TX+s*w*.8,TY-w+.55+q,zb),.045); tube('str',[sg2],.045,wd.m)
boxes('steps',st,wd.m)
# receding ridges: forest colour close, blue with distance
def ridge(name,y0,y1,x0,x1,step,base,amp,s,seed,cols):
    def f(x,y):
        t=(y-y0)/(y1-y0); prof=math.sin(math.pi*min(1,max(0,t)))**.8; n=.55+.45*fbm(x,(y0+y1)/2,s,5,seed)+.12*fbm(x,y,s*5,4,seed); return base+amp*prof*max(.05,n)+amp*.035*fbm(x,y,s*28,3,seed)
    g=grid(name,x0,x1,y0,y1,step,f); m=M(name,Roughness=.95); nz=m.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.055; nz.inputs['Detail'].default_value=8; nz.inputs['Roughness'].default_value=.75; geo=m.n('ShaderNodeNewGeometry'); m.lk(geo.outputs['Position'],nz.inputs['Vector']); cr=m.n('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=.36; e[0].color=(*cols[0],1); e[1].position=.64; e[1].color=(*cols[-1],1)
    for i,c in enumerate(cols[1:-1]): q=e.new(.36+.28*(i+1)/(len(cols)-1)); q.color=(*c,1)
    m.lk(nz.outputs[0],cr.inputs[0]); m.lk(cr.outputs[0],m.b.inputs['Base Color']); v=m.n('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=.12; m.lk(geo.outputs['Position'],v.inputs['Vector']); bp=m.n('ShaderNodeBump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=7; bp.invert=True; m.lk(v.outputs[0],bp.inputs['Height']); m.lk(bp.outputs[0],m.b.inputs['Normal']); g.data.materials.append(m.m); return f
C1=[(.008,.020,.010),(.020,.030,.012),(.085,.035,.010),(.12,.055,.012),(.018,.028,.012)]
f1=ridge('r1',90,560,-520,560,5,-112,70,.0042,1.7,C1); ridge('r2',600,1500,-1300,1400,11,-150,150,.0021,4.2,C1); ridge('r3',1700,3300,-2800,2900,24,-200,300,.0011,7.7,C1); ridge('r4',3600,6200,-5200,5300,48,-260,520,.00062,2.9,C1); ridge('r5',6800,10500,-9000,9000,90,-300,860,.00037,9.3,C1)
P=[]; far=[T[0][0],T[0][1],T[0][2],T[1][3],T[0][4]]+fir
for _ in range(22000):
    x,y=R(-420,470),95+400*r.random()**1.3
    if abs(x)>60+y*.75: continue
    k=r.randrange(5) if fbm(x,y,.02,3,5)<.22 else 5+r.randrange(len(fir)); P.append(((x,y,f1(x,y)-.5),(0,0,R(0,6)),R(2.2,3.6) if k<5 else R(.55,.95),k))
scatter('fr1',far,P)
sx_=-52 if TALL else -150; smoke('smoke',(sx_,1230,-40),330,5,26,(80,0),.10,2,up=.35)
# the trail sign: two routed boards on a post
qx,qy=3.3,5.5; qz=h(qx,qy); sw_=M('signwood'); c,ro_,n,_=sw_.tex('brown_planks_05',.7,box=True,coord='Object',bump=.5,hsv=(.5,.9,.75)); sw_.use(c,ro_,n)
boxes('post',[(qx,qy,qz-.2,.14,.14,2.4,math.radians(4))],wd.m)
for k,(word,z_,yaw,tip) in enumerate([('Answers',1.90,-8,1),('Runbooks',1.40,6,-1)]):
    im=ui(f'<div style="width:900px;height:260px;background:#4a2a14;color:#f7e3b0;font-family:National Park,Avenir Next,sans-serif;font-weight:700;font-size:150px;line-height:250px;text-align:center">{word}</div>',f'trail{k}',900,260); q=M(f'trail{k}',Roughness=.65); t_=q.n('ShaderNodeTexImage'); t_.image=img(im); q.lk(t_.outputs[0],q.b.inputs['Base Color'])
    L2,H2,T2=1.38,.40,.06; O2=[(-L2/2,-H2/2),(L2/2,-H2/2),(L2/2+.16,0),(L2/2,H2/2),(-L2/2,H2/2)]; O2=[(x*tip,y) for x,y in O2]; O2=O2 if tip>0 else O2[::-1]; n2=len(O2)
    me=bpy.data.meshes.new('board'); me.from_pydata([(x,-T2/2,y) for x,y in O2]+[(x,T2/2,y) for x,y in O2],[],[tuple(range(n2)),tuple(range(2*n2-1,n2-1,-1))]+[(i,i+n2,(i+1)%n2+n2,(i+1)%n2) for i in range(n2)]); uv=me.uv_layers.new(); uv.data.foreach_set('uv',[c for l in me.loops for c in ((me.vertices[l.vertex_index].co.x+L2/2)/L2,(me.vertices[l.vertex_index].co.z+H2/2)/H2)]); me.materials.append(q.m); me.materials.append(sw_.m)
    for i,p_ in enumerate(me.polygons): p_.material_index=0 if i==0 else 1
    o=link(bpy.data.objects.new('board',me)); o.location=(qx,qy-.10,qz+z_); o.rotation_euler=(0,0,math.radians(yaw)); b=o.modifiers.new('b','BEVEL'); b.width=.008; b.segments=2
sign_at=Vector((qx,qy-.1,qz+1.65))
COAT=(.20,.062,.022)
if FILM:
    import film; e=film.walker('plain',COAT); first,last=film.walk(A[1],e,px,h)
    for i in range(190):   # leaves let go all along the path, turning as they fall
        x,y,z,sp,sw,a,b_,c_=R(-4.5,6),R(-4.0,15),R(.8,8.5),R(.022,.038),R(.12,.4),R(0,6.3),R(.03,.11)*r.choice((-1,1)),R(.02,.07)*r.choice((-1,1)); o=lm[r.randrange(5)].copy(); link(o); o.scale=(R(.06,.10),)*3; k=R(14,26); fall=lambda f:max(h(x,y)+.02,h(x,y)+z-sp*f)
        L_=[]
        for f in range(-1,last+2): zz=fall(f); air_=min(1,(zz-h(x,y))/.3); L_.append(((x-.012*f+sw*math.sin(f/k+a),y+sw*.6*math.cos(f/k*1.3+a),zz),(a+b_*f*air_,c_*f*air_,a*2)))
        film.key(o,'location',[l for l,_ in L_],first-1); film.key(o,'rotation_euler',[q for _,q in L_],first-1)
else: explorer((0,0,0),math.radians(-5),'plain',COAT)
world(f'{LIB}/hdri/kiara_1_dawn_8k.hdr',180 if FILM or len(A)<4 else float(A[3]),.62,.85,1.05); from computers import console,laptop
st_=asset('tree_stump_01')[0]; k_=1.35/max(st_.dimensions.x,st_.dimensions.y); cz=h(CX,CY); so_=inst(st_,(CX,CY,cz-.05),(0,0,.8),(k_,k_,k_*1.5)); from computers import on_top; top_=on_top(so_,CX,CY)
at_=laptop('oncall',(CX,CY-.03,top_-.01),math.radians(11),console('Moody’s','Software Engineer','2024 to 2026','#ffcf8f','#2a120c'),4.5,(1,.78,.5),4,scale=1.25)
sun((.80,.10,-.27),8.5,(1,.66,.38),.7)
fog((22000,11000,300),(0,5430,-190),.00017,(.84,.89,1),.55,grad=(-190,60,.05)); fog((22000,11000,1500),(0,5430,560),.000034,(.74,.83,1),.5); fog((90,60,14),(2,22,4),.0022,(1,.92,.84),.6)
print('built',flush=True)
if FILM: film.run('lookout',A[1:],{'console':at_,'tower':(TX,TY-C,fz+1.7),'smoke':(sx_+22,1230,60),'sign':sign_at},.25,first)
else: camera((-.5,-7.5,1.42),(.62,4,2.05),35,3.2,7.6); finish(A[2],.25)
