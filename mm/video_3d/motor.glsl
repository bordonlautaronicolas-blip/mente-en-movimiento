#version 300 es
// Escenas 3D por campos de distancia (SDF): volumen, luz, sombra y cámara reales. Salida: datos para el lápiz.
precision highp float; precision highp int;
layout(location=0) out vec4 g0;   // normal de cámara xy, profundidad, id
layout(location=1) out vec4 g1;   // tono, tinta pintada, coordenadas del rayado
uniform vec2 uRes; uniform vec3 uCam, uTgt; uniform float uFov, uSlope, uT;
uniform vec4 uJ[60];              // 3 personas × 20
uniform vec4 uD[4];               // perro: pos+escala, giro/cabeza, respiración/cola/ojo
uniform vec4 uO[24];              // objetos de cada escena
vec3 gR,gU,gF;

float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float cap(vec3 p,vec3 a,vec3 b,float r1,float r2){vec3 pa=p-a,ba=b-a;float h=clamp(dot(pa,ba)/max(dot(ba,ba),1e-6),0.,1.);return length(pa-ba*h)-mix(r1,r2,h);}
float ell(vec3 p,vec3 r){float k0=length(p/r),k1=length(p/(r*r));return k1<1e-4?-min(r.x,min(r.y,r.z)):k0*(k0-1.)/k1;}
float box(vec3 p,vec3 b,float r){vec3 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r;}
float torus(vec3 p,vec3 n,float R,float r){float h=dot(p,n);return length(vec2(length(p-n*h)-R,h))-r;}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
void u(inout vec2 a,float d,float id){if(d<a.x)a=vec2(d,id);}
float h1(float n){return fract(sin(n*127.1)*43758.5453);}

vec3 local(vec3 p,int o){vec3 f=uJ[o+3].xyz,up=uJ[o+4].xyz,q=p-uJ[o+2].xyz;return vec3(dot(q,cross(up,f)),dot(q,up),dot(q,f));}

float zapato(vec3 p,vec3 a,vec3 dir){vec3 q=p-a-dir*.055;vec3 s=normalize(cross(vec3(0,1,0),dir));vec3 n=cross(dir,s);
  vec3 l=vec3(dot(q,s),dot(q,n),dot(q,dir));float d=ell(l-vec3(0,-.005,0),vec3(.075,.075,.14));return max(d,-(l.y+.05));}

vec2 persona(vec3 p,int o,float b){
  vec4 bb=uJ[o+19]; if(bb.w<.01) return vec2(1e3,0.);
  float bd=length(p-bb.xyz)-bb.w; if(bd>.35) return vec2(bd,b);
  vec2 r=vec2(1e3,0.);
  vec3 hip=uJ[o].xyz,ch=uJ[o+1].xyz,sl=uJ[o+5].xyz,sr=uJ[o+8].xyz;
  float t=cap(p,hip+(ch-hip)*.12,ch,.205,.165); t=smin(t,cap(p,sl,sr,.075,.075),.12); u(r,t,b+1.);
  float a=smin(cap(p,sl,uJ[o+6].xyz,.07,.06),cap(p,uJ[o+6].xyz,uJ[o+7].xyz,.06,.052),.03); u(r,a,b+2.);
  a=smin(cap(p,sr,uJ[o+9].xyz,.07,.06),cap(p,uJ[o+9].xyz,uJ[o+10].xyz,.06,.052),.03); u(r,a,b+3.);
  vec3 dl=normalize(uJ[o+7].xyz-uJ[o+6].xyz),dr=normalize(uJ[o+10].xyz-uJ[o+9].xyz);
  u(r,cap(p,uJ[o+7].xyz+dl*.045,uJ[o+7].xyz+dl*.075,.056,.05),b+4.);
  u(r,cap(p,uJ[o+10].xyz+dr*.045,uJ[o+10].xyz+dr*.075,.056,.05),b+5.);
  {vec3 lh=normalize(uJ[o+11].xyz-uJ[o+14].xyz);float pv=cap(p,hip+lh*.06-vec3(0,.04,0),hip-lh*.06-vec3(0,.04,0),.16,.16);
  float A=smin(cap(p,uJ[o+11].xyz,uJ[o+12].xyz,.1,.08),cap(p,uJ[o+12].xyz,uJ[o+13].xyz,.08,.066),.03),B=smin(cap(p,uJ[o+14].xyz,uJ[o+15].xyz,.1,.08),cap(p,uJ[o+15].xyz,uJ[o+16].xyz,.08,.066),.03);
  bool iz=dot(p-hip,lh)>0.;u(r,iz?smin(A,pv,.09):A,b+6.);u(r,iz?B:smin(B,pv,.09),b+7.);}
  u(r,min(zapato(p,uJ[o+13].xyz,uJ[o+17].xyz),zapato(p,uJ[o+16].xyz,uJ[o+18].xyz)),b+8.);
  vec3 q=local(p,o);
  float h=ell(q,vec3(.24,.27,.25));
  h=smin(h,ell(q-vec3(0,-.035,.25),vec3(.036,.034,.045)),.03);
  h=min(h,ell(vec3(abs(q.x),q.yz)-vec3(.24,-.02,-.01),vec3(.032,.055,.04)));
  h=smin(h,cap(p,ch,uJ[o+2].xyz,.065,.06),.03);
  u(r,h,b+9.);
  float tp=uJ[o+2].w;
  float hr=ell(q-vec3(0,.035,-.035),vec3(.27,.285,.27));
  if(tp>.5) hr-=.004*sin(atan(q.x,q.y+.4)*70.);
  if(tp<.5) hr-=.024*(sin(q.x*30.)*sin(q.y*30.+1.)*sin(q.z*30.)+.5);
  float cara=ell(q-vec3(tp<1.5?0.:.05,-.13,.25),vec3(.255,.27,.33));
  cara+=tp<.5?.022*sin(q.x*34.+1.)*smoothstep(-.02,.06,q.y):(tp<1.5?.03*abs(sin(q.x*17.+.9))*smoothstep(.0,.08,q.y):.0);
  hr=-smin(-hr,cara,.02);
  hr=max(hr,-(q.y+.13));
  if(tp>.5&&tp<1.5){float m=ell(q-vec3(0,-.12,-.12),vec3(.27,.3,.17));hr=smin(hr,m,.06);}
  if(tp>1.5) hr=min(hr,length(q-vec3(0,.31,-.14))-.11);
  u(r,hr,b+10.);
  return r;}

vec3 perroL(vec3 p){vec3 q=(p-uD[0].xyz)/uD[0].w;q.xz=rot(uD[1].x)*q.xz;q.y/=uD[2].w;q.xz*=mix(1.,uD[2].w,.5);return q;}
vec3 perroC(vec3 q){q-=vec3(uD[1].w,1.2,.16);q.xz=rot(uD[1].y)*q.xz;q.yz=rot(uD[1].z)*q.yz;q.xy=rot(uD[2].z)*q.xy;return q;}
vec2 perro(vec3 p,float b){
  float s=uD[0].w; if(s<.02) return vec2(1e3,0.);
  float bd=length(p-uD[0].xyz-vec3(0,.7*s,0))-1.0*s; if(bd>.3*s) return vec2(bd,b);
  vec3 q=perroL(p),m=vec3(abs(q.x),q.yz); vec2 r=vec2(1e3,0.); float br=uD[2].x;
  float d=cap(q,vec3(0,.33,-.28),vec3(0,.8,.02),.34+.012*br,.255+.012*br);
  d=smin(d,cap(q,vec3(0,.85,.04),vec3(uD[1].w,1.15,.12),.2,.17),.12);
  u(r,d,b+1.);
  u(r,smin(cap(m,vec3(.14,.66,.14),vec3(.15,.08,.24),.095,.07),ell(m-vec3(.15,.05,.29),vec3(.09,.06,.12)),.04),b+2.);
  u(r,smin(ell(m-vec3(.29,.22,-.16),vec3(.15,.22,.27)),ell(m-vec3(.33,.055,.09),vec3(.085,.06,.14)),.05),b+3.);
  vec3 tl=vec3(.34+.12*uD[2].y,.10,-.72);
  u(r,smin(cap(q,vec3(0,.12,-.52),tl,.07,.055),cap(q,tl,tl+vec3(.22,.05+.05*uD[2].y,.10),.055,.03),.05),b+4.);
  vec3 c=perroC(q),k=vec3(abs(c.x),c.yz);
  float h=length(c-vec3(0,.02,0))-.215; h=smin(h,cap(c,vec3(0,-.05,.12),vec3(0,-.085,.31),.125,.095),.08);
  u(r,h,b+5.);
  u(r,ell(c-vec3(0,-.035,.4),vec3(.05,.036,.035)),b+6.);
  vec3 e=k-vec3(.225,-.06,-.02); e.xy=rot(-.16)*e.xy;
  u(r,ell(e,vec3(.05,.19,.105)),b+7.);
  r.x*=s*.8; return r;}

float suelo(vec3 p){return (p.y-uSlope*p.x)/sqrt(1.+uSlope*uSlope);}

vec2 objetos(vec3 p){
  vec2 r=vec2(1e3,0.);
#if ESC==1
  // nube y lluvia (uO0: posición+escala, uO1.x: lluvia)
  float s=uO[0].w; if(s>.01){vec3 q=(p-uO[0].xyz)/s;
    float bd=length(q)-.9; if(bd>.4) u(r,bd*s,60.); else {
    float d=ell(q,vec3(.62,.2,.3)); d=smin(d,length(q-vec3(-.28,.12,0))-.23,.06); d=smin(d,length(q-vec3(.08,.2,.02))-.29,.06); d=smin(d,length(q-vec3(.4,.08,0))-.19,.06);
    u(r,d*s,60.);}
    for(int i=0;i<7;i++){float f=float(i);float y=fract(uT*.9+h1(f+3.));vec3 c=uO[0].xyz+vec3((f-3.)*.15*s,-.22*s-y*uO[1].y,(h1(f)-.5)*.3);
      u(r,cap(p,c,c-vec3(0,.07,0),.013*uO[1].x,.018*uO[1].x)+(uO[1].x<.05?1.:0.),61.);}}
#endif
#if ESC==3
  u(r,length(p-uO[0].xyz)-uO[0].w,62.);
  for(int i=0;i<8;i++){vec3 a=mix(uO[1].xyz,uO[2].xyz,(float(i)+.5)/8.);a.y-=uO[2].w*sin(3.14159*(float(i)+.5)/8.);
    vec3 ax=normalize(uO[2].xyz-uO[1].xyz),n=normalize(cross(ax,vec3(0,0,1)));if(i%2==0)n=vec3(0,0,1);
    vec3 q=p-a;q-=ax*clamp(dot(q,ax),-.022,.022);u(r,torus(q,n,.036,.013),63.);}
  // energía, sueño, ganas
  if(uO[3].w>.01){vec3 q=(p-uO[3].xyz)/uO[3].w;q.xy=rot(uO[6].x)*q.xy;float d=box(q,vec3(.32,.17,.17),.07);d=min(d,box(q-vec3(.35,0,0),vec3(.05,.08,.08),.03));u(r,d*uO[3].w,64.);}
  if(uO[4].w>.01){vec3 q=(p-uO[4].xyz)/uO[4].w;q.xy=rot(uO[6].y)*q.xy;float d=max(length(q.xy)-.3,-(length(q.xy-vec2(.15,.07))-.25));d=max(d,abs(q.z)-.07)-.02;u(r,d*uO[4].w,65.);}
  if(uO[5].w>.01){vec3 q=(p-uO[5].xyz)/uO[5].w;q.xy=rot(uO[6].z)*q.xy;q.x=abs(q.x);q.y+=.02;float d=smin(length((q-vec3(.13,.08,0))*vec3(1,1,1.5))-.17,cap(q*vec3(1,1,1.4),vec3(.09,.03,0),vec3(0,-.24,0),.16,.02),.05);u(r,d*uO[5].w*.7,66.);}
#endif
#if ESC==4
  // sillones, enredo y ovillo
  for(int i=0;i<2;i++){float sg=i==0?-1.:1.;vec3 q=p-vec3(sg*1.2,0,0);q.x*=-sg;
    float bd=length(q-vec3(0,.45,0))-.95; if(bd>.3){u(r,bd,68.);continue;}
    float d=box(q-vec3(.04,.27,0),vec3(.34,.19,.45),.1);
    vec3 e=q-vec3(-.38,.62,0);e.xy=rot(.12)*e.xy;d=smin(d,box(e,vec3(.12,.52,.46),.11),.04);
    vec3 z=vec3(q.xy,abs(q.z));d=smin(d,box(z-vec3(.0,.42,.46),vec3(.32,.2,.09),.085),.03);
    u(r,d,68.+float(i));}
  vec3 c=uO[0].xyz;float bd=length(p-c)-.42;
  if(bd>.15) u(r,bd,70.); else for(int i=0;i<9;i++){float f=float(i);float R=uO[2+i/4][i%4];if(R<.02)continue;
    float a=f*2.4+uO[0].w*.4,bb=f*1.3+.4;vec3 n=normalize(vec3(cos(a)*sin(bb),cos(bb),sin(a)*sin(bb)));
    vec3 of=.06*vec3(sin(f*3.1),cos(f*2.3),sin(f*1.7));u(r,torus(p-c-of,n,R,.016),70.+mod(f,3.));}
  vec3 A=uO[5].xyz,B=uO[1].xyz;vec3 pv=A;
  if(uO[5].w>.01) for(int i=1;i<=16;i++){float t=float(i)/16.;vec3 x=mix(A,B,t);x.y-=uO[6].x*4.*t*(1.-t)-.02*t*(1.-t)*4.*sin(t*12.+uT*2.);u(r,cap(p,pv,x,.014,.014),73.);pv=x;}
  if(uO[1].w>.01) u(r,length(p-B)-uO[1].w,74.);
#endif
#if ESC==5
  {vec3 q=p-uO[0].xyz;q.xy=rot(uO[1].x)*q.xy;float bd=length(q)-1.7;if(bd>.3)u(r,bd,75.);else{
   float d=ell(q,vec3(1.45,.44,.5));d=smin(d,ell(q-vec3(-.35,.18,0),vec3(.75,.42,.5)),.12);d=smin(d,ell(q-vec3(.62,.1,.05),vec3(.6,.4,.5)),.12);
   d=max(d,-(q.y+.36+.02*sin(q.x*5.)));d+=.012*sin(q.x*9.+q.y*4.)*sin(q.z*8.+1.)*sin(q.y*9.);u(r,d*.85,75.);}}
#endif
  return r;}

vec2 mapa(vec3 p,bool pl){
  vec2 r=vec2(1e3,0.),q;
  if(pl) r=vec2(suelo(p),1.);
  q=persona(p,0,10.);if(q.x<r.x)r=q;
#if ESC>=4
  q=persona(p,20,26.);if(q.x<r.x)r=q;
#endif
#if ESC==5
  q=persona(p,40,42.);if(q.x<r.x)r=q;
#endif
#if ESC==2||ESC==6
  q=perro(p,80.);if(q.x<r.x)r=q;
#endif
  q=objetos(p);if(q.x<r.x)r=q;
  return r;}

vec3 normal(vec3 p){vec3 n=vec3(0);for(int i=0;i<4;i++){vec3 e=.5773*(2.*vec3((((i+3)>>1)&1),((i>>1)&1),(i&1))-1.);n+=e*mapa(p+e*.0012,true).x;}return normalize(n);}
float sombra(vec3 p,vec3 l){float k=1.,t=.03;for(int i=0;i<34;i++){float d=mapa(p+l*t,false).x;k=min(k,9.*d/t);t+=clamp(d,.03,.25);if(k<.01||t>5.)break;}k=clamp(k,0.,1.);return k*k*(3.-2.*k);}
float ao(vec3 p,vec3 n){float o=0.,s=1.;for(int i=0;i<5;i++){float h=.02+.075*float(i);o+=(h-mapa(p+n*h,true).x)*s;s*=.75;}return clamp(1.-1.5*o,0.,1.);}
float seg(vec2 p,vec2 a,vec2 b){vec2 pa=p-a,ba=b-a;return length(pa-ba*clamp(dot(pa,ba)/dot(ba,ba),0.,1.));}

float cara(vec3 q,int o,float aa){            // ojos, cejas y boca dibujados sobre la cabeza
  if(q.z<.05) return 0.;
  float op=uJ[o+3].w,br=uJ[o+4].w,bo=uJ[o+5].w; vec2 m=vec2(abs(q.x),q.y);
  float e; if(op>.35){vec2 z=(m-vec2(.092,.005))/vec2(1.,1.4*op);e=length(z)-.021;}
  else {vec2 z=m-vec2(.092,.0);e=max(abs(z.y+.012-z.x*z.x*14.)-.006,abs(z.x)-.034);}
  float c=seg(m,vec2(.055,.075+.03*br),vec2(.13,.078-.022*br))-.0075;
  vec2 b=q.xy-vec2(0,-.122); float y=bo*(b.x*b.x*13.-.018); float d=max(abs(b.y-y)-.0068,abs(b.x)-.052);
  vec2 z=q.xy-vec2(0,-.037);float nr=max(abs(length(z)-.036)-.0055,z.y-.004);
  return 1.-smoothstep(-aa,aa,min(min(e,nr),min(c,d)));}

float base(float id,vec3 p,vec3 n,out float tinta,float aa){
  tinta=0.;
  if(id<1.5){   // marcas en el piso para que el desplazamiento se lea
#if ESC==3
    vec2 c=p.xz*vec2(1.7,1.9);vec2 i=floor(c),f=fract(c)-.5;float r=h1(i.x*7.3+i.y*31.);
    if(r>.55){f-=vec2(h1(r*91.)-.5,h1(r*37.)-.5)*.5;tinta=.7*(1.-smoothstep(.0,.02,seg(f,vec2(-.09*r,0),vec2(.09*r,.015))-.012));}
#endif
    return 0.;}
  if(id<58.){int k=int((id-10.)/16.);int o=k*20;float w=mod(id-10.,16.);
    if(w<3.5){float t=uJ[o].w;
      if(uJ[o+8].w>.5&&w<1.5){float s=dot(p-uJ[o].xyz,normalize(uJ[o+1].xyz-uJ[o].xyz));tinta=.95*smoothstep(.2,.45,sin(s*46.));}
      return t;}
    if(w<5.5) return .0;
    if(w<7.5) return uJ[o+1].w;
    if(w<8.5) return .86;
    if(w<9.5){vec3 q=local(p,o);tinta=cara(q,o,aa);return .0;}
    return uJ[o+9].w;}
  if(id<60.5) return .42;
  if(id<61.5) return .8;
  if(id<62.5) return .55;
  if(id<63.5) return .2;
  if(id<67.) {if(id<64.5){vec3 q=(p-uO[3].xyz)/max(uO[3].w,.01);q.xy=rot(uO[6].x)*q.xy;tinta=(q.x<-.12&&q.x>-.23&&abs(q.y)<.1)?.9:0.;}return id<65.5&&id>64.5?.12:(id>65.5?.5:.05);}
  if(id<69.5) return id<68.5?.16:.34;
  if(id<73.5) return .9;
  if(id<74.5){vec3 q=p-uO[1].xyz;tinta=.8*smoothstep(.25,.6,sin((q.y*.9+q.x*.5)*150.));return .25;}
  if(id<76.) return .3;
  float w=id-80.;
  if(w<5.5&&w>4.5){vec3 c=perroC(perroL(p));vec2 m=vec2(abs(c.x),c.y);
    if(c.z>.08){float a=aa/uD[0].w;float op=uD[2].z*0.+uD[3].x;vec2 z=(m-vec2(.088,.055))/vec2(1.,max(op,.08));float e=length(z)-.034;
      tinta=-(1.-smoothstep(-a,a,e));float pu=length((m-vec2(.084,.05))/vec2(1.,max(op,.08)))-.02;if(pu<0.)tinta=1.;}
    return .8;}
  if(w>5.5&&w<6.5) return 1.;
  if(w>6.5) return .95;
  return .8;}

void main(){
  vec2 q=(gl_FragCoord.xy*2.-uRes)/uRes.y;
  gF=normalize(uTgt-uCam);gR=normalize(cross(gF,vec3(0,1,0)));gU=cross(gR,gF);
  vec3 rd=normalize(gF*uFov+gR*q.x+gU*q.y),ro=uCam;
  float t=.5;vec2 h;bool hit=false;
  for(int i=0;i<150;i++){h=mapa(ro+rd*t,true);if(h.x<.0006*t){hit=true;break;}t+=h.x*.92;if(t>40.)break;}
  if(!hit&&t>40.){g0=vec4(0,0,40.,1.);g1=vec4(0);return;}
  vec3 p=ro+rd*t,n=normal(p),L=normalize(vec3(-.55,.95,.6));
  float aa=t/(uFov*uRes.y)*1.4, tinta, b=base(h.y,p,n,tinta,aa);
  float dif=clamp(dot(n,L),0.,1.),sh=t<14.?sombra(p+n*.012,L):1.,oc=ao(p,n);
  float luz=dif*sh; float tono;
  bool piel=h.y>9.&&h.y<58.&&(abs(mod(h.y-10.,16.)-9.)<.5||abs(mod(h.y-10.,16.)-4.5)<.6);
  if(h.y<1.5){tono=(1.-sh)*.5+(1.-oc)*.55;tono*=1.-smoothstep(5.,13.,length(p.xz-uTgt.xz));}
  else {tono=mix(b,1.,(1.-smoothstep(.05,.75,luz))*.52+(1.-oc)*.28);tono-=.10*smoothstep(.85,1.,luz)*step(b,.9);}
  if(piel) tono=(1.-smoothstep(.0,.45,dif*mix(.55,1.,sh)))*.30+(1.-oc)*.22;
  if(h.y<1.5) tono=max(0.,tono-.07)*1.08;
  g0=vec4(dot(n,gR),dot(n,gU),t,h.y);
  if(h.y>1.5&&!piel){tono=(1.-smoothstep(.05,.75,luz))*.62+(1.-oc)*.34;}
  vec3 z=p-(h.y>9.&&h.y<58.?uJ[int((h.y-10.)/16.)*20].xyz:(h.y>79.?uD[0].xyz:(h.y>60.&&h.y<63.?uO[0].xyz:vec3(0))));
  g1=vec4(clamp(tono,0.,1.),tinta,dot(z,gR),dot(z,gU));}
