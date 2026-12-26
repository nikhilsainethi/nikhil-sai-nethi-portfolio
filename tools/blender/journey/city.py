import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
A=sys.argv[sys.argv.index('--')+1:]; FILM=A[0]=='film'; TALL=FILM and A[1]=='tall'; S=reset(); FILM or cycles(1920,1080,int(A[1]),scale=int(A[0])); r=random.Random(33); R=r.uniform
# wet road with puddles
g=grid('road',-14,14,-14,90,.5,lambda x,y:-.012*abs(x)*.6+.012*fbm(x,y,.5,2)); m=M('asphalt',**{'Specular IOR Level':.6}); c,ro,n,_=m.tex('asphalt_02',.35,hsv=(.5,.6,.42),bump=.7,normal=.8); geo=m.n('ShaderNodeNewGeometry'); nz=m.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.42; nz.inputs['Detail'].default_value=5; m.lk(geo.outputs['Position'],nz.inputs['Vector']); mr=m.n('ShaderNodeMapRange'); mr.inputs[1].default_value=.44; mr.inputs[2].default_value=.56; m.lk(nz.outputs[0],mr.inputs[0])
rx=m.n('ShaderNodeMix'); m.lk(mr.outputs[0],rx.inputs[0]); rx.inputs[2].default_value=.03; rx.inputs[3].default_value=.30; m.lk(rx.outputs[0],m.b.inputs['Roughness']); m.lk(c,m.b.inputs['Base Color']); nx=m.n('ShaderNodeMix',data_type='VECTOR'); m.lk(mr.outputs[0],nx.inputs[0]); m.lk(geo.outputs['True Normal'],nx.inputs[4]); m.lk(n,nx.inputs[5]); m.lk(nx.outputs[1],m.b.inputs['Normal']); g.data.materials.append(m.m)
SW=6.0; cw=M('kerb'); c,ro,n,_=cw.tex('concrete_wall_006',.5,box=True,coord='Object',hsv=(.5,.6,.45)); cw.use(c,ro,n); cw.b.inputs['Roughness'].default_value=.3; boxes('kerbs',[(s*(SW+.2),38,-.1,2.6,104,.26,0) for s in (-1,1)],cw.m)
# apartment blocks both sides
fz={o.name:o for o in asset('modular_urban_apartments_facade','^(wall_window_centered_(large|double|small)_0[123]|window_centered_(large|double|small)_0[123]|crown_standard_standard_01|cornice_standard_standard_01|wall_door_window_small_0[1-8]|door_window_small_0[1-8]|base_standard_01|wall_pier_standard_01)$')}
warm=[emit('rw',(1,.60,.26),3.4),emit('rc',(.55,.85,1),2.6),emit('rp',(1,.28,.45),2.2)]; dk=M('rd',Roughness=.4); dk.b.inputs['Base Color'].default_value=(.008,.009,.011,1); RP=[]
for q in warm+[dk.m]: bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,-300)); p=bpy.context.object; p.data.materials.append(q); RP.append(p)
bl=M('blk'); bl.b.inputs['Base Color'].default_value=(.03,.03,.034,1)
def block(x,y0,bays,fl,side,z=.14):
    ang=math.pi/2 if side<0 else -math.pi/2; Q=Matrix.Rotation(ang,3,'Z'); o3=Vector((x,y0 if side<0 else y0+bays*3,z)); P=lambda n,u,zz,yy=0: inst(fz[n],o3+Q@Vector((u,yy,zz)),(0,0,ang),1)
    kinds=[r.choice(['large_01','double_01','small_01','large_02','double_02']) for _ in range(bays)]
    for f_ in range(fl):
        zz=f_*3
        for b in range(bays):
            u=(b+1)*3
            if f_==0: k=str(r.randint(1,8)); P('wall_door_window_small_0'+k,u,zz); P('door_window_small_0'+k,u,zz)
            else: P('wall_window_centered_'+kinds[b],u,zz); P('window_centered_'+kinds[b],u,zz)
            on=r.random()<(.85 if f_==0 else .42); q=RP[r.choices([0,1,2],[.6,.3,.1])[0] if on else 3].copy(); link(q); q.matrix_world=Matrix.Translation(o3+Q@Vector((u-1.5,.9 if f_==0 else .55,zz+1.5)))@Q.to_4x4()@Euler((math.pi/2,0,0)).to_matrix().to_4x4()@Matrix.Diagonal((2.95,2.9,1,1))
            if f_ in (1,4,7): P('cornice_standard_standard_01',u,zz-.1)
            if f_==fl-1: P('crown_standard_standard_01',u,zz+3)
    boxes('body',[(x+side*5.2,y0+bays*1.5,z,8.6,bays*3-.05,fl*3+.4,0)],bl.m); return x
LX,RX=-7.4,7.4
for y0,b,f_ in [(-12,5,7),(3.3,4,9),(15.6,5,7),(31,4,11),(43.5,6,9)]: block(LX,y0,b,f_,-1)
for y0,b,f_ in [(-12,4,9),(.3,5,7),(15.6,4,10),(28,5,8),(43.5,6,10)]: block(RX,y0,b,f_,1)
# aircon, pipes, fire escapes, shutters
ac=asset('exterior_aircon_unit','unit$|rusted$'); FE=asset('modular_fire_escape'); 
for s,X in ((-1,LX),(1,RX)):
    for _ in range(46): y=R(-3,58); inst(r.choice(ac),(X-s*.28,round(y/3)*3+(.3 if s<0 else .35),3.1+3*r.randint(1,6)+.0),(0,0,-s*math.pi/2+math.pi),R(.8,1.0))
    for y in (6.2,18.8,30.5): 
        a=math.pi/2 if s<0 else -math.pi/2; Q=Matrix.Rotation(a,3,'Z')
        for f_ in range(1,5):
            for o in FE:
                if not re.search('platform_middle|railing_middle|stairs',o.name): continue
                inst(o,Vector((X,y,.14+3*f_+(-.0)))+Q@Vector((o.location.x-FE[0].location.x if False else 0,-.0,0)),(0,0,a),1)
pp=steel('pipe',(.20,.21,.22),.45,.3); tube('pipes',[((X-s*.16,y,.2),(X-s*.16,y,R(18,27)),R(.05,.10)) for s,X in ((-1,LX),(1,RX)) for y in [R(-2,58) for _ in range(16)]],.07,pp,sides=10)
wr=M('wire',Roughness=.6); wr.b.inputs['Base Color'].default_value=(.006,.006,.007,1); sg=[]
for _ in range(34):
    y=R(4,52); a=Vector((LX,y,R(6.5,19))); b=Vector((RX,y+R(-7,7),R(6.5,19))); sag=R(.4,1.7)
    for i in range(18): f=lambda t:a.lerp(b,t)-Vector((0,0,sag*(1-(2*t-1)**2))); sg.append((f(i/18),f((i+1)/18),R(.012,.03)))
tube('wires',sg,.02,wr.m,sides=6)
# signs
def sign(name,html,w,h,loc,rot,sw,sh,st,cl,e=60):
    im=ui(html,'sg_'+name,w,h); m=screen('sg_'+name,im,st,.2); panel(loc,rot,sw,sh,m); Q=Euler(rot).to_matrix(); n=Q@Vector((0,0,1)); boxes('sb',[(loc[0]-n.x*.09,loc[1]-n.y*.09,loc[2]-sh/2-.06,(sw+.12) if abs(n.y)>.7 else .15,.15 if abs(n.y)>.7 else (sw+.12),sh+.12,0)],wr.m); l=bpy.data.lights.new('sl','AREA'); l.energy=e; l.color=cl; l.shape='RECTANGLE'; l.size=sw; l.size_y=sh; o=link(bpy.data.objects.new('sl',l)); o.location=Vector(loc)+n*.12; o.rotation_euler=(Q@Euler((math.pi,0,0)).to_matrix()).to_euler()
# on a tall screen the left side of the street is out of view, so the signs that open change places with two that do not
AT=dict(hardware=(-5.9,13.6,6.75),chips=(6.0,17.2,8.6),fix=(-5.6,8.3,3.75),noodle=(5.4,9.6,4.35),late=(5.8,25.5,5.4))
if TALL: AT.update(hardware=(5.6,17.2,8.9),chips=(-5.9,13.6,6.75),fix=(5.15,11.5,4.2),noodle=(-5.6,8.3,3.75),late=(4.9,25.5,5.2))
F_=(math.pi/2,0,0); V=lambda t,c,fs,bg='#050507',lh=1.02,x='': f'<div style="background:{bg};width:100%;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff;font-weight:800;font-size:{fs}px;line-height:{lh};text-align:center;text-shadow:0 0 6px {c},0 0 22px {c},0 0 50px {c};{x}">{t}</div>'
sp=lambda w:'<br>'.join(w)
sign('hardware',V(sp('HARDWARE'),'#ff2d55',150,'#12030a',.98),220,1300,AT['hardware'],F_,1.12,5.9,7,(1,.16,.30),420)
sign('noodle',V('NOODLES<div style="font-size:60px;margin-top:14px">open all night</div>','#ffab2e',150,'#180a02'),900,330,AT['noodle'],F_,3.1,1.15,7,(1,.62,.2),200)
sign('chips',V(sp('CHIPS'),'#27e0ff',190,'#02141a',1.0),260,1080,AT['chips'],F_,1.35,5.6,7,(.15,.85,1),420)
sign('fix',V('REPAIR<br>LAB 7','#7dff6a',150,'#041204',1.05),640,420,AT['fix'],F_,1.9,1.25,6,(.4,1,.35),130)
sign('late',V('NIGHT<br>SHIFT','#c06bff',170,'#0d0418',1.05),640,440,AT['late'],F_,2.6,1.8,7,(.7,.3,1),260)
sign('uptime',V('<div style="font-size:88px;color:#bff4ff">ALL RACKS</div>ONLINE','#1fc7ff',180,'linear-gradient(#03222e,#04101c)'),900,520,(-4.6,24.5,11.4),F_,4.4,2.5,5,(.2,.75,1),420)
sign('solder',V(sp('SOLDER'),'#ff7a1a',150,'#160601',1.0),220,1000,(-5.9,32,8.4),F_,1.3,5.9,7,(1,.4,.1),320)
sign('tea',V('TEA','#ff4f9a',200,'#16020c'),520,300,(5.15,5.6,5.15),F_,1.5,.85,6,(1,.25,.55),90)
# elevated train crossing the street
TY_=39; tm=windows('train',(.18,.20,.22),1,2.6,1.7,3.2,(.14,.86),(.44,.76),((.85,.95,1),)*3); trn=boxes('train',[(0,TY_,9.5,70,3.0,3.2,0)],tm); bc=steel('beam',(.10,.12,.13),.5,.3); boxes('rail',[(0,TY_,8.3,60,4.4,.9,0),(0,TY_-2.3,8.9,60,.12,.55,0)]+[(s*6.7,TY_,0,1.0,1.4,8.4,0) for s in (-1,1)],bc); lamp((0,TY_-3,11),500,(.75,.9,1),1.0)
# the data centre at the end of the street
DY=66; cm=M('dcwall',Roughness=.5); c,ro,n,_=cm.tex('concrete_wall_006',.2,box=True,coord='Object',hsv=(.5,.5,.35)); cm.use(c,ro,n); OW,OH=5.0,8.2
boxes('dc',[(-(OW+20),DY,0,40,3,15,0),((OW+20),DY,0,40,3,15,0),(0,DY,OH,2*OW,3,15-OH,0)],cm.m); fl_=M('dcfloor',Roughness=.07); fl_.b.inputs['Base Color'].default_value=(.25,.28,.32,1); boxes('dcf',[(0,DY+20,-.05,2*OW+3,44,.1,0)],fl_.m); 
ed=emit('edge',(.55,.92,1),26); boxes('frame',[(s*OW,DY-1.6,0,.16,.12,OH,0) for s in (-1,1)]+[(0,DY-1.6,OH,2*OW+.16,.12,.16,0)]+[(s*7.5,DY-1.6,1,.10,.1,13,0) for s in (-1,1)]+[(0,DY-1.6,z,26,.1,.10,0) for z in (11.5,14.6)],ed)
rk=M('rack',Roughness=.35,Metallic=.4); tc=rk.n('ShaderNodeNewGeometry'); vs=rk.n('ShaderNodeVectorMath',operation='MULTIPLY'); vs.inputs[1].default_value=(17,17,15); rk.lk(tc.outputs['Position'],vs.inputs[0]); fl2=rk.n('ShaderNodeVectorMath',operation='FLOOR'); rk.lk(vs.outputs[0],fl2.inputs[0]); wn=rk.n('ShaderNodeTexWhiteNoise'); rk.lk(fl2.outputs[0],wn.inputs['Vector']); cr=rk.n('ShaderNodeValToRGB'); cr.color_ramp.interpolation='CONSTANT'; e=cr.color_ramp.elements; e[0].color=(.0,.01,.015,1); e[1].position=.87; e[1].color=(.05,.75,1,1); q=e.new(.945); q.color=(.2,1,.45,1); q=e.new(.975); q.color=(1,.45,.1,1); rk.lk(wn.outputs['Value'],cr.inputs[0]); rk.lk(cr.outputs[0],rk.b.inputs['Emission Color']); rk.b.inputs['Emission Strength'].default_value=9; rk.b.inputs['Base Color'].default_value=(.02,.024,.03,1)
boxes('racks',[(s*3.6,DY+3+i*.72,0,2.0,.66,6.2,0) for i in range(52) for s in (-1,1)],rk.m); boxes('rackf',[(s*2.595,DY+2.64+i*.72,0,.03,.06,6.3,0) for i in range(53) for s in (-1,1)]+[(s*2.595,DY+22,z,.03,39,.05,0) for z in (0.05,2.05,4.15,6.2) for s in (-1,1)]+[(s*3.6+q,DY+2.62,0,.06,.05,6.3,0) for s in (-1,1) for q in (-1,-.33,.33,1)],bl.m); boxes('strip',[(s*1.5,DY+22,OH-.7,.22,42,.08,0) for s in (-1,1)],emit('strip',(.80,.95,1),9)); boxes('back',[(0,DY+42,0,2*OW+2,.2,OH,0)],emit('back',(.40,.80,1),2.2)); boxes('ceil',[(0,DY+22,OH,2*OW+2,44,.2,0)],bl.m)
o=link(bpy.data.objects.new('door',bpy.data.lights.new('door','AREA'))); o.data.energy=230; o.data.color=(.55,.88,1); o.data.shape='RECTANGLE'; o.data.size=2*OW-1; o.data.size_y=OH-1; o.location=(0,DY-1.9,OH/2); o.rotation_euler=(-math.pi/2,0,0); o.data.spread=math.radians(110)
# towers beyond
tw=[windows(f'tw{k}',(.03,.035,.045),(.35,.5,.25)[k],4,1.9,3.0,(.25,.75),(.3,.7),((1,.66,.34),(.55,.85,1),(.95,.35,.6)),seed=k+9) for k in range(3)]; TL=[[],[],[]]
for _ in range(90): x=R(-120,120); y=R(135,290); TL[r.randrange(3)].append((x,y,0,R(14,26),R(14,26),R(45,125)*(1.15-abs(x)/220),R(-.2,.2)))
for m_,l in zip(tw,TL): boxes('tw',l,m_)
tube('beam',[((0,DY+8,15),(0,DY+8,420),1.6)],1.6,emit('beamm',(.35,.75,1),1.1),sides=24); boxes('crown',[(0,DY,15,10,3.4,.25,0)],ed)
# crowd on the pavements and in the road
C=[]
for _ in range(120):
    y=R(2.5,54); x=R(-5.6,5.6)
    if abs(x)<1.25+.02*y or any((x-c[0])**2+(y-c[1])**2<.45 for c in C) or (y<7 and abs(x)<2.6): continue
    C.append((x,y,.0 if abs(x)<4.9 else .16,(0 if r.random()<.62 else math.pi)+R(-.35,.35),R(.92,1.06)))
C+=[(-2.7,2.4,0,.1,1.0),(3.3,3.4,0,math.pi+.2,.98),(-4.3,.6,0,.25,1.03),(4.6,.2,0,-.1,.95)]; FILM or crowd(C,.55)
tc_=asset('metal_trash_can','can$|lid$'); cb=asset('concrete_road_barrier','LOD1$')
for x,y in ((-6.2,1.6),(6.3,5.4),(-6.3,10.6)):
    for o in tc_: inst(o,Vector((x,y,.16))+o.location-tc_[0].location,(0,0,.4),1.05)
# steam from the vents
for i,(x,y) in enumerate([(-4.4,9.5),(4.6,14),(-3.6,22)]): smoke(f'st{i}',(x,y,.1),5.5,.3,1.9,(1.4*(1 if x<0 else -1),1),.55,i,up=.02)
SH=0 if FILM or len(A)<4 else float(A[3]); COAT=(.030,.036,.044)
CX,CY=2.55,5.4   # the street's own computer
if FILM:
    import film; from crowd import crowd as walking; e=film.walker('plain',COAT); ground=lambda x,y:-.0072*abs(x); first,last=film.walk(A[1],e,lambda y:film.STRAIGHT*y,ground)
    walking(104,film.route(film.along(lambda y:film.STRAIGHT*y,film.SPEED*last),ground,0,last),first,last,[Vector((CX,CY))])
    film.key(trn,'location',[(-14+28*f/last,0,0) for f in range(-1,last+2)],first-1)
else: explorer((0,SH,0),math.radians(-4),'plain',COAT)
lt=[lamp((-2.6,SH-3.4,4.2),260,(1,.55,.35),.8,look=(0,SH,1.1)),lamp((3.2,SH-2.2,3.6),240,(.3,.8,1),.7,look=(0,SH,1.1))]
if FILM: film.carry(e,lt)   # the street's light stays on the explorer
from computers import kiosk,poster
at_=kiosk('street',(CX,CY,-.02),math.radians(11),poster('Google','Software Engineer,<br>AI Infrastructure','Since September 2026','#84f7ec','linear-gradient(#0b2a4a,#07122b)'),3.0,(.5,.92,1),26)
world(f'{LIB}/hdri/hansaplatz_4k.hdr',0,.03,.02,.6,(.55,.75,1.1)); sun((.2,.3,-.9),.05,(.5,.65,1),10)
fog((44,74,60),(0,25,29),.0050,(.78,.88,1),.55); fog((500,220,300),(0,232,149),.0032,(.62,.78,1),.5)
print('built',flush=True)
if FILM: film.run('machine-city',A[1:],{'console':at_,'hardware':(AT['hardware'][0],AT['hardware'][1],AT['hardware'][2]+(1.5 if TALL else 0)),'toolkit':AT['fix'],'certifications':AT['late'],'doors':(0,DY-1.6,3.4)},.3,first)
else: camera((-.5+.35*(SH>0),SH-7.5,1.42),(.62-.5*(SH>0),SH+4,2.35),35,3.2,7.6); finish(A[2],.3)
