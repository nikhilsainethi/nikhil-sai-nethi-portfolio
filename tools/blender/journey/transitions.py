import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
A=sys.argv[sys.argv.index('--')+1:]; mode,PCT,SPP,OUT=A[0],int(A[1]),int(A[2]),A[3]; r=random.Random(8); R=r.uniform
S=reset(); cycles(1280,720,SPP,scale=PCT); CAM=((-.5,-7.5,1.42),(.62,4,2.05))
def alpha():
    S.render.film_transparent=True; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.filepath=OUT; bpy.ops.render.render(write_still=True); print('rendered',flush=True)
def std(): S.view_settings.view_transform='Standard'; S.view_settings.look='None'
def rbox(name,w,h,d,rad,mat,bev=.004):
    """rounded slab in XZ, thickness along Y"""
    P=[]; 
    for cx,cz,a0 in ((w/2-rad,h/2-rad,0),(-w/2+rad,h/2-rad,90),(-w/2+rad,-h/2+rad,180),(w/2-rad,-h/2+rad,270)): P+=[(cx+rad*math.cos(math.radians(a0+t*10)),cz+rad*math.sin(math.radians(a0+t*10))) for t in range(10)]
    n=len(P); V=[(x,-d/2,z) for x,z in P]+[(x,d/2,z) for x,z in P]; F=[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); uv=me.uv_layers.new(); 
    for p in me.polygons:
        for li in p.loop_indices: v=me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv=((v.x/w+.5) if p.index!=1 else (.5-v.x/w),v.z/h+.5)
    me.materials.append(mat); o=link(bpy.data.objects.new(name,me)); 
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4; b.limit_method='ANGLE'
    return o
def paper(name,im,rough=.75,trans=.0,back=None,em=0):
    m=M(name,Roughness=rough); t=m.n('ShaderNodeTexImage'); t.image=img(im); m.lk(t.outputs[0],m.b.inputs['Base Color'])
    if em: m.lk(t.outputs[0],m.b.inputs['Emission Color']); m.b.inputs['Emission Strength'].default_value=em
    if trans: 
        tl=m.n('ShaderNodeBsdfTranslucent'); m.lk(t.outputs[0],tl.inputs[0]); mx=m.n('ShaderNodeMixShader'); mx.inputs[0].default_value=trans; m.lk(m.b.outputs[0],mx.inputs[1]); m.lk(tl.outputs[0],mx.inputs[2]); ot=next(n for n in m.N if n.type=='OUTPUT_MATERIAL'); m.lk(mx.outputs[0],ot.inputs[0])
    return m.m
def sheet(name,w,h,mat,curl=.15,wave=.02,seed=0,n=36,twist=0):
    """a loose page in XZ facing -Y, curling along its width"""
    V=[];F=[];q=random.Random(seed); a,b=q.uniform(0,6),q.uniform(0,6)
    for j in range(n+1):
        for i in range(n+1): u,v=i/n-.5,j/n-.5; V.append((u*w,-curl*w*(4*u*u)+wave*w*math.sin(5*v+a+3*u)+wave*w*.6*math.sin(9*u+b)+twist*u*v*w,v*h))
    F=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); uv=me.uv_layers.new(); uv.data.foreach_set('uv',[x for l in me.loops for x in ((l.vertex_index%(n+1))/n,(l.vertex_index//(n+1))/n)]); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.materials.append(mat); return link(bpy.data.objects.new(name,me))
HW="font-family:'Bradley Hand','Noteworthy';color:#1c2f63;"
RULE='background:linear-gradient(90deg,transparent 118px,#e08a8a 118px,#e08a8a 121px,transparent 121px),repeating-linear-gradient(#fbf8ee 0 46px,#b9cbe2 46px 48px);'
def note(name,body,w=900,h=1240): return ui(f'<div style="{RULE}width:100%;height:100%;padding:34px 40px 0 150px;{HW}font-size:44px;line-height:48px">{body}</div>',name,w,h)
sv=lambda b,h=430: f'<svg width="680" height="{h}" viewBox="0 0 680 {h}" fill="none" stroke="#1c2f63" stroke-width="5" stroke-linecap="round" font-family="Bradley Hand" font-size="38">{b}</svg>'
nd=lambda x,y,t: f'<circle cx="{x}" cy="{y}" r="38" fill="#fffdf3"/><text x="{x}" y="{y+13}" text-anchor="middle" fill="#1c2f63" stroke="none">{t}</text>'
def notes():
    N1=note('n1','<b style="font-size:58px">Graphs</b><br><br>shortest path from A to F<br>'+sv('<path d="M80 200L260 80M80 200L260 330M260 80L450 90M260 330L450 320M260 80L450 320M450 90L600 210M450 320L600 210"/><path d="M80 200L260 80L450 320L600 210" stroke="#c0392b" stroke-width="9"/>'+nd(80,200,'A')+nd(260,80,'B')+nd(260,330,'C')+nd(450,90,'D')+nd(450,320,'E')+nd(600,210,'F'))+'<br>visit the closest node first,<br>then relax its neighbours<br><br><b>why it works:</b> no negative<br>edges, so a settled node<br>never gets cheaper')
    N2=note('n2','<b style="font-size:58px">Trees</b><br><br>balanced = O(log n)<br>'+sv('<path d="M340 60L180 180M340 60L500 180M180 180L90 310M180 180L260 310M500 180L420 310M500 180L590 310"/>'+nd(340,60,'8')+nd(180,180,'4')+nd(500,180,'12')+nd(90,310,'2')+nd(260,310,'6')+nd(420,310,'10')+nd(590,310,'14'))+'<br>rotate when one side<br>gets two levels deeper')
    N3=note('n3','<b style="font-size:58px">Distributed systems</b><br><br>pick two when the network splits<br>'+sv('<path d="M340 50L110 370L570 370Z"/><text x="340" y="36" text-anchor="middle" fill="#1c2f63" stroke="none">consistent</text><text x="110" y="416" text-anchor="middle" fill="#1c2f63" stroke="none">available</text><text x="560" y="416" text-anchor="middle" fill="#1c2f63" stroke="none">partitions</text>')+'<br>retries need idempotent writes<br>timeouts are a guess')
    N4=note('n4','<b style="font-size:58px">Operating systems</b><br><br>'+sv('<rect x="40" y="40" width="600" height="80"/><rect x="40" y="150" width="600" height="80"/><rect x="40" y="260" width="600" height="80"/><text x="340" y="92" text-anchor="middle" fill="#1c2f63" stroke="none">processes</text><text x="340" y="202" text-anchor="middle" fill="#1c2f63" stroke="none">kernel</text><text x="340" y="312" text-anchor="middle" fill="#1c2f63" stroke="none">hardware</text>',360)+'<br>a context switch is not free<br>page fault: go to disk, wait')
    return [N1,N2,N3,N4]
def label(name,svc,desc): return ui(f'<div style="background:#f4efe2;width:100%;height:100%;padding:44px;color:#15171c;font-weight:700"><div style="border:7px solid #15171c;height:100%;padding:36px;display:flex;flex-direction:column;justify-content:space-between"><div style="font-size:42px">Ship to: the cloud</div><div style="font-size:{150 if len(svc)<7 else 104}px;font-weight:800;line-height:1">{svc}</div><div style="font-size:42px">{desc}</div><div style="height:200px;background:repeating-linear-gradient(90deg,#15171c 0 7px,transparent 7px 13px,#15171c 13px 16px,transparent 16px 28px,#15171c 28px 40px,transparent 40px 47px)"></div></div></div>',name,900,1100)
def phone_front(): return ui('<div style="background:radial-gradient(120% 70% at 50% 30%,#117a78,#04262e);width:780px;height:1640px;color:#eafffb;text-align:center;padding-top:330px;border-radius:90px"><div style="display:flex;gap:34px;justify-content:center;align-items:flex-end;height:480px">'+''.join(f'<i style="width:76px;height:{130+i*86}px;background:#a5ffe6;border-radius:16px"></i>' for i in range(5))+'</div><div style="font-size:240px;font-weight:800;margin-top:70px;line-height:1">5G</div><div style="font-size:68px;margin-top:20px">Signal found</div></div>','phoneF',780,1640)
PLANE='<svg viewBox="0 0 200 90" width="WW"><path d="M10 52 Q14 44 60 42 L150 38 Q185 38 192 46 Q185 55 150 56 L40 60 Z" fill="#dfe5ea"/><path d="M12 52L4 18L22 18L48 44Z" fill="#c8201e"/><path d="M88 46L60 84L74 84L128 48Z" fill="#8c98a4"/><path d="M100 40L84 12L94 12L132 39Z" fill="#aab4be"/></svg>'
def pass_img(plane=True): return ui(f'<div style="background:#f6f1e4;width:1640px;height:780px;color:#17191e;border-radius:60px;overflow:hidden;position:relative"><div style="background:#b91c1c;height:150px;color:#fff;font-size:72px;font-weight:800;padding:34px 70px">Boarding pass</div><div style="position:absolute;left:70px;top:200px;font-size:40px;line-height:1.15">From<div style="font-size:112px;font-weight:800">Bangalore</div><div style="margin-top:26px">To</div><div style="font-size:112px;font-weight:800">Bay Area</div><div style="margin-top:22px;font-size:46px">MS, Computer Science</div></div><div style="position:absolute;left:700px;top:330px">{PLANE.replace("WW","420") if plane else ""}</div><div style="position:absolute;left:1210px;top:150px;bottom:0;border-left:8px dashed #b9b2a0"></div><div style="position:absolute;left:1300px;right:80px;top:210px;bottom:70px;background:repeating-linear-gradient(#17191e 0 9px,transparent 9px 16px,#17191e 16px 20px,transparent 20px 34px,#17191e 34px 50px,transparent 50px 60px)"></div></div>','pass'+('P' if plane else 'E'),1640,780)
def the_phone(rot):
    fr=M('frame',Metallic=1,Roughness=.22); fr.b.inputs['Base Color'].default_value=(.32,.35,.37,1); gl=M('glass',Roughness=.05); gl.b.inputs['Base Color'].default_value=(.004,.004,.005,1); gl.b.inputs['Coat Weight'].default_value=1
    b=rbox('body',.078,.164,.0085,.0125,fr.m,.0022); f=rbox('front',.0755,.1615,.0006,.0115,gl.m,0); f.location.y=-.0043; s=rbox('scr',.072,.158,.0002,.0100,screen('scr',phone_front(),1.5,.06),0); s.location.y=-.0047
    pm=paper('passm',pass_img(),.5); bk=rbox('back',.0755,.1615,.0006,.0115,pm,0); bk.location.y=.0043
    uv=bk.data.uv_layers[0]  # pass is landscape on a portrait back: turn the picture a quarter
    for l in bk.data.loops: v=bk.data.vertices[l.vertex_index].co; uv.data[l.index].uv=(v.z/.1615+.5,v.x/.0755+.5)
    bt=[]; tube('btn',[((.0392,0,z0),(.0392,0,z1)) for z0,z1 in ((.022,.040),(-.002,.014))],.0013,fr.m,sides=10); e=bpy.data.objects.new('ph',None); link(e)
    for o in list(bpy.data.objects):
        if o.name[:4] in ('body','fron','scr','back','btn'): o.parent=e
    e.rotation_euler=rot; return e
def leaves(cols=((.62,.10,.02),(.72,.25,.03),(.75,.42,.06),(.36,.05,.02),(.40,.18,.06))):
    lm=[]
    for k,c in enumerate(cols):
        q=M(f'lf{k}',Roughness=.55); q.b.inputs['Base Color'].default_value=(*c,1); q.b.inputs['Subsurface Weight'].default_value=.25; q.b.inputs['Subsurface Radius'].default_value=(.02,.01,.004)
        O=[(0,-.5),(.07,-.28),(.34,-.36),(.26,-.16),(.52,.02),(.32,.06),(.40,.30),(.17,.20),(0,.52),(-.17,.20),(-.40,.30),(-.32,.06),(-.52,.02),(-.26,-.16),(-.34,-.36),(-.07,-.28)]
        me=bpy.data.meshes.new('leaf'); V=[(0,0,-.02)]+[(x,y,.16*(x*x+y*y)+.05*math.sin(x*5+k)) for x,y in O]; me.from_pydata(V,[],[(0,i+1,(i+1)%16+1) for i in range(16)]); me.materials.append(q.m); o=link(bpy.data.objects.new(f'leaf{k}',me)); o.location=(0,0,-400); lm.append(o)
    return lm
H6=f'{LIB}/hdri/kloppenheim_06_8k.hdr'
if mode in ('phone1','phone2','phone3'):
    rot={'phone1':(math.radians(-6),math.radians(7),math.radians(-24)),'phone2':(math.radians(-5),math.radians(14),math.radians(-74)),'phone3':(0,math.radians(82),math.radians(180))}[mode]
    e=the_phone(rot)
    if mode=='phone3': e.rotation_mode='QUATERNION'; e.rotation_quaternion=(Euler((math.radians(10),0,math.radians(-24))).to_quaternion()@Euler((0,math.radians(9),0)).to_quaternion()@Euler((0,0,math.pi)).to_quaternion()@Euler((0,math.radians(-90),0)).to_quaternion())
    if mode=='phone3': world(H6,180,.9,None,1); sun((.6,.5,-.5),3,(1,.85,.65),2)
    else: world(f'{LIB}/hdri/qwantani_dusk_2_4k.hdr',60,.22,None,.6,(.4,.75,1)); lamp((-.35,-.25,.25),2.4,(.75,1,.95),.12,'AREA',size=.25,look=(0,0,0)); lamp((.3,.22,.12),2.2,(1,.55,.4),.1,'AREA',size=.15,look=(0,0,0))
    camera((0,-.52,0),(0,0,0),50,4,.52); alpha()
elif mode=='plane4':
    pm=paper('passm',pass_img(False),.5); o=rbox('card',.164,.078,.0012,.006,pm,0); o.rotation_euler=(math.radians(-58),math.radians(4),math.radians(-20)); o.location=(-.055,0,-.055)
    p=airliner((.030,-.02,.036),(math.radians(16),math.radians(-10),math.radians(-68))); p.scale=(.0036,)*3
    world(H6,180,.9,None,1); sun((.6,.5,-.5),4,(1,.85,.65),2); camera((0,-.42,0.01),(0,0,0),50,5.6,.42); alpha()
elif mode=='book':
    g=grid('near',-3,3,-1.5,8,.06,lambda x,y:.10*fbm(x,y,.5,3)-.012*max(0,y-1.5)**2*1.2); m=M('dry'); c,ro,n,_=m.tex('forrest_ground_01',1.2,hsv=(.49,.75,1.2),tint=(1,.78,.42),bump=.4); m.use(c,ro,n); g.data.materials.append(m.m)
    gd=recolor(asset('grass_medium_02','_[a-e]$'),.475,.95,1.9,(1,.84,.50)); gt=recolor(asset('grass_medium_01','LOD1$'),.415,.85,1.9,(1,.80,.42)); P=[]
    for _ in range(3800):
        x,y=R(-2.6,2.6),R(-.9,6)
        if abs(x)<.40 and -.8<y<.34: continue
        P.append(((x,y,.10*fbm(x,y,.5,3)-.012*max(0,y-1.5)**2*1.2-.01),(R(-.2,.2),R(-.2,.2),R(0,6.3)),R(.6,1.3)*(1 if y>.3 else .6),r.randrange(len(gd))))
    scatter('g',gd,P[:2400]); scatter('g2',gt,P[2400:])
    N=notes(); pm=[paper(f'pg{i}',n,.8,.12) for i,n in enumerate(N)]; edge=M('edges',Roughness=.9); edge.b.inputs['Base Color'].default_value=(.78,.74,.64,1); cv=M('cover'); c,ro,n,_=cv.tex('brown_leather',5,box=True,coord='Object',bump=.5); cv.use(c,ro,n); T=bpy.data.objects.new('bk',None); link(T)
    W_,H_,nx=.30,.41,40
    def leafpg(side,mat,lift,z0,bend,name):
        V=[]; 
        for j in range(2):
            for i in range(nx+1): t=i/nx; z=z0+.030*math.sin(min(1,t*3.2)*math.pi/2)*math.exp(-t*.8)+lift*math.sin(t*math.pi*.62)*t; V.append((side*(t*W_*math.cos(bend*t)),(j-.5)*H_,z+W_*t*math.sin(bend*t)))
        F=[(i,i+1,nx+2+i,nx+1+i) for i in range(nx)]; me=bpy.data.meshes.new(name); me.from_pydata(V,[],F if side>0 else [f[::-1] for f in F]); uv=me.uv_layers.new(); uv.data.foreach_set('uv',[x for l in me.loops for x in (((l.vertex_index%(nx+1))/nx if side>0 else 1-(l.vertex_index%(nx+1))/nx),float(l.vertex_index//(nx+1)))]); me.polygons.foreach_set('use_smooth',[True]*nx); me.materials.append(mat); o=link(bpy.data.objects.new(name,me)); o.parent=T
    for k in range(9): leafpg(-1,edge.m if k<8 else pm[0],0,.004+k*.0018,.0,f'l{k}'); leafpg(1,edge.m if k<8 else pm[1],0,.004+k*.0018,.0,f'r{k}')
    leafpg(1,pm[2],.07,.022,.75,'t1'); leafpg(1,pm[3],.05,.022,1.35,'t2'); o=boxes('cov',[(-.155,0,-.004,.32,.43,.007,0),(.155,0,-.004,.32,.43,.007,0)],cv.m); o.parent=T
    T.location=(0,-.22,.10*fbm(0,-.2,.5,3)+.035); T.rotation_euler=(math.radians(7),0,math.radians(-9)); world(H6,180,.75,.95,1.1); sun((.70,.25,-.38),7.5,(1,.72,.42),.6); camera((.03,-1.10,.62),(.02,-.17,.07),32,3.5,1.05); finish(OUT,.05)
elif mode in ('pages2','pages3'):
    std(); N=notes(); ms=[paper(f'pg{i}',n,.8,.45) for i,n in enumerate(N)]; lb=[paper('lb'+a,label('lb'+a,a,b),.7,.3) for a,b in (('S3','storage'),('Lambda','functions'),('DynamoDB','tables'),('SQS','queues'))]
    P=[(-1.35,1.5,.42,30,8,0),(1.42,1.7,.30,-34,-6,1),(-.95,2.9,-.75,22,-14,2),(1.05,3.1,-.62,-26,12,3),(-1.75,3.9,.95,38,4,1),(1.9,4.3,1.05,-36,8,2),(.10,4.4,1.18,2,170,0),(-.35,6.2,-1.35,8,6,3),(-2.6,6.0,-.5,40,10,2),(2.7,6.4,-.35,-40,-4,0),(.9,7.2,1.7,-12,-20,1),(-1.3,7.6,1.75,16,14,3),(-3,8.5,1.6,30,0,0),(3.1,9,1.7,-30,0,1),(1.5,8.8,-1.7,-14,10,2),(-1.7,9.5,-1.75,14,-8,1)]
    for i,(x,y,z,ry,rx_,k) in enumerate(P):
        if mode=='pages3' and abs(x)<.6: continue
        mt=ms[k%4] if (mode=='pages2' or i%5==4) else lb[i%4]; o=sheet(f's{i}',.95,1.3 if mt in ms else 1.16,mt,R(-.22,.22),R(.01,.035),i,twist=R(-.3,.3)); o.location=(x,y,z); o.rotation_euler=(math.radians(rx_*.8 if abs(rx_)<100 else 12),math.radians(R(-24,24)),math.radians(ry))
    if mode=='pages3':
        h_=M('hold'); ot=next(n for n in h_.N if n.type=='OUTPUT_MATERIAL'); ho=h_.n('ShaderNodeHoldout'); h_.lk(ho.outputs[0],ot.inputs[0]); wp=M('wpaper',Roughness=.8); wp.b.inputs['Base Color'].default_value=(.90,.87,.78,1); y=3.4; ww,wh=2.05,1.153
        boxes('win',[(0,y,wh/2,ww+.34,.012,.17,0),(0,y,-wh/2-.17,ww+.34,.012,.17,0),(-ww/2-.085,y,-wh/2,.17,.012,wh,0),(ww/2+.085,y,-wh/2,.17,.012,wh,0)],wp.m); panel((0,y,0),(math.pi/2,0,0),ww,wh,h_.m)
    world(H6,180,.62,None,.8); sun((.45,.70,-.55),2.6,(1,.90,.74),2); lamp((0,7,0),160 if mode=='pages2' else 60,(1,.95,.85),1.5); camera((0,-.1,0),(0,4,0),24,2.8,2.6); alpha()
elif mode.startswith('leaf'):
    LM=leaves(); P=[]
    if mode=='leaf1': P=[((R(-4.5,5.5),R(-4.6,10),R(.3,6)),(R(0,6),R(0,6),R(0,6)),R(.07,.11),r.randrange(5)) for _ in range(46)]+[((R(-1.5,1.4),R(-6.3,-5.2),R(.6,2.3)),(R(0,6),R(0,6),R(0,6)),R(.05,.07),r.randrange(5)) for _ in range(4)]
    if mode=='leaf2': P=[((R(-6,7),R(-4.6,14),R(.05,6.5)),(R(0,6),R(0,6),R(0,6)),R(.07,.11),r.randrange(5)) for _ in range(330)]+[((R(-1.6,1.5),R(-6.4,-5),R(.5,2.4)),(R(0,6),R(0,6),R(0,6)),R(.05,.08),r.randrange(5)) for _ in range(12)]
    if mode=='leaf3':
        for _ in range(1500):
            t=r.random(); a=R(0,6.283); y=-4.8+22*t; rr=R(2.1,3.1)+.05*y; c=(.0+.05*y,1.42+.06*y); P.append(((c[0]+math.cos(a)*rr,y,c[1]+math.sin(a)*rr*.92+R(-.3,.3)),(R(0,6),R(0,6),R(0,6)),R(.07,.13),r.randrange(5)))
    scatter('air',LM,P); world(f'{LIB}/hdri/kiara_1_dawn_8k.hdr',180,.8,None,1); sun((.80,.10,-.27),7,(1,.66,.38),.7); camera(*CAM,35,3.2,7.6)
    alpha()
elif mode.startswith('warp'):
    # streaks around the line of sight; p = how far the jump has gone
    p={'warp2':.35,'warp3':1,'warp4':.7}[mode]; LM=leaves(); c0=Vector(CAM[0]); ax=(Vector(CAM[1])-c0).normalized(); u=ax.orthogonal().normalized(); v=ax.cross(u); cols=[((1,.33,.04),7),((1,.58,.14),8),((1,.14,.03),5),((.10,.55,1),9),((.75,.92,1),12),((1,.18,.55),8),((.35,.25,1),8)]; seg=[[] for _ in cols]
    n={'warp2':900,'warp3':5200,'warp4':1500}[mode]
    for _ in range(n):
        d=R(3.5,90)**1.0; a=R(0,6.283); rr=R(2.0,3.4) if r.random()<.55 else R(3.4,15); rr*=1 if mode!='warp4' else 1.3; q=c0+ax*d+(u*math.cos(a)+v*math.sin(a))*rr; L_=(R(.5,2.2) if mode=='warp2' else R(4,26)*(.35+d/60)); warm=max(0,1-d/30) if mode=='warp3' else (1 if mode=='warp2' else .12); k=r.choice([0,1,2]) if r.random()<warm else r.choice([3,4,4,5,6]); seg[k].append((q,q+ax*L_,(.0035+.00115*d)*R(.5,1.6)*(1.0 if mode!='warp2' else 1.4)))
    for (c,s_),sg in zip(cols,seg):
        if sg: tube('w',sg,.01,emit('w',c,s_*{'warp2':.22,'warp3':.20,'warp4':.22}[mode]),sides=5)
    if mode=='warp2': scatter('air',LM,[((q.x,q.y,q.z),tuple(Euler((R(0,6),R(0,6),R(0,6)))),R(.07,.13),r.randrange(5)) for q in [c0+ax*R(2.6,16)+(u*math.cos(a)+v*math.sin(a))*R(1.6,3.2) for a in [R(0,6.283) for _ in range(520)]]])
    if mode=='warp3':
        e=explorer((0,0,0),math.radians(-5),'plain',(.10,.05,.05)); fc=c0+ax*92; bpy.ops.mesh.primitive_uv_sphere_add(radius=2.6,location=fc); bpy.context.object.data.materials.append(emit('core',(.70,.86,1),7)); lamp((-2.4,-2.6,2.6),260,(1,.45,.12),.8,look=(0,0,1)); lamp((2.4,-2.2,2.4),260,(.3,.55,1),.8,look=(0,0,1)); lamp((.4,3.5,2.0),420,(.8,.9,1),.6); fog((60,130,60),(4,58,8),.0012,(1,1,1),.7); g_=M('gl',Roughness=.12); g_.b.inputs['Base Color'].default_value=(.01,.012,.02,1); boxes('fl',[(1.2,18,-.12,2.4,54,.1,-.06)],g_.m)
        w=bpy.data.worlds.new('w'); S.world=w; w.color=(.0006,.0008,.002); w.use_nodes=True; [setattr(n.inputs[0],'default_value',(.0006,.0008,.002,1)) for n in w.node_tree.nodes if n.type=='BACKGROUND']; camera(*CAM,35,3.2,7.6); finish(OUT,.1)
    else: world(f'{LIB}/hdri/kiara_1_dawn_8k.hdr',180,.8,None,1); sun((.80,.10,-.27),7,(1,.66,.38),.7); camera(*CAM,35,3.2,7.6); alpha()
elif mode in ('aisle','core','roof'):
    rk=M('rack',Roughness=.38,Metallic=.5); ge=rk.n('ShaderNodeNewGeometry')
    def cells(sx,sy,sz,thr,seed,st):
        vs=rk.n('ShaderNodeVectorMath',operation='MULTIPLY'); vs.inputs[1].default_value=(sx,sy,sz); rk.lk(ge.outputs['Position'],vs.inputs[0]); f=rk.n('ShaderNodeVectorMath',operation='FLOOR'); rk.lk(vs.outputs[0],f.inputs[0]); wn=rk.n('ShaderNodeTexWhiteNoise',noise_dimensions='4D'); wn.inputs['W'].default_value=seed; rk.lk(f.outputs[0],wn.inputs['Vector']); fr=rk.n('ShaderNodeVectorMath',operation='FRACTION'); rk.lk(vs.outputs[0],fr.inputs[0]); return wn,fr
    G=M('glassf',Roughness=.09); c,ro,n,_=G.tex('concrete_wall_006',.5,box=True,coord='Object',hsv=(.5,.3,.45)); G.lk(c,G.b.inputs['Base Color'])
    if mode in ('aisle','core'):
        met=steel('rackm',(.045,.05,.058),.42,.0); hole=M('perf',Roughness=.6,Metallic=.7); hole.b.inputs['Base Color'].default_value=(.015,.017,.02,1); led=[emit('g',(.12,1,.40),26),emit('c',(.10,.75,1),26),emit('a',(1,.45,.08),24)]
        def rack(M4,U=22,wd=.6,ht=2.2,sd=0):
            q=random.Random(sd); out=[[],[],[],[],[]]   # frame, dark, leds
            def bx(k,x0,x1,z0,z1,y0,y1): out[k].append((x0,x1,z0,z1,y0,y1))
            bx(0,-wd/2,-wd/2+.03,0,ht,-.02,.9); bx(0,wd/2-.03,wd/2,0,ht,-.02,.9); bx(0,-wd/2,wd/2,0,.05,-.02,.9); bx(0,-wd/2,wd/2,ht-.05,ht,-.02,.9); bx(1,-wd/2+.03,wd/2-.03,.05,ht-.05,.05,.8); uh=(ht-.12)/U
            for i in range(U):
                z=.06+i*uh; bx(0 if i%2 else 1,-wd/2+.04,wd/2-.04,z+.004,z+uh-.006,.004+q.random()*.012,.06)
                for _ in range(q.choice([2,3,4,6])): xx=-wd/2+.06+q.random()*(wd-.14); bx(q.choices([2,3,4],[.45,.48,.07])[0],xx,xx+q.choice([.008,.008,.02]),z+uh*.35,z+uh*.35+.009,-.001,.01)
            return out
        proto=[rack(None,sd=s) for s in range(5)]; mats=[met,hole.m]+led; pm=[]
        for pr in proto:
            V=[];F=[];mi=[]
            for k,l in enumerate(pr):
                for x0,x1,z0,z1,y0,y1 in l: n=len(V); V+=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]; F+=[(n,n+1,n+5,n+4),(n+1,n+2,n+6,n+5),(n+2,n+3,n+7,n+6),(n+3,n,n+4,n+7),(n+4,n+5,n+6,n+7)]; mi+=[k]*5
            me=bpy.data.meshes.new('rack'); me.from_pydata(V,[],F); [me.materials.append(x) for x in mats]; me.polygons.foreach_set('material_index',mi); pm.append(me)
        def put(x,y,z,a,s=1): o=link(bpy.data.objects.new('r',r.choice(pm))); o.location=(x,y,z); o.rotation_euler=(0,0,a); o.scale=(s,)*3
    if mode=='aisle':
        for i in range(74):
            for sd in (-1,1): put(sd*1.55,-9+i*.61,0,-math.pi/2 if sd>0 else math.pi/2,1.22); 
        G.b.inputs['Roughness'].default_value=.10; boxes('fl',[(0,14,-.1,9,60,.1,0)],G.m); boxes('ti',[(0,-9+i*.61,-.0005,3.2,.006,.002,0) for i in range(74)],met); boxes('ce',[(0,14,3.55,9,60,.1,0)],met)
        boxes('li',[(0,-6+i*2.6,3.46,1.1,.32,.05,0) for i in range(17)],emit('li',(.82,.95,1),13)); boxes('tr',[(s*.98,14,2.95,.36,60,.10,0) for s in (-1,1)],met); cb=[M(f'cb{i}',Roughness=.5) for i in range(3)]
        for q,c in zip(cb,((.02,.18,.45),(.5,.28,.02),(.05,.05,.06))): q.b.inputs['Base Color'].default_value=(*c,1)
        for i in range(24): x=(-1 if i%2 else 1)*(.84+.012*i); sg=[((x+.03*math.sin(y*.9+i),y,3.08+.02*math.sin(y*1.7+i)),(x+.03*math.sin((y+.6)*.9+i),y+.6,3.08+.02*math.sin((y+.6)*1.7+i))) for y in [-9+.6*k for k in range(72)]]; tube('cab',sg,.013,cb[i%3].m)
        boxes('end',[(0,36,0,3.2,.1,3.5,0)],emit('end',(.62,.92,1),7)); explorer((0,0,0),math.radians(-4),'plain',(.030,.036,.044)); w=bpy.data.worlds.new('w'); S.world=w; fog((8,60,4),(0,14,1.7),.011,(.72,.92,1),.5); lamp((0,-4,3.1),70,(.75,.93,1),.6); camera((-.25,-6.2,1.30),(.12,4,1.62),30,3.2,6.3); finish(OUT,.35)
    if mode=='core':
        rad=5.6; nn=44
        for lv in range(17):
            for i in range(nn): a=2*math.pi*i/nn+lv*.03; put(math.cos(a)*rad,math.sin(a)*rad,-2+lv*2.9,a-math.pi/2,1.22)
        rg=emit('ring',(.45,.88,1),12)
        for lv in range(17): bpy.ops.mesh.primitive_torus_add(major_radius=rad-.12,minor_radius=.025,major_segments=128,minor_segments=8,location=(0,0,-2+lv*2.9+2.78)); bpy.context.object.data.materials.append(rg); bpy.ops.mesh.primitive_torus_add(major_radius=rad-.35,minor_radius=.05,major_segments=128,minor_segments=8,location=(0,0,-2+lv*2.9-.06)); bpy.context.object.data.materials.append(met); bpy.ops.mesh.primitive_torus_add(major_radius=rad+.2,minor_radius=.16,major_segments=96,minor_segments=6,location=(0,0,-2+lv*2.9-.08)); bpy.context.object.data.materials.append(met)
        bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=2.1,depth=.16,location=(0,0,2.92)); bpy.context.object.data.materials.append(G.m); bpy.ops.mesh.primitive_torus_add(major_radius=2.1,minor_radius=.04,major_segments=128,location=(0,0,3.0)); bpy.context.object.data.materials.append(rg); bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=2.6,depth=.1,location=(0,0,48)); bpy.context.object.data.materials.append(emit('sky',(.7,.93,1),40)); explorer((.15,.3,3.0),math.radians(-20),'plain',(.030,.036,.044)); w=bpy.data.worlds.new('w'); S.world=w
        lamp((0,0,40),26000,(.6,.9,1),1.2,'SPOT',look=(0,0,0)); fog((14,14,54),(0,0,25),.0065,(.72,.92,1),.4); lamp((-2.5,-2.5,5.8),160,(.6,.9,1),.6,look=(0,0,4)); camera((-1.0,-4.7,3.25),(.42,1.6,6.5),17,4,5); finish(OUT,.25)
    if mode=='roof':
        c,ro,n,_=G.tex('asphalt_02',.35,hsv=(.5,.4,.4)); G.lk(ro,G.b.inputs['Roughness']); boxes('rf',[(0,5,-.3,46,34,.3,0)],G.m); st=steel('rl',(.12,.13,.14),.4,.1); boxes('par',[(0,21.6,0,46,.35,.55,0)],st); tube('rail',[((x,21.6,.5),(x,21.6,1.35)) for x in range(-22,23,2)]+[((-23,21.6,z),(23,21.6,z)) for z in (.95,1.35)],.03,st)
        ed=emit('ring',(.45,.88,1),18); bx,by=4.4,12
        for rr in (1.5,2.2): bpy.ops.mesh.primitive_torus_add(major_radius=rr,minor_radius=.04,major_segments=128,location=(bx,by,.03)); bpy.context.object.data.materials.append(ed)
        tube('beam',[((bx,by,0),(bx,by,400),.17)],.17,emit('bm',(.45,.85,1),7),sides=32); lamp((bx,by-1.6,1.5),900,(.55,.88,1),.8); ac=asset('exterior_aircon_unit','unit$'); [inst(ac[0],(x,y,0),(0,0,rz),1.6) for x,y,rz in ((-7.5,9,.2),(-9.2,9.4,.1),(12,15,0),(13.6,15,0))]; boxes('hut',[(-13,15,0,5,4,3.2,0)],windows('hw',(.05,.055,.06),.5,4,2.5,3.2)); tube('ant',[((-12,14,3.2),(-12,14,8.5)),((-13.6,15,3.2),(-13.6,15,6.6))],.04,st)
        tw=[windows(f'tw{k}',(.03,.035,.05),(.28,.42,.2)[k],3,1.7,2.9,(.28,.72),(.3,.68),((1,.66,.34),(.55,.85,1),(.95,.35,.6)),seed=k+3) for k in range(3)]; TL=[[],[],[]]
        for _ in range(620): x=R(-480,500); y=R(120,640); TL[r.randrange(3)].append((x,y,-95,R(16,34),R(16,34),R(45,95)+(R(0,75) if r.random()<.3 else 0),R(-.4,.4)))
        for m_,l in zip(tw,TL): boxes('tw',l,m_)
        explorer((0,0,0),math.radians(-14),'plain',(.030,.036,.044)); world(f'{LIB}/hdri/qwantani_dusk_2_4k.hdr',200,.05,.06,.7,(.38,.45,1.05)); lamp((-2.6,-3,3.4),120,(1,.6,.45),.8,look=(0,0,1)); fog((1100,800,300),(0,300,40),.0019,(.62,.72,1),.55); camera((-.5,-7.5,1.42),(.62,4,2.25),35,3.2,7.6); finish(OUT,.45)
