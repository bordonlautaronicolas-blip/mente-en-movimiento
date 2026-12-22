#version 300 es
// Lápiz sobre papel: contorno con presión y temblor, rayado que sigue el volumen, difumino y grano.
precision highp float;
out vec4 o; uniform sampler2D a0,a1; uniform vec2 uRes; uniform vec3 uPal[96],uTin[96]; uniform float uSeed,uPx,uRev,uBor;
float H(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float N(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(H(i),H(i+vec2(1,0)),f.x),mix(H(i+vec2(0,1)),H(i+vec2(1,1)),f.x),f.y);}
float F(vec2 p){return .5*N(p)+.3*N(p*2.1+7.)+.2*N(p*4.3+3.);}
vec4 A(vec2 c){return texelFetch(a0,ivec2(clamp(c,vec2(0),uRes-1.)),0);}
float borde(vec2 c,float r){
  vec4 m=A(c);float s=0.;
  for(int i=0;i<12;i++){float a=float(i)*.5236;vec4 q=A(c+r*vec2(cos(a),sin(a)));float d=0.;
    float dz=abs(q.z-m.z)/min(q.z,m.z);
    if(abs(q.w-m.w)>.5) d=(dz>.006||q.w<1.5||m.w<1.5)?1.:.55; else if(m.w>1.5){ if(dz>.05) d=1.; else d=.7*smoothstep(.75,1.35,length(q.xy-m.xy)); }
    s+=d;}
  return clamp(s/5.,0.,1.);}
float rayas(vec2 h,float nz,float ang,float paso,float tono,float sd){
  float c=cos(ang),s=sin(ang);vec2 q=vec2(h.x*c+h.y*s,-h.x*s+h.y*c)*uPx/paso;
  q.x+=nz*uPx*.055/paso+(N(q*vec2(.12,.045)+sd)-.5)*1.7;
  float i=floor(q.x),f=fract(q.x)-.5;f+=(H(vec2(i,sd))-.5)*.35;
  float len=N(vec2(i*3.7+sd,q.y*.10+H(vec2(i,sd+2.))*50.));
  float w=.10+.26*tono;float l=1.-smoothstep(w-.09,w+.09,abs(f));
  return l*smoothstep(.22,.42,len+tono*.45)*(.65+.35*H(vec2(i,sd+9.)));}
void main(){
  vec2 c=gl_FragCoord.xy;float k=uRes.y/1080.;vec2 u=c/k;
  float gr=F(u*.55),gf=N(u*1.3+3.);                    // grano fijo del papel
  vec2 wb=(vec2(N(u*.018+uSeed*3.1),N(u*.018+40.+uSeed*2.3))-.5)*5.*k+(vec2(N(u*.09+uSeed),N(u*.09+9.+uSeed))-.5)*1.7*k;
  vec4 g=texelFetch(a1,ivec2(c),0),m=A(c);
  float pr=.65+.6*N(u*.011+uSeed*.7+5.);
  float e=borde(c+wb,2.35*k*pr);
  vec2 w2=(vec2(N(u*.013+uSeed*1.7+70.),N(u*.013+uSeed+90.))-.5)*11.*k;
  float e2=borde(c+w2,1.1*k)*smoothstep(.45,.75,N(u*.007+uSeed*.3+20.));
  bool piel=m.w>9.&&m.w<58.&&(abs(mod(m.w-10.,16.)-9.)<.5||abs(mod(m.w-10.,16.)-4.5)<.6);
  float t=g.x,nz=piel?0.:sqrt(max(0.,1.-dot(m.xy,m.xy)));vec2 h=g.zw;
  float tk=0.;
  tk=max(tk,.62*rayas(h,nz,.85,11.,t,uSeed+1.)*smoothstep(.10,.30,t));
  tk=max(tk,.72*rayas(h,nz,.45,9.,t,uSeed+4.)*smoothstep(.36,.60,t));
  tk=max(tk,.80*rayas(h,nz,1.35,7.5,t,uSeed+7.)*smoothstep(.58,.80,t));
  if(piel) tk*=.6;
  // color plano de la paleta con textura de lápiz + sombra rayada en el mismo color, más oscuro
  int id=int(m.w+.5);bool fondo=m.w<1.5;vec3 C=uPal[id],NB=vec3(.878),PI_=vec3(.043,.192,.208);
  float gg=smoothstep(.16,.62,gr*.65+gf*.35),osc=1.-dot(C,vec3(.3,.6,.1));
  float dif=t*t*.5+.08*smoothstep(.05,.4,t);
  float s1=1.-(1.-tk*mix(.55,1.,gg))*(1.-dif*mix(.5,1.,gg));
  vec3 S=piel?mix(C,vec3(.357,.424,.451),.75):mix(C*.42,PI_*.8,.55);
  vec3 F=mix(C,mix(C,vec3(.965),.32),(1.-gg)*(.45+.4*osc));          // el papel asoma en el grano
  F=mix(F,mix(C,vec3(.965),.22),.5*rayas(h,nz,1.0,6.5,.5,uSeed+12.)*(osc>.6?.55:.35)*(piel?0.:1.));
  float al=1.;
  if(fondo){F=vec3(.357,.424,.451);al=s1;} else F=mix(F,S,s1*(osc>.75?.85:.92));
  if(g.y<0.) F=mix(F,vec3(.965),-g.y);
  if(g.y>0.){float q=g.y*mix(.82,1.,gg);if(fondo){al=1.-(1.-al)*(1.-q*.8);}else F=mix(F,uTin[id],q);}
  e*=mix(.76,1.,gg);float L=1.-(1.-.97*e)*(1.-.5*e2*mix(.4,1.,gg));
  F=mix(F,PI_,al>0.?L/max(1.-(1.-al)*(1.-L),1e-4):0.);if(!fondo) al=1.; else al=1.-(1.-al)*(1.-L);
  // la escena se dibuja y se borra con trazos en diagonal
  float dg=(u.x*.8+(1080.-u.y)*.6)/2184.;float st=N(vec2((u.x*.6-u.y*.8)*.045,(u.x*.8+u.y*.6)*.004));
  float z=dg*.72+st*.28;al*=smoothstep(z-.015,z+.035,uRev*1.06)*(1.-smoothstep(z-.035,z+.015,uBor*1.06));
  o=vec4(F*al,al);}
