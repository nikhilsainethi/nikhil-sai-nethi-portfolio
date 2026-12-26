import base64,os,subprocess,sys,json
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); R=os.environ.get('JOURNEY_WORK') or H+'/../.work'; O=R+'/fin'; os.makedirs(O,exist_ok=True)
L=lambda i: f'{R}/out/L{i}r.jpg'; T=lambda n: f'{R}/tr/{n}'
F="font-family:'National Park','Avenir Next','Helvetica Neue',sans-serif"
head='<!doctype html><meta charset=utf-8><style>*{margin:0;box-sizing:border-box}body{width:1280px;height:720px;overflow:hidden;background:#000;position:relative}.f{position:absolute;inset:0;width:1280px;height:720px;object-fit:cover}</style>'
im=lambda p,st='': f'<img class="f" src="file://{p}" style="{st}">'
cur=lambda x,y,s=1: f'<svg style="position:absolute;left:{x}px;top:{y}px;filter:drop-shadow(0 3px 6px rgba(0,0,0,.6))" width="{44*s}" height="{60*s}" viewBox="0 0 22 30"><path d="M2 2L2 23L7.4 18.2L11 26.6L14.6 25L11 16.8L18.4 16.4Z" fill="#fff" stroke="#101418" stroke-width="1.6" stroke-linejoin="round"/></svg>'
def small(p):  # 1280 wide copy as a data URI so the canvas can read its pixels
    q=f'{O}/_{os.path.basename(p)}'; subprocess.run(['sips','-Z','1280',p,'--out',q],capture_output=True); return 'data:image/jpeg;base64,'+base64.b64encode(open(q,'rb').read()).decode()
def liquid(balls,ripple=None,inv=False):
    """balls: drops of the next world; light bends at their edges"""
    return head+f'''<canvas id=c width=1280 height=720 class=f style="transform:scale(1.005)"></canvas><script>
const W=1280,H=720,B={json.dumps(balls)},RP={json.dumps(ripple)};
const load=s=>new Promise(r=>{{const i=new Image();i.onload=()=>{{const c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');x.drawImage(i,0,0,W,H);r(x.getImageData(0,0,W,H).data)}};i.src=s}});
Promise.all([load("{small(L(1))}"),load("{small(L(2))}")]).then(([a,b])=>{{
 const cx=document.getElementById('c').getContext('2d'),out=cx.createImageData(W,H),d=out.data,hf=new Float32Array(W*H),fl=new Float32Array(W*H);
 const wob=(x,y)=>.06*Math.sin(x*.021+y*.013)+.05*Math.sin(y*.027-x*.011+1.3)+.03*Math.sin((x+y)*.041+.7);
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){{let f=0;for(const [bx,by,r] of B){{const q=(x-bx)**2+(y-by)**2;f+=r*r/(q+1)}}f+=B.length?wob(x,y)*Math.min(1,f):0;fl[y*W+x]=f;const t=Math.max(0,Math.min(1,(f-1)/.55));let h=Math.sqrt(1-(1-t)*(1-t))*30;
  if(RP){{const D=Math.hypot(x-RP[0],(y-RP[1])*1.0);h+=RP[2]*Math.sin(D/RP[3]*6.283-1)*Math.exp(-D/RP[4])*Math.min(1,D/18)}}hf[y*W+x]=h}}
 const S=(im,x,y,k)=>{{x=Math.max(0,Math.min(W-1.01,x));y=Math.max(0,Math.min(H-1.01,y));const x0=x|0,y0=y|0,u=x-x0,v=y-y0,i=(y0*W+x0)*4+k,j=i+W*4;return (im[i]*(1-u)+im[i+4]*u)*(1-v)+(im[j]*(1-u)+im[j+4]*u)*v}};
 const l=[-.52,-.62,.59];
 for(let y=1;y<H-1;y++)for(let x=1;x<W-1;x++){{const i=y*W+x,gx=(hf[i+1]-hf[i-1])/2,gy=(hf[i+W]-hf[i-W])/2,n=1/Math.hypot(gx,gy,1),f=fl[i],m=Math.max(0,Math.min(1,(f-.985)/.03));
  const nx=-gx*n,ny=-gy*n,nz=n,rf=RP?-7:-15,rx=x+gx*rf,ry=y+gy*rf;let sp=Math.max(0,nx*l[0]+ny*l[1]+nz*l[2]);const flat=l[2];sp=Math.pow(sp,38);const back=Math.pow(Math.max(0,nx*.6+ny*.62+nz*.5),14);const slope=Math.min(1,Math.hypot(gx,gy)*.55);
  const sh=B.length?1-.42*Math.max(0,Math.min(1,(f-.62)/.38))*(1-m):1;
  for(let k=0;k<3;k++){{let A=S(a,rx,ry,k)*sh,Bv=S(b,rx,ry,k);let v=A*(1-m)+Bv*m;const e=slope*(B.length?m:.8);v=v*(1-.30*e)+[205,228,225][k]*.16*e+255*sp*Math.min(1,slope*1.6)*(B.length&&m<.5&&!RP?0:.95)+[150,215,205][k]*back*slope*.55*(m||RP?1:0)+(RP?105*(nx*l[0]+ny*l[1])*Math.min(1,Math.hypot(gx,gy)*2):0);d[i*4+k]=v}}d[i*4+3]=255}}
 cx.putImageData(out,0,0)}});</script>'''
def zoomblur(p,n=14,s=.16,o='50.5% 46%',st=''): return ''.join(im(p,f'transform-origin:{o};transform:scale({1+s*i/n});opacity:{1/(i+1):.4f};{st}') for i in range(n))
KEEP=lambda cx,cy,rx,ry: f'-webkit-mask-image:radial-gradient({rx}px {ry}px at {cx}px {cy}px,#000 62%,transparent 100%)'
FR={
 'T11':liquid([],[842,300,17,58,190])+cur(842,300),
 'T12':liquid([[838,268,168]])+cur(842,300),
 'T13':liquid([[810,250,196],[420,470,120],[1105,470,112],[600,560,62],[250,200,58],[1010,110,60]])+cur(842,300),
 'T14':liquid([[700,300,420],[180,560,150],[1140,560,150],[1180,120,110],[250,120,90]])+cur(842,300),
 'T21':im(L(2),'transform:scale(1.03);filter:blur(1.6px) brightness(.82)')+'<div class=f style="background:radial-gradient(420px 420px at 66% 50%,rgba(70,230,205,.34),transparent)"></div>'+im(T('phone1.png'),'transform:translate(205px,4px) scale(.98);filter:drop-shadow(0 30px 50px rgba(0,8,12,.75))'),
 'T22':im(L(2),'transform:scale(1.14);filter:blur(13px) brightness(.8)')+im(L(3),'transform:scale(1.14);filter:blur(16px);opacity:.30')+im(T('phone2.png'),'transform:translate(-26px,0) scale(1);filter:blur(7px);opacity:.28')+im(T('phone2.png'),'filter:drop-shadow(0 30px 50px rgba(0,8,12,.7))'),
 'T23':im(R+'/out/L3npr.jpg','transform:scale(1.35);transform-origin:50% 10%;filter:blur(9px) saturate(1.1)')+im(T('phone3.png'),'filter:drop-shadow(0 36px 46px rgba(30,20,10,.42))'),
 'T24':im(R+'/out/L3npr.jpg','transform:scale(1.28);transform-origin:50% 8%;filter:blur(3.5px) saturate(1.1)')+im(T('plane4.png'),'filter:drop-shadow(0 24px 30px rgba(30,20,10,.32))'),
 'T31':im(T('book.jpg')),
 'T32':im(R+'/out/L3npr.jpg','transform:scale(1.5);transform-origin:50% 25%;filter:blur(12px) brightness(1.12)')+'<div class=f style="background:radial-gradient(520px 380px at 50% 50%,rgba(255,250,235,.72),transparent)"></div>'+im(T('pages2.png')),
 'T33':im(R+'/out/L3npr.jpg','transform:scale(1.5);transform-origin:50% 25%;filter:blur(14px) brightness(1.05)')+f'<img src="file://{L(4)}" style="position:absolute;left:389px;top:219px;width:502px;height:282px">'+im(T('pages3.png'),'filter:drop-shadow(0 10px 18px rgba(20,14,8,.35))'),
 'T34':im(L(4),'transform:scale(1.0)')+im(T('pages3.png'),'transform:scale(2.42);filter:blur(2.2px) brightness(.92)'),
 'T41':im(L(4))+im(T('leaf1.png')),
 'T42':im(L(4))+im(L(5),'transform:translateY(22px) scale(1.07);-webkit-mask-image:radial-gradient(74% 56% at 56% 34%,#000 38%,rgba(0,0,0,.75) 58%,transparent 100%)')+im(T('leaf2.png')),
 'T43':im(L(5),'transform:translateY(14px) scale(1.05)')+im(L(4),'transform:translateY(-14px) scale(1.05);-webkit-mask-image:linear-gradient(97deg,rgba(0,0,0,.92) 0,rgba(0,0,0,.72) 20%,transparent 40%)')+im(T('leaf2.png'),'transform:scaleX(-1)'),
 'T44':im(L(5)),
 'T51':im(L(5),'filter:brightness(.92)')+im(T('leaf3.png')),
 'T52':zoomblur(L(5),64,.34,'52% 46%')+'<div class=f style="background:radial-gradient(560px 420px at 52% 46%,rgba(255,214,150,.5),rgba(40,12,20,.38) 95%)"></div>'+im(T('warp2.png'),'filter:blur(9px) saturate(2);mix-blend-mode:screen')+im(T('warp2.png'),'filter:saturate(1.5)')+im(L(5),KEEP(602,527,112,190)+';opacity:.94'),
 'T53':im(T('warp3.jpg'),'filter:saturate(1.55) contrast(1.12) brightness(.80)')+im(T('warp3.jpg'),'filter:blur(16px) saturate(2.2) brightness(.8);mix-blend-mode:screen;opacity:.55'),
 'T54':zoomblur(L(6),40,.10,'50% 47%')+im(T('warp4.png'),'filter:blur(8px) saturate(2.4);mix-blend-mode:screen;opacity:.9')+im(T('warp4.png'),'opacity:.62;mix-blend-mode:screen;-webkit-mask-image:radial-gradient(60% 70% at 50% 46%,transparent 30%,#000 90%)')+im(L(6),KEEP(602,560,112,186)+';opacity:.95'),
 'T61':im(R+'/out/T61r.jpg'),
 'T62':im(T('aisle.jpg')),
 'T63':im(T('core.jpg')),
 'T64':im(T('roof.jpg'))+im(T('roof.jpg'),'filter:blur(18px) brightness(1.2);mix-blend-mode:screen;opacity:.55')+f'<div style="position:absolute;left:74px;top:92px;color:#fff;{F};font-weight:800;font-size:66px;line-height:1.06;text-shadow:0 2px 24px rgba(4,8,30,.6)">Let’s build<br>something solid.<div style="font-size:28px;font-weight:700;margin-top:26px;color:#9ff3ff;display:flex;gap:40px"><span>Email</span><span>GitHub</span><span>LinkedIn</span></div></div>',
}
FONT='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=National+Park:wght@700;800&display=swap">'
def go(k):
    p=f'{O}/{k}.html'; open(p,'w').write((FONT if k=='T64' else '')+(FR[k] if FR[k].startswith('<!doc') else head+FR[k])); subprocess.run(['/bin/bash',H+'/../shot.sh',p,f'{O}/{k}.jpg','1280','720','1','90']); return k
ks=sys.argv[1:] or list(FR)
with ThreadPoolExecutor(6) as ex: print(*ex.map(go,ks))
