// Actuación: cada escena devuelve la pose de personas, perro y objetos en el tiempo t. Sin nada al azar entre cuadros.
const V=(x,y,z)=>[x,y,z],ad=(a,b)=>a.map((v,i)=>v+b[i]),su=(a,b)=>a.map((v,i)=>v-b[i]),es=(a,k)=>a.map(v=>v*k),
 dt=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],lg=a=>Math.sqrt(dt(a,a)),nz=a=>es(a,1/(lg(a)||1)),
 cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],mx=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k);
const c01=x=>Math.min(1,Math.max(0,x)),sin=Math.sin,cos=Math.cos,PI=Math.PI;
const E={io:x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,out:x=>1-Math.pow(1-x,3),in:x=>x*x*x,lin:x=>x,
 back:x=>1+2.2*Math.pow(x-1,3)+1.2*Math.pow(x-1,2)};
// claves [t,v,ease]; el ease rige el tramo que llega a esa clave
function kf(t,k){if(t<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(t<k[i][0]){const a=k[i-1],b=k[i],e=E[b[2]||'io'],x=e((t-a[0])/(b[0]-a[0]));
 return Array.isArray(a[1])?mx(a[1],b[1],x):a[1]+(b[1]-a[1])*x;}return k[k.length-1][1];}
const golpe=(t,t0,f=3.2,d=5)=>t<t0?0:Math.exp(-(t-t0)*d)*sin((t-t0)*f*2*PI);
const parpadeo=(t,ts)=>ts.some(a=>t>a&&t<a+.13)?.1:1;
function ik(a,b,l1,l2,polo){let d=su(b,a),L=Math.min(lg(d),(l1+l2)*.999);L=Math.max(L,Math.abs(l1-l2)+.02);d=nz(d);b=ad(a,es(d,L));
 const x=(l1*l1-l2*l2+L*L)/(2*L),h=Math.sqrt(Math.max(0,l1*l1-x*x));let n=su(polo,es(d,dt(polo,d)));n=nz(n);return[ad(ad(a,es(d,x)),es(n,h)),b];}

// persona: arma 20 vec4 a partir de cadera, inclinación, mirada y objetivos de manos y pies
function persona(o){
 const y=o.giro||0,f=[sin(y),0,cos(y)],l=[cos(y),0,-sin(y)],up=[0,1,0];
 const li=o.incl||0,la=o.lado||0,s=nz(ad(ad(es(up,cos(li)),es(f,sin(li))),es(l,sin(la))));
 const ch=ad(o.cad,es(s,(o.tronco||.46))),gt=o.giroT||0,lt=nz(ad(es(l,cos(gt)),es(f,-sin(gt))));
 const fs=nz(su(f,es(s,dt(f,s))));
 const he=ad(ad(ch,es(s,.24)),ad(es(up,.13),es(fs,.03+(o.cuello||0))));
 const cy=y+(o.cabY||0),cp=o.cabP||0,cl=o.cabR||0;                         // cabP>0 mira hacia abajo
 const hf=[sin(cy)*cos(cp),-sin(cp),cos(cy)*cos(cp)],h0=[cos(cy),0,-sin(cy)];let hu=nz(cr(hf,h0));hu=nz(ad(es(hu,cos(cl)),es(h0,sin(cl))));
 const base=ad(ch,es(s,.03)),sL=ad(base,es(lt,.185)),sR=ad(base,es(lt,-.185));
 const cL=o.codoL||ad(ad(es(l,.7),[0,-.6,0]),es(f,-.5)),cR=o.codoR||ad(ad(es(l,-.7),[0,-.6,0]),es(f,-.5));
 const br=o.brazo||.29,[eL,mL]=ik(sL,o.manoL,br,br-.01,cL),[eR,mR]=ik(sR,o.manoR,br,br-.01,cR);
 const jL=ad(o.cad,es(l,.1)),jR=ad(o.cad,es(l,-.1)),rf=o.rod||f;
 const [kL,pL]=ik(jL,o.pieL,.36,.36,ad(rf,es(l,o.abre||.1))),[kR,pR]=ik(jR,o.pieR,.36,.36,ad(rf,es(l,-(o.abre||.1))));
 const dir=(a)=>nz([f[0]*cos(a||0),-sin(a||0),f[2]*cos(a||0)]);
 const c=mx(o.cad,he,.45);let R=0;for(const q of[he,mL,mR,pL,pR,eL,eR,kL,kR])R=Math.max(R,lg(su(q,c)));
 const w=(a,k)=>[...a,k];
 return[w(o.cad,o.buzo??.3),w(ch,o.pant??.62),w(he,o.pelo||0),w(hf,o.ojo??1),w(hu,o.ceja||0),w(sL,o.boca||0),w(eL,0),w(mL,0),w(sR,o.rayas||0),w(eR,o.tpelo??.9),
  w(mR,0),w(jL,0),w(kL,0),w(pL,0),w(jR,0),w(kR,0),w(pR,0),w(dir(o.tapL),0),w(dir(o.tapR),0),w(c,R+.42)].flat();}
const NADA=new Array(80).fill(0);
const YO={pelo:0,buzo:.28,pant:.66,tpelo:.9},AMI={pelo:1,buzo:.0,pant:.4,tpelo:.84,rayas:1},PRO={pelo:2,buzo:.5,pant:.12,tpelo:.5};

// sentada en el piso, abrazada a las piernas. x,z de la cadera; giro; hund 0..1 = encogida
function sentada(x,z,g,h,t,ex={}){const f=[sin(g),0,cos(g)],l=[cos(g),0,-sin(g)],r=.012*sin(t*2.1);const P=(a,y,b)=>[x+f[0]*a+l[0]*b,y,z+f[2]*a+l[2]*b];
 return{cad:P(0,.19,0),giro:g,incl:.18+.34*h+r,cabP:.12+.55*h+r,cuello:.02+.05*h,pieL:P(.46,.06,.11),pieR:P(.42,.06,-.11),rod:[f[0]*.3,1,f[2]*.3],abre:.05,
  manoL:P(.40,.36+.02*h,-.05),manoR:P(.39,.31+.02*h,.05),codoL:ad(es(l,.9),[0,-.5,0]),codoR:ad(es(l,-.9),[0,-.5,0]),...ex};}
const S={};
S[1]=t=>{ // sola, bajo una nubecita: no es solo tristeza
 const h=kf(t,[[0,.35],[1.0,.35],[2.2,.85]]);const mira=kf(t,[[.3,0],[.8,1],[1.5,1],[2.1,0]]);
 const p=persona({...YO,...sentada(0,0,.5,h,t),cabP:.12+.5*h-.5*mira,cabR:.12*h,ojo:parpadeo(t,[.55,1.9])*(1-.45*h),ceja:1,boca:-1});
 return{esc:1,p:[p],o:[[.12+.03*sin(t*1.4),1.72+.03*sin(t*2),.12,kf(t,[[.1,0],[.7,.62,'back']])],[c01((t-.6)/.3),.27,0,0]],
  cam:V(kf(t,[[0,.2],[3.4,.75]]),1.25,kf(t,[[0,4.6],[3.4,4.1]])),tgt:V(.1,.80,0),fov:3.0};};
S[2]=t=>{ // el perro crece en tres golpes y se apoya
 const T=[3.95,4.65,5.4];let s=.0001;s=kf(t,[[3.45,.001],[3.8,.42,'back'],[4.5,.42],[4.8,.95,'back'],[5.3,.95],[5.65,2.05,'back']]);
 const sq=1+.10*golpe(t,3.75)+.12*golpe(t,4.72)+.14*golpe(t,5.55);
 const ap=kf(t,[[5.9,0],[6.6,1]]),as=kf(t,[[3.6,0],[4.0,1],[5.0,1],[5.9,0]]),h=kf(t,[[3.3,.6],[3.9,.25],[5.6,.15],[6.6,1.05]]);
 const g=kf(t,[[3.3,.5],[6,.35]]);
 const p=persona({...YO,...sentada(-.55-.07*ap,0,g,h,t),lado:-.20*ap+.03*golpe(t,5.55),cabY:.75*as+.1*ap,cabP:.15+.42*h-.55*as*kf(t,[[4,.0],[5.6,1]]),cabR:.22*ap,
  ojo:parpadeo(t,[4.3,6.2])*kf(t,[[3.4,.7],[3.9,1.25],[5.8,1.3],[6.6,.5]]),ceja:kf(t,[[3.4,1],[3.9,-.2],[5.8,1]]),boca:-1});
 const x=kf(t,[[4.5,.55],[4.8,.75],[5.3,.75],[5.65,1.12],[5.9,1.12],[6.6,.92]]);
 return{esc:2,p:[p],d:[[x,0,kf(t,[[4.5,.1],[5.65,-.55]]),s],[kf(t,[[3.6,-.2],[6.6,-.12]]),kf(t,[[3.6,.9],[4.4,.9],[5.6,.35],[6.6,.62]]),kf(t,[[4.8,0],[5.7,.15],[6.6,.38]]),-.22*ap],
   [sin(t*2.2),sin(t*(t<5.6?13:4)),-.22*ap,sq],[kf(t,[[5.8,.8],[6.6,.5]])*parpadeo(t,[4.2,5.1,6.9]),0,0,0]],
  cam:V(kf(t,[[3.3,.6],[7.6,-.5]]),kf(t,[[3.3,1.15],[5.8,1.45]]),kf(t,[[4.4,4.2],[5.9,6.3]])),tgt:V(kf(t,[[3.3,-.1],[5.9,.30]]),kf(t,[[4.3,.55],[5.9,1.10]]),0),fov:2.75};};
// arrastre cuesta arriba: avance por tirones, los pies quedan plantados
const PEND=.24;const av=t=>{let x=0;for(let i=0;i<9;i++)x+=.40*E.io(c01((t-7.5-i*.76)/.62));return x-.10*kf(t,[[11.0,0],[11.35,1],[11.9,0]]);};
S[3]=t=>{const X=av(t)-1.3,al=a=>PEND*a,b=c01(((t-7.5)%.76)/.62),ti=sin(b*PI),n=Math.floor((t-7.5)/.76);
 const pie=(par)=>{ // cada zancada mueve un pie; el otro queda en el piso
  let u=n%2===par?E.io(b):1,k=n%2===par?n:n-1;const x0=.40*(k-1)-1.3+.02,x1=.40*(k+1)-1.3+.02;const x=k<0?-1.3+.02:x0+(x1-x0)*u;return[x+.10,al(x+.10)+.065+.13*sin(u*PI)*(u<1?1:0),0];};
 const pl=pie(0),pr=pie(1);const cad=V(X+.06,al(X)+.70+.02*ti-.03,0);const inc=.62+.12*ti;
 const m=V(X+.74,al(X)+.98-.06*ti,0);
 const p=persona({...YO,cad,giro:PI/2,incl:inc,tronco:.46,cuello:.03,cabP:.45-.15*ti,cabR:0,cabY:-.35,pieL:ad(pl,[0,0,-.1]),pieR:ad(pr,[0,0,.1]),manoL:ad(m,[-.02,.0,-.06]),manoR:ad(m,[-.09,-.07,.12]),
  codoL:[0,-1,-.3],codoR:[-.2,-1,.4],ojo:.45,ceja:1,boca:-1,tapL:-.2,tapR:-.2});
 const bx=X-1.45+.05*ti,R=.62,B=V(bx,al(bx)+R*Math.sqrt(1+PEND*PEND),0);
 const ic=(t0,dx,k)=>{const e=t-t0;if(e<0)return[0,-9,0,0];const sx=av(t0)-1.3,x=sx+dx-.55*e-.1,y=al(sx)+1.62+.95*sin(Math.min(e,1.1)/1.1*PI/2)*.55-.0*e;
   const s=.62*E.back(c01(e/.35))*(1-E.in(c01((e-1.7)/.7)));return[x,y+.05*sin(e*3),.25,Math.max(s,.0001)];};
 const cad2=V(X-.10,al(X)+.86,.0);
 const cx=X-.35;
 return{esc:3,pend:PEND,p:[p],o:[[...B,R],[...ad(B,[R*.93,R*.3,.12]),0],[...cad2.map((v,i)=>i==2?.14:v),.12*(1-ti)],ic(8.75,.1),ic(9.65,.1),ic(10.3,.1),
   [.25*sin(t*3),.3*sin(t*2.5+1),.25*sin(t*3.2+2),0]],
  cam:V(cx+kf(t,[[7.6,.9],[14,-.8]]),al(cx)+1.55,kf(t,[[7.6,5.2],[11,5.0],[14,5.9]])),tgt:V(cx,al(cx)+.78,0),fov:2.85,ancla:cx};};
S[4]=t=>{ // el enredo se deshace y se ordena en un ovillo
 const pr=kf(t,[[15.6,0],[19.9,1,'lin']]);const R=[];for(let i=0;i<9;i++)R.push((.17+.05*((i*7)%5)/4)*(1-E.io(c01((pr*9.6-i)/1.1))));
 const vivo=1+.05*sin(t*5);const hilo=kf(t,[[15.0,0],[15.6,1]]);const al=c01(pr*1.15);
 const sil=(sg,o)=>{const x=sg*1.14;const F=[-sg,0,0];return{cad:V(x,.56,0),giro:-sg*(PI/2-.28),incl:.05,pieL:V(x-sg*.56,.065,sg*.11),pieR:V(x-sg*.54,.065,-sg*.11),rod:[-sg,.9,0],...o};};
 const yo=persona({...YO,...sil(-1,{}),incl:kf(t,[[15,.34],[19.8,.02]])+.01*sin(t*2),cabP:kf(t,[[15,.55],[16.4,.30],[17.8,.0],[19.6,-.14]]),cabR:kf(t,[[15,.12],[18,0]]),cabY:kf(t,[[15,-.25],[16.2,.1]]),
  manoL:V(-.80,.72,-.05),manoR:V(-.80,.72,.14),codoL:[-.3,-.8,-.6],codoR:[-.3,-.8,.7],ojo:parpadeo(t,[15.3,17.2,18.9])*kf(t,[[15,.6],[18,1]]),ceja:kf(t,[[16,1],[18.6,.1]]),boca:kf(t,[[16.5,-1],[19,1]])});
 const w=t*5.2*(t>15.6&&t<19.95?1:0);const mov=t>15.6&&t<19.95?1:0;const Bp=V(.56,.98,.20);
 const pro=persona({...PRO,...sil(1,{}),incl:.16+.02*sin(t*1.7),cabP:.10+.05*sin(t*2.6)*mov,cabY:.05,cabR:-.06,manoL:ad(Bp,[.06,-.10,.10]),
  manoR:ad(Bp,[-.02+.12*cos(w)*mov,.05+.12*sin(w)*mov,-.12]),codoL:[.3,-.9,.6],codoR:[.3,-.9,-.5],ojo:parpadeo(t,[16.1,18.2]),ceja:.2,boca:.8});
 const C=V(-1.02,2.02+.02*sin(t*2.3),.05);
 return{esc:4,p:[yo,pro],o:[[...C,sin(t*.8)*.5+t*.25],[...Bp,.03*hilo+.115*Math.cbrt(pr)],R.slice(0,4).map(v=>v*vivo),R.slice(4,8).map(v=>v*vivo),[R[8]*vivo,0,0,0],
   [...mx(mx(ad(C,[.2,-.08,0]),ad(C,[-.02,.054-R[8],.05]),E.io(c01((pr-.45)/.3))),Bp,1-hilo).map((v,i)=>i==1?v-.55*E.io(c01((pr-.9)/.1)):v),hilo*(1-c01((pr-.97)/.03))],[.16-.08*sin(t*3)*mov,0,0,0]],
  cam:V(kf(t,[[14,-1.0],[20.5,1.0]]),1.45,kf(t,[[14,5.4],[20.5,5.0]])),tgt:V(-.02,1.06,0),fov:2.75};};
S[5]=t=>{ // una persona no puede sola; llegan dos y el peso sube
 const sube=kf(t,[[23.7,0],[24.0,-.05],[24.7,1,'back']]),llega=kf(t,[[21.7,0],[23.2,1,'lin']]),jun=kf(t,[[23.15,0],[23.6,1]]);
 const yb0=1.50;const tm=(1-sube)*.012*sin(t*41)*(1-jun*.6);const yb=yb0+.37*sube-.04*sin(t*3.3)*(1-jun)+.012*sin(t*2.2)*sube;
 const rk=V(.0+tm,yb+.36,-.08),tilt=(1-jun)*.05*sin(t*2.7)+.02*sin(t*1.6)*sube;
 const pose=(x0,sg,q,k)=>{const hc=kf(t,[[23.7,.50],[24.0,.46],[24.7,.72,'back']]);const w=q==0?1:llega,x=q==0?0:x0+sg*(1-llega)*1.9,ph=(1-llega)*1.9/.62,ca=q==0?0:(llega<1&&llega>0?1:0);
  const paso=(o)=>{const u=((ph+o)%1+1)%1;return u<.5?[(.25-u)*.62,0]:[(-.25+(u-.5))*.62,.12*sin((u-.5)*2*PI)];};
  const a=paso(0),b=paso(.5),g=q==0?0:-sg*(PI/2*(1-kf(t,[[23.0,0],[23.45,1]])));const dir=-sg;
  const gr=kf(t,[[23.0,0],[23.45,1]]);const ag=kf(t,[[22.2,0],[22.75,1]]);const cy=q==0?hc:.70+(hc-.70)*ag+.015*Math.abs(sin(ph*2*PI))*ca;
  const mano=(s)=>{const arr=V(x+s*.27,yb-.03+tilt*-(x+s*.27),.20),baj=V(x+dir*.12*s*sin(ph*2*PI)*ca,.78,s*-sg*.24);return q==0?arr:mx(baj,arr,jun);};
  const pie=(s,z)=>q==0||gr>=1?V(x+s*.17,.065,.04):mx(V(x+dir*z[0],.065+z[1],s*-sg*.09),V(x+s*.17,.065,.04),gr);
  const izq=pie(1,a),der=pie(-1,b);
  return persona({...k,brazo:q==0?.355:.29+.065*jun,cad:V(x,cy,0),giro:g,incl:(q==0?.10:.03)*(1-sube),cabP:q==0?kf(t,[[20.5,.42],[22,.3],[22.6,.05],[24.2,-.10]]):-.05,cabY:q==0?kf(t,[[21.9,0],[22.4,-.6],[22.9,-.6],[23.3,.6],[23.8,0]]):kf(t,[[23.4,0],[24.2,sg*-.35]]),
   cabR:.05*sin(t*1.9+x),manoL:mano(1),manoR:mano(-1),codoL:V(1,-.2,.15),codoR:V(-1,-.2,.15),pieL:izq,pieR:der,abre:q==0?.45*(1-sube)+.12:.12,
   ojo:parpadeo(t,q==0?[22.2,25.2]:[21.9,24.4+x*.2])*(q==0?kf(t,[[20.6,.3],[22.3,1]]):1),ceja:q==0?kf(t,[[22,1],[24.6,.2]]):.1,boca:q==0?kf(t,[[23.4,-1],[24.8,1]]):.9});};
 return{esc:5,p:[pose(0,1,0,YO),pose(-.90,-1,1,AMI),pose(.90,1,2,PRO)],o:[[...rk,1],[tilt,0,0,0]],
  cam:V(kf(t,[[20.5,-.9],[26.5,.7]]),kf(t,[[20.5,1.1],[26.5,1.2]]),kf(t,[[20.5,5.6],[23,6.4]])),tgt:V(0,1.14,0),fov:2.6};};
S[6]=t=>{ // acompañada; el perro sigue ahí, chico y tranquilo
 const h=.0,ab=kf(t,[[26.9,0],[27.6,1]]);
 const yo=sentada(-.30,0,.12,0,t),am=sentada(.36,-.02,-.16,0,t+.8);
 const p=persona({...YO,...yo,incl:.10+.012*sin(t*2),lado:.07*ab,cabP:.02,cabY:kf(t,[[26.6,0],[27.3,.55],[28.6,.55],[29.3,-.35]]),cabR:-.12*ab,ojo:parpadeo(t,[27.4,29.0]),ceja:.1,boca:.9});
 const q=persona({...AMI,...am,incl:.10+.012*sin(t*2+1),lado:-.04,cabP:.03,cabY:kf(t,[[26.6,-.2],[27.2,-.55]]),cabR:.06,ojo:parpadeo(t,[26.9,28.5]),ceja:.1,boca:.9,manoR:mx(am.manoR,V(-.16,.70,.03),ab),codoR:[-.2,.1,-1]});
 return{esc:6,p:[p,q],d:[[-1.05,0,.12,.5],[-.45,kf(t,[[27.6,.3],[28.4,-.55]]),-.05,0],[sin(t*2.4),sin(t*11)*.9,kf(t,[[28.6,0],[29.1,.22]]),1+.05*golpe(t,26.9)],[parpadeo(t,[27.2,28.9]),0,0,0]],
  cam:V(kf(t,[[26.4,-1.75],[31.4,-1.0]]),1.05,kf(t,[[26.4,5.2],[31.4,5.0]])),tgt:V(-1.42,.66,0),fov:3.0};};
const CORTES=[[0,3.35],[3.35,7.6],[7.6,14.0],[14.0,20.5],[20.5,26.4],[26.4,33.01]];
function estado(t){let i=CORTES.findIndex(c=>t<c[1]);if(i<0)i=5;const c=CORTES[i],e=S[i+1](t);
 e.rev=E.lin(c01((t-c[0]+.08)/(i==0?.75:.42)));e.bor=i==5?0:c01((t-c[1]+.26)/.26);return e;}
