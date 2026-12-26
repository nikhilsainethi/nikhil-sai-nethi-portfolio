import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
A=sys.argv[sys.argv.index('--')+1:]; FILM=A[0]=='film'; TALL=FILM and A[1]=='tall'; S=reset(); FILM or cycles(1920,1080,int(A[1]),scale=int(A[0])); r=random.Random(5); R=r.uniform
px=lambda y: .9*math.sin(y*.09)+.045*y+.0009*y*y
def H(x,y):
    e=.5*fbm(x,y,.07,3)+.06*fbm(x,y,.6,3); d=min(112,max(0,y-12)); return e*(.25+.75*min(1,abs(x-px(y))/3)) - .0052*d**2 + 58*math.exp(-((x-120)**2/5200+(y-262)**2/2600))+ (3.0*math.exp(-((x+26)**2+(y-34)**2)/260)) -min(0,0)
z0=H(0,0); h=lambda x,y:max(H(x,y)-z0,-61)
g=grid('near',-34,40,-12,70,.28,h); g2=grid('mid',-260,330,66,420,2.6,lambda x,y:h(x,y)-.1)
m=M('dry'); a=m.tex('forrest_ground_01',.4,hsv=(.49,.75,1.25),tint=(1,.78,.42),bump=.4); b=m.tex('rocky_trail',.33,hsv=(.5,.7,1.25),bump=.5); at=m.n('ShaderNodeAttribute',attribute_name='path'); 
def mix(x,y,t):
    n=m.n('ShaderNodeMix',data_type=t); m.lk(at.outputs['Fac'],n.inputs[0]); i=dict(RGBA=(6,7,2),FLOAT=(2,3,0),VECTOR=(4,5,1))[t]; m.lk(x,n.inputs[i[0]]); m.lk(y,n.inputs[i[1]]); return n.outputs[i[2]]
m.use(mix(a[0],b[0],'RGBA'),mix(a[1],b[1],'FLOAT'),mix(a[2],b[2],'VECTOR')); at=g.data.attributes.new('path','FLOAT','POINT'); at.data.foreach_set('value',[max(0,min(1,(1.0-abs(v.co.x-px(v.co.y))+.35*fbm(v.co.x,v.co.y,1.4,3))*2)) for v in g.data.vertices]); g.data.materials.append(m.m); g2.data.materials.append(m.m)
gd=recolor(asset('grass_medium_02','_[a-e]$'),.475,.95,1.9,(1,.84,.50)); gt=recolor(asset('grass_medium_01','LOD1$'),.415,.85,1.9,(1,.80,.42))
nx,ny=1.95,4.2   # the notebook, open on a bench beside the path
def F(n,x0,x1,y0,y1,s0,s1,k,clear=.8,th=-.55):
    P=[]
    for _ in range(n):
        x,y=R(x0,x1),R(y0,y1)
        if math.hypot(x-nx,y-ny)<.66 or (nx-1.0<x<nx+.5 and ny-3.2<y<ny) or (nx+.45<=x<nx+2.0 and ny-1.9<y<ny+.5): continue   # room for the bench
        if abs(x-px(y))<clear*R(.8,1.5) or fbm(x,y,.35,2,3)<R(th,th+.55): continue
        P.append(((x,y,h(x,y)-.015),(R(-.2,.2),R(-.2,.2),R(0,6.3)),R(s0,s1),r.randrange(k)))
    return P
scatter('d1',gd,F(33000,-8,8,-7.4,17,1.1,2.1,len(gd))); scatter('d2',gt,F(19000,-8,8,-7.4,17,1.0,2.2,len(gt))); scatter('d3',gd,F(26000,-30,34,10,46,2.2,3.8,len(gd),1.0)); scatter('d4',gd,F(9000,-34,40,44,70,4,6,len(gd),1.0))
sh=recolor(asset('shrub_01','_[a-d]_LOD0$'),.47,.8,.8); scatter('s',sh,F(160,-14,14,-2,30,1.6,3.4,len(sh),2.2))
i1=asset('island_tree_01','tree_01_LOD1$')[0]; i2=asset('island_tree_02','tree_02_LOD1$')[0]; ja=asset('jacaranda_tree','tree_LOD1$')[0]
for x,y,s,rz,o in [(-10.5,13,1.5,1,i1),(-20,30,1.9,2,i2),(33,30,1.9,4,i1),(-26,38,1.8,3,i1),(30,46,1.6,1,i2)]+[(R(-120,150),R(80,230),R(1.6,3),R(0,6),r.choice([i1,i2])) for _ in range(70)]: inst(o,(x,y,h(x,y)-.15*s),(0,0,rz),s)
bark=0
# bay, bridge and the far hills
water(-62,-6000,6000,120,14000,(.02,.05,.06),(.05,.16),.5,.12,flow=.05)
fh=grid('far',-7000,7000,6200,9400,70,lambda x,y:-64+max(0,(y-6400))**.5*7.5*(1+.8*fbm(x,y,.0006,5))*min(1,(y-6200)/500)); fm=M('farm',Roughness=.95); fm.b.inputs['Base Color'].default_value=(.10,.10,.065,1); fh.data.materials.append(fm.m)
cm=M('conc',Roughness=.8); cm.b.inputs['Base Color'].default_value=(.42,.41,.38,1); B0,B1=Vector((-2600,2500,0)),Vector((1500,5400,0)); d=B1-B0; L_=d.length; ang=math.atan2(d.y,d.x); boxes('bridge',[((B0.x+B1.x)/2,(B0.y+B1.y)/2,-52+0,L_,22,3,ang)]+[(B0.x+d.x*t,B0.y+d.y*t,-64,5,20,13,ang) for t in [i/110 for i in range(110)]]+[(B0.x+d.x*t,B0.y+d.y*t,-64,7,20,28+18*(1-abs(t-.62)/.08),ang) for t in [.54+.016*i for i in range(11)]]+[(B0.x+d.x*.62,B0.y+d.y*.62,-26,L_*.10,20,4,ang)],cm.m)
tn=M('town',Roughness=.8); tn.b.inputs['Base Color'].default_value=(.45,.42,.38,1); bx=[]
for _ in range(2600): x,y=R(-1300,1300),R(330,1000); bx.append((x,y,-62,R(8,26),R(8,22),R(4,10),R(0,1.6)))
boxes('town',bx,tn.m); boxes('land',[(0,640,-63,3000,720,1.6,0)],fm.m); scatter('tt',[i1],[((R(-1300,1300),R(330,1000),-62),(0,0,R(0,6)),R(1.6,3),0) for _ in range(3000)])
# campus on the next hill
w=windows('camp',(.55,.50,.42),0,0,2.6,3.4,(.30,.72),(.32,.72),glass=.08); rf=M('roof',Roughness=.8); rf.b.inputs['Base Color'].default_value=(.24,.085,.045,1); B_=[]; Rf=[]
for x,y,wd_,dp,ht in [(92,236,30,12,9),(128,246,22,14,13),(158,240,34,12,8),(112,262,18,14,12),(146,268,26,13,11),(180,258,20,12,9),(74,250,18,11,7)]: q=h(x,y)-3; a_=R(-.25,.25); B_.append((x,y,q,wd_,dp,ht+3,a_)); Rf.append((x,y,q+ht+3,wd_+1.2,dp+1.2,.8,a_))
boxes('campus',B_,w); boxes('roofs',Rf,rf.m)
for _ in range(150): x,y=R(40,220),R(215,290); inst(r.choice([i1,i2]),(x,y,h(x,y)-.4),(0,0,R(0,6)),R(1.5,3.2))
pn=None if len(A)>3 and A[3]=='np' and not FILM else airliner((22,185,55),(math.radians(-5),math.radians(-7),math.radians(-118)))
# the notebook
nz=min(h(nx+dx,ny+dy) for dx in (-.6,.6) for dy in (-.2,.2)); from computers import bench; top_=bench('bench',(nx+.28,ny,nz),math.radians(-9))
pg=ui('<div style="width:1200px;height:800px;background:#efe3c6;display:flex;font-family:Bradley Hand,Noteworthy,cursive;color:#27344f">'
 '<div style="flex:1;padding:80px 60px;border-right:3px solid #b9a982;font-size:74px;line-height:1.25">MS, Computer Science<div style="font-size:50px;margin-top:40px">Cal State East Bay<br>Hayward, California<br>2022 to 2023</div></div>'
 '<div style="flex:1;padding:70px 50px"><svg width="480" height="620" fill="none" stroke="#27344f" stroke-width="7"><path d="M240 60v70M240 190l-120 110M240 190l120 110M120 360l-70 110M120 360l70 110M360 360l70 110"/><g fill="#efe3c6"><circle cx="240" cy="160" r="40"/><circle cx="120" cy="330" r="40"/><circle cx="360" cy="330" r="40"/><circle cx="50" cy="500" r="34"/><circle cx="190" cy="500" r="34"/><circle cx="430" cy="500" r="34"/></g></svg></div></div>','notebook',1200,800)
nm=M('page',Roughness=.8); ti=nm.n('ShaderNodeTexImage'); ti.image=img(pg); dim=nm.n('ShaderNodeHueSaturation'); dim.inputs['Value'].default_value=.46; nm.lk(ti.outputs[0],dim.inputs['Color']); nm.lk(dim.outputs[0],nm.b.inputs['Base Color']); cv=M('cover',Roughness=.6); cv.b.inputs['Base Color'].default_value=(.20,.035,.025,1)
W_,H_,n_=.66,.44,24; V_=[]; 
for j in (0,1):
    for i in range(n_+1): u=i/n_; V_.append(((u-.5)*W_,(j-.5)*H_,.012+.030*math.sin(math.pi*abs(2*u-1))**.7*(1 if abs(2*u-1)>.03 else 0)))
me=bpy.data.meshes.new('pages'); me.from_pydata(V_,[],[(i,i+1,n_+2+i,n_+1+i) for i in range(n_)]); uv=me.uv_layers.new(); uv.data.foreach_set('uv',[c for l in me.loops for c in ((l.vertex_index%(n_+1))/n_,l.vertex_index//(n_+1))]); me.polygons.foreach_set('use_smooth',[True]*n_); me.materials.append(nm.m)
nb=link(bpy.data.objects.new('notebook',me)); tilt=Euler((math.radians(24),0,math.radians(-9))); nb.location=(nx,ny,top_+.10); nb.rotation_euler=tilt
bpy.ops.mesh.primitive_cube_add(size=1); cb_=bpy.context.object; cb_.matrix_world=Matrix.LocRotScale(Vector((nx,ny,top_+.10)),tilt,Vector((W_+.025,H_+.025,.018))); cb_.data.materials.append(cv.m)
COAT=(.055,.10,.16)
if FILM:
    import film; e=film.walker('plain',COAT); first,last=film.walk(A[1],e,px,h)
    way=pn.rotation_euler.to_matrix()@Vector((0,1,0)); mid=pn.location.copy(); film.key(pn,'location',[mid+way*((66 if TALL else 110)*(f/last-(.5 if TALL else .45))) for f in range(-1,last+2)],first-1)   # the plane crosses the bay
    for o in asset('vintage_suitcase','_01_'): inst(o,(nx+1.5,ny+.1,h(nx+1.5,ny+.1)+.35),(0,0,math.radians(18)),1)   # set down by the bench
else: explorer((0,0,0),math.radians(-5),'case',COAT)
world(f'{LIB}/hdri/kloppenheim_06_8k.hdr',180,.75,.95,1.1); sun((.70,.10,-.30),8.5,(1,.70,.40),.6)
fog((14000,10000,420),(0,5060,100),.00006,(.95,.93,.95),.5)
print('built',flush=True)
if FILM: film.run('across-the-ocean',A[1:],{'notebook':nb.location.copy()},0,first)
else: camera((-.5,-7.5,1.42),(.62,4,2.15),35,4,7.6); finish(A[2],0)
