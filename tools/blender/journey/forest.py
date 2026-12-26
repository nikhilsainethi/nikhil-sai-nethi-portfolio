import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
import time; t0=time.time(); A=sys.argv[sys.argv.index('--')+1:]; FILM=A[0]=='film'   # see film.py
S=reset(); q=random.Random(4)
if not FILM: pct=int(A[0]); spp=int(A[1]); out=A[2]; cycles(1920,1080,spp,scale=pct)
# explorer at origin, camera behind at -Y
px=lambda y: .35*math.sin(y*.16+.2)+.012*y           # path centre
def h(x,y):
    d=abs(x-px(y)); e=.42*fbm(x,y,.13,3)+.10*fbm(x,y,.6,3)+.02*fbm(x,y,3,2); k=min(1,max(0,(d-.55)/2.2)); k=k*k*(3-2*k)
    return e*(.18+.82*k)+.42*k+.018*max(0,abs(x)-5)**1.6 - .05*(1-k)
z0=h(0,0); H=lambda x,y:h(x,y)-z0
g=grid('ground',-34,34,-17.04,62,.16,H)
m=M('ground'); a=m.tex('forest_leaves_02',.42,normal=1,bump=.5,hsv=(.5,.85,.62)); b=m.tex('rocky_trail',.36,normal=1,bump=.5,hsv=(.5,.8,.55))
geo=m.n('ShaderNodeNewGeometry'); at=m.n('ShaderNodeAttribute',attribute_name='path'); nz=m.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.6; nz.inputs['Detail'].default_value=6; m.lk(geo.outputs['Position'],nz.inputs['Vector']); ad=m.n('ShaderNodeMath',operation='ADD'); m.lk(at.outputs['Fac'],ad.inputs[0]); m.lk(nz.outputs[0],ad.inputs[1]); cr=m.n('ShaderNodeMapRange'); cr.inputs[1].default_value=.95; cr.inputs[2].default_value=1.2; m.lk(ad.outputs[0],cr.inputs[0])
def mix(x,y,t='RGBA'):
    n=m.n('ShaderNodeMix',data_type=t); m.lk(cr.outputs[0],n.inputs[0]); i=(6,7,2) if t=='RGBA' else (2,3,0) if t=='FLOAT' else (4,5,1); m.lk(x,n.inputs[i[0]]); m.lk(y,n.inputs[i[1]]); return n.outputs[i[2]]
m.use(mix(a[0],b[0]),mix(a[1],b[1],'FLOAT'),mix(a[2],b[2],'VECTOR')); m.b.inputs['Specular IOR Level'].default_value=.35
at=g.data.attributes.new('path','FLOAT','POINT'); at.data.foreach_set('value',[max(0,1-abs(v.co.x-px(v.co.y))/1.15) for v in g.data.vertices]); g.data.materials.append(m.m)
def slope_ok(x,y,r): return abs(x-px(y))>r
# plants
def ring(n,fn,seed):
    r=random.Random(seed); P=[]
    for _ in range(n):
        p=fn(r)
        if p: P.append(p)
    return P
R=lambda r,a,b:r.uniform(a,b)
def field(x0,x1,y0,y1,pathr,s0,s1,k,dens_noise=.5,tilt=.15,sink=0,thr=-.1):
    def f(r):
        x=R(r,x0,x1); y=R(r,y0,y1)
        if not slope_ok(x,y,pathr*(.8+.5*r.random())) or fbm(x,y,dens_noise,2,7)<thr*1.0+R(r,-.35,.35): return None
        return ((x,y,H(x,y)-sink),(R(r,-tilt,tilt),R(r,-tilt,tilt),R(r,0,6.283)),R(r,s0,s1),r.randrange(k))
    return f
gr=asset('grass_medium_01','LOD1$','geometry_nodes|strand'); gr=[o for o in gr if 'geonodes' not in o.name] or gr
if len(gr)<2: gr=asset('grass_medium_01','LOD1$','geometry_nodes')
fe=asset('fern_02'); ce=asset('celandine_01','_[a-e]_LOD1$'); so=[o for o in asset('shrub_sorrel_01') if o.dimensions.x>.045]; sh=asset('shrub_01','_[a-d]_LOD0$'); ne=asset('nettle_plant','LOD0|_[a-c]$') or asset('nettle_plant'); wd=asset('weed_plant_02'); an=asset('anthurium_botany_01'); ca=asset('calathea_orbifolia_01','_[a-c]$'); pa=asset('pachira_aquatica_01'); s4=asset('shrub_04')
print('assets',len(gr),len(fe),len(ne),len(wd),len(s4),time.time()-t0,flush=True)
scatter('grass',gr,ring(9000,field(-7,7,-9,14,.75,.8,1.7,len(gr),.5),1)); scatter('grassfar',gr,ring(9000,field(-22,22,8,40,1.0,1.4,2.8,len(gr),.3),2))
scatter('fern',fe,ring(620,field(-8,8,-8,16,1.15,.7,1.5,len(fe),.4,.22,.03,.05),3)); scatter('fernfar',fe,ring(1500,field(-24,24,12,42,1.3,1.2,2.4,len(fe),.25,.2,.03),4))
scatter('cel',ce,ring(3600,field(-5,5,-8,9,.62,.6,1.2,len(ce),.8),5)); scatter('sorrel',so,ring(4200,field(-4,4,-8.5,6,.45,1.2,2.4,len(so),1.1),6)); scatter('shrub',sh,ring(1500,field(-11,11,-7,22,1.2,1.6,3.4,len(sh),.5),7)); scatter('weed',wd,ring(520,field(-6,6,-8,12,.8,.8,1.4,len(wd),.7),8)); scatter('nettle',ne,ring(260,field(-10,10,-3,20,1.8,.9,1.6,len(ne),.5),9)); scatter('anth',an,ring(150,field(-10,10,-3,22,1.9,1.4,3.0,len(an),.4),10)); scatter('cala',ca,ring(130,field(-9,9,-6,16,1.7,1.2,2.6,len(ca),.4),11)); scatter('s4',s4,ring(300,field(-16,16,4,34,2.2,1.6,4,len(s4),.4),12))
# the walk starts further back than the storyboard's picture, so plant the first metres too
scatter('grass0',gr,ring(1300,field(-7,7,-12.5,-9,.75,.8,1.7,len(gr),.5),31)); scatter('fern0',fe,ring(100,field(-8,8,-12,-8,1.5,.7,1.4,len(fe),.4,.22,.03,.05),33)); scatter('cel0',ce,ring(800,field(-5,5,-12,-8,.7,.6,1.2,len(ce),.8),35)); scatter('sorrel0',so,ring(1100,field(-4,4,-12.5,-8.5,.5,1.2,2.4,len(so),1.1),36)); scatter('shrub0',sh,ring(95,field(-11,11,-11,-7,1.9,1.4,2.4,len(sh),.5),37)); scatter('anth0',an,ring(20,field(-9,9,-7,-3,2.3,1.4,2.6,len(an),.4),40)); scatter('cala0',ca,ring(22,field(-9,9,-10,-6,2.1,1.2,2.2,len(ca),.4),41))
# rocks, logs, debris
rk=[o for o in asset('rock_moss_set_01')+asset('rock_moss_set_02')]
def rocks(r):
    x=R(r,-12,12); y=R(r,-6,26)
    if not slope_ok(x,y,1.3): return
    s=R(r,.10,.42)*(1.6 if r.random()<.12 else 1); return ((x,y,H(x,y)-.12*s),(R(r,-.3,.3),R(r,-.3,.3),R(r,0,6.3)),s,r.randrange(len(rk)))
scatter('rocks',rk,ring(120,rocks,20)); scatter('pebb',rk,ring(900,lambda r:(lambda x,y:((x,y,H(x,y)-.004),(R(r,0,6),R(r,0,6),R(r,0,6)),R(r,.008,.032),r.randrange(len(rk))))(px(0)+R(r,-1.4,1.4),R(r,-13,14)),21))
br=asset('bark_debris_01')+asset('dry_branches_medium_01'); scatter('deb',br,ring(170,field(-7,7,-8,14,.2,.35,.9,len(br),.6,.2,.0,-.3),22))
lg=asset('dead_tree_trunk_02')[0]; inst(lg,(-3.4,1.2,H(-3.4,1.2)+.12),(0,.03,.5),1.0); inst(asset('dead_tree_trunk')[0],(5.4,6.5,H(5.4,6.5)+.15),(0,0,-.7),1.3); inst(asset('tree_stump_01')[0],(-4.8,4.2,H(-4.8,4.2)-.15),(0,0,1),.8)
# trees
ja=asset('jacaranda_tree','tree_LOD1$')[0]; i1=asset('island_tree_01','tree_01_LOD1$')[0]; i2=asset('island_tree_02','tree_02_LOD1$')[0]; ts=asset('tree_small_02','small_02_LOD1$')[0]
for x,y,s,rz,o in [(-7.6,7.5,1.0,.4,ja),(21,15,1.1,2.2,ja),(-14,24,1.2,4,ja),(17,34,1.25,1.1,ja),(-5,44,1.15,3,ja),(9,52,1.3,5.2,ja),(-20,38,1.3,.9,ja),
  (-5.2,12.5,2.0,1,i1),(7.4,5.2,1.35,4.1,i1),(-10.5,15,2.4,2,i2),(-8,30,2.6,5,i1),(8.5,31,2.6,3,i2),
  (-3.6,8.2,1.5,2,ts),(7.4,16.5,1.8,.5,ts),(-6.8,18,2.2,4,ts),(9.6,8.2,1.6,3.3,ts),(-6.2,2.2,1.3,1.2,ts),(-3.6,24,2.2,5.2,ts),(4.6,26,2.3,2,ts)]: inst(o,(x,y,H(x,y)-.12*s),(0,0,rz),s)
# ruined gate, stone eaten by moss
gate=[o for o in asset('modular_fort_01','thin_gate|thin_straight_03|thin_straight_01$')]; G={o.name.split('fort_01_')[1]:o for o in gate}
def mossy(o,amt=.5):
    for sl in o.material_slots:
        mt=sl.material.copy(); sl.material=mt; N=mt.node_tree.nodes; L=mt.node_tree.links; bs=next(n for n in N if n.type=='BSDF_PRINCIPLED'); src=bs.inputs['Base Color'].links[0].from_socket if bs.inputs['Base Color'].links else None
        g_=N.new('ShaderNodeNewGeometry'); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.9; nz.inputs['Detail'].default_value=9; nz.inputs['Roughness'].default_value=.7; L.new(g_.outputs['Position'],nz.inputs['Vector']); sp=N.new('ShaderNodeSeparateXYZ'); L.new(g_.outputs['Normal'],sp.inputs[0]); mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY_ADD'; mu.inputs[1].default_value=.28; L.new(sp.outputs[2],mu.inputs[0]); L.new(nz.outputs[0],mu.inputs[2]); r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=.62-amt*.3; r.inputs[2].default_value=.70-amt*.2; L.new(mu.outputs[0],r.inputs[0])
        mo=N.new('ShaderNodeTexNoise'); mo.inputs['Scale'].default_value=38; mo.inputs['Detail'].default_value=5; L.new(g_.outputs['Position'],mo.inputs['Vector']); rp=N.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color=(.012,.022,.005,1); rp.color_ramp.elements[1].color=(.085,.115,.022,1); rp.color_ramp.elements[0].position=.3; rp.color_ramp.elements[1].position=.75; L.new(mo.outputs[0],rp.inputs[0])
        dk=N.new('ShaderNodeHueSaturation'); dk.inputs['Value'].default_value=.55; dk.inputs['Saturation'].default_value=.7
        if src: L.new(src,dk.inputs['Color'])
        mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(r.outputs[0],mx.inputs[0]); L.new(dk.outputs[0],mx.inputs[6]); L.new(rp.outputs[0],mx.inputs[7]); L.new(mx.outputs[2],bs.inputs['Base Color'])
        bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.04; bp.inputs['Strength'].default_value=.9; mh=N.new('ShaderNodeMath'); mh.operation='MULTIPLY'; L.new(mo.outputs[0],mh.inputs[0]); L.new(r.outputs[0],mh.inputs[1]); L.new(mh.outputs[0],bp.inputs['Height']); 
        if bs.inputs['Normal'].links: L.new(bs.inputs['Normal'].links[0].from_socket,bp.inputs['Normal'])
        L.new(bp.outputs[0],bs.inputs['Normal'])
gy=11.0; gx=1.35; walls=[]
for k,(nm,x,rz) in enumerate([('wall_thin_gate_01',gx,math.pi/2),('wall_thin_straight_03',gx+6.3,math.pi/2+.12)]):
    if nm in G: o=inst(G[nm],(x,gy,H(gx,gy)-.35-(2.6 if k else 0)),(0,(.02 if k else 0),rz),.72); o.data=o.data.copy(); mossy(o,.55); walls.append(o)
print('scene',time.time()-t0,flush=True)
# leaves climbing the wall and hanging in the gateway
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); r=random.Random(9); P=[]; iv=ce[:3]+sh[:2]
for _ in range(15000):
    x=R(r,gx-6.5,gx+6.5); z=R(r,.0,6.6); 
    if fbm(x*.55,z*.35,1,3,3)+.12*(1-z/6)<R(r,-.05,.32): continue
    hit,loc,nrm,_,ob,_=S.ray_cast(dg,Vector((x,gy-4,H(gx,gy)+z)),Vector((0,1,0)),distance=6)
    if hit and ob.name.startswith('modular_fort'): e=nrm.to_track_quat('Z','Y').to_euler(); P.append((loc,(e.x+R(r,-.5,.5),e.y+R(r,-.5,.5),R(r,0,6.3)),R(r,.55,1.15),r.randrange(3)))
scatter('ivy',ce[:3],P)
V=[]; vm=M('vine',Roughness=.8); vm.b.inputs['Base Color'].default_value=(.05,.035,.018,1)
for _ in range(46):
    if r.random()<.6: x=R(r,gx-3.2,gx+3.2); y=gy-.98; top=H(gx,gy)+5.35; L_=R(r,.6,2.6); x=min(max(x,gx-2.5),gx+2.5)
    else: x=R(r,-7,7); y=R(r,3,9); top=R(r,8.2,9.5); L_=R(r,3.2,6.2)
    cu=bpy.data.curves.new('v','CURVE'); cu.dimensions='3D'; cu.bevel_depth=R(r,.004,.012); sp=cu.splines.new('POLY'); n=16; sp.points.add(n-1); ph=R(r,0,6)
    for i in range(n): t=i/(n-1); p=(x+.10*math.sin(t*4+ph),y+.07*math.cos(t*3+ph),top-L_*t); sp.points[i].co=(*p,1); (V.append((p,(R(r,2.4,3.8),R(r,-.5,.5),R(r,0,6.3)),R(r,.8,1.5),r.randrange(len(sh)))) if r.random()<.8 else 0)
    cu.materials.append(vm.m); link(bpy.data.objects.new('vine',cu))
scatter('vineleaf',sh,V)
# dead terminal on a stone block, still glowing
tx,ty=2.35,2.1; tz=H(tx,ty); b=inst(rk[7 if len(rk)>7 else 0],(tx,ty,tz-.1),(0,0,.5),.42); tv=asset('Television_01')[0]; o=inst(tv,(tx-.05,ty-.12,tz+.44),(0.03,-.05,.30),1.05); D=o.dimensions
import json
sc=bpy.data.images.new('scr',512,384); px_=[0.0]*(512*384*4); rr=random.Random(2)
for row in range(9):
    y0=350-row*36; ln=rr.choice([120,200,260,180,320]); x=40
    while x<40+ln:
        w=rr.choice([12,20,28]); 
        for yy in range(y0-15,y0): 
            for xx in range(x,min(x+w,500)):
                i=(yy*512+xx)*4; px_[i:i+4]=[.10,1.0,.32,1]
        x+=w+9
sc.pixels=px_; sm=M('screen',Roughness=.15); ti=sm.n('ShaderNodeTexImage'); ti.image=sc; sm.lk(ti.outputs[0],sm.b.inputs['Emission Color']); sm.b.inputs['Emission Strength'].default_value=5; sm.b.inputs['Base Color'].default_value=(.01,.03,.015,1)
bpy.ops.mesh.primitive_plane_add(size=1); s_=bpy.context.object; s_.data.materials.append(sm.m); s_.parent=o; s_.matrix_parent_inverse=Matrix(); s_.location=(-.075,-.232,.245); s_.rotation_euler=(math.pi/2,0,0); s_.scale=(.36,.27,1); tl=lamp((tx-.15,ty-.75,tz+.75),5,(.25,1,.45),.15)
# explorer and lantern
if FILM:
    import film; shape=A[1]; last=film.SHAPES[shape]['last']; first=96-last; e=film.walker('lantern'); film.shot(shape,film.route(lambda y:px(y)-px(0),H,-2.56 if shape=='wide' else -2.2,last),e,first); S.frame_set(first)
else: e=explorer((0.0,0,-.0),math.radians(-4),'lantern')
bpy.context.view_layer.update(); L_=next(o for o in bpy.data.objects if o.name.startswith('item_Lantern') and 'glass' not in o.name); lp=L_.matrix_world@Vector((0,0,.12)); ll=lamp(lp,34,(1,.55,.2),.018); bpy.ops.mesh.primitive_uv_sphere_add(radius=.012,location=lp); f_=bpy.context.object; f_.scale=(1,1,2.2); f_.data.materials.append(emit('flame',(1,.45,.12),160))
if FILM:   # the flame swings with the lantern
    hand=L_.parent
    while not hand.name.startswith('in-hand'): hand=hand.parent
    bpy.context.view_layer.update()
    for o in (ll,f_): w=hand.matrix_world.inverted()@o.matrix_world; o.parent=hand; o.matrix_parent_inverse=Matrix(); o.matrix_basis=w
# light: low sun behind the gate, through leaves and mist
w_=world(f'{LIB}/hdri/rainforest_trail_4k.hdr',95 if FILM or len(A)<4 else float(A[3]),.75,1.5,.85); su=sun((-.50,-.66,-.56),30,(1,.80,.55),.8)
fog((90,80,26),(0,24,11),.0052,(1,.94,.84),.74,grad=(0,16,.5)); fog((120,70,30),(0,48,12),.017,(1,.93,.82),.6,grad=(0,18,.35))
S.view_settings.exposure=.22; print('built',time.time()-t0,flush=True)
if FILM:
    for i in range(last+1):   # dawn comes up as they walk
        t=film.smooth(i/last); su.data.energy=9+21*t; su.data.keyframe_insert('energy',frame=first+i)
        for n in w_.node_tree.nodes:
            if n.type=='BACKGROUND': k=n.inputs[1]; k.default_value=(1.5 if k.default_value>1 or n.name.endswith('001') else .75)*(.45+.55*t); k.keyframe_insert('default_value',frame=first+i)
    beat={0:.5,14:3,15:.3,17:4,19:.8,20:4.5,22:.4,23:5,27:2,28:5}; g=.5   # the terminal flickers awake
    for i in range(last+1):
        g=beat.get(i,g); sm.b.inputs['Emission Strength'].default_value=g; sm.b.inputs['Emission Strength'].keyframe_insert('default_value',frame=first+i); tl.data.energy=g; tl.data.keyframe_insert('energy',frame=first+i)
    film.run('forest',A[1:],{'terminal':s_.matrix_world.translation.copy()},first=first)
else:
    camera((-.5,-7.5,1.38),(.62,4,1.93),35,2.8,7.6); shoot(out)
print('rendered',time.time()-t0,flush=True)
