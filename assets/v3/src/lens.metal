#include <metal_stdlib>
using namespace metal;
constexpr sampler sm(coord::normalized, address::clamp_to_edge,filter::linear);
struct Params {float m,i,t,u,seconds,win,off,apex,width,height,zoom,anim,dir,style,gantry,extra;};
struct V {float4 p [[position]];float2 uv;float2 src;float d;};
float hash(float2 p){float3 p3=fract(p.xyx*float3(.1031,.1030,.0973));p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
float noise(float2 p){
 float2 f=fract(p);p=floor(p);f=f*f*(3.-2.*f);
 return mix(mix(hash(p),hash(p+float2(1,0)),f.x),mix(hash(p+float2(0,1)),hash(p+float2(1)),f.x),f.y);
}
float fb(float2 v){
 float s=0.,a=.54;for(int j=0;j<5;j++){s+=noise(v)*a;v=float2(1.67*v.x-1.31*v.y,1.31*v.x+1.67*v.y)+1.21;a*=.48;}return s;
}
float sq(float a){return a*a;}
float pow4(float x){return sq(sq(x));}
vertex V project(uint idx [[vertex_id]],texture2d<float> depth [[texture(0)]],constant Params& a [[buffer(0)]]){
 float2 q=float2(float(idx%513)/512.,float(idx/513)/288.);
 float2 tex=float2(q.x,q.y*a.win+a.off);
 float d=depth.sample(sm,tex,level(0)).x;
 float u=a.u,t=a.t,m=a.m,i=a.i;
 float face=smoothstep(.0,.12,tex.y);
 if(a.win>1.)d*=face;
 if(m==0.&&i==15.)d=mix(d,.58,1.-smoothstep(.06,.17,abs(q.x-.38)));
 // World coordinates on an inverse-depth mesh at reference focal length.
 float Z=1./(.41+ d*.59);
 float3 P=float3((q-.5)*float2(1.77778,1.)*Z,Z);
 float ride=(u-.5)*a.dir;
 float3 cam=float3(-a.gantry*ride,.012*sin(u*3.14159),.036*(u-.5)*a.dir);
 float2 R=(P.xy-cam.xy)/(P.z-cam.z);
 R.x-=a.gantry*ride*.42;
 float angle=(u-.5)*a.anim;
 if(m==0. && (i==9 ||i==30 || i==10))angle*=1.84;
 float2 rot=float2(R.x*cos(angle)-R.y*sin(angle),R.x*sin(angle)+R.y*cos(angle));
 R=rot/float2(1.77778,1.);
 float y=tex.y,x=tex.x;
 float edge=smoothstep(.01,.4,d);
 bool cloth=(m==1 && i>=10 && i<=14);
 bool leaf=(m==0 && i>=25 && i<=28)||(m==1 && (i>=4 && i<=6));
 if(leaf||cloth){
  float bend=sin(19*x+9*y-5.6*u)+.37*sin(51*x-3*y-7.4*u);
  R.x+=edge*.0065*bend;
  R.y+=edge*.005*sin(16*x+13*y+5*u);
 }
 if(m==1 && (i==1||i==8||i==9)){
  float sway=sin(6*u+floor(16*x)*.41);
  R.x+=.016*smoothstep(.65,1.,tex.y)*sway;
 }
 if(m==0&&i==15)R.x+=.0031*sin(t*64.)*exp(-sq((x-.38)*14.))*sin(3.14*y);
 if(m==0&&i==14)R.y+=.020*sin(7.*u+10.*x)*edge;
 if(m==0&&i==8)R.y+=.007*sin(5.*u+19.*x)*edge;
 if(m==1&&i==15)R.y+=.012*sin(5.*u+7*x);
 if(m==1&&i==31)R.y+=.021*sin(5.*u+1.4*x);
 if(m==0&&i==13)R.y+=.010*exp(-4.*u)*sin(26.*u)*smoothstep(.0,.22,tex.y);
 if(m==1&&i==0)R.x+=.004*sin(45*x+41*y+u*12.)*smoothstep(.7,1.,y);
 float2 clip=R*float2(2,-2)*a.zoom;
 V out;out.p=float4(clip,0.,1.);out.uv=tex;out.src=q;out.d=d;
 return out;
}
float3 film(float3 x){
 x=clamp(x,0.,1.);
 return x*(1.+.053*(1.-x)*(2.*x-1.));
}
float3 metallic(float3 c,float y,float x,float u,float m,float3 n){
 float gloss=pow(saturate(max(c.r,max(c.g,c.b))),3.);
 float3 H=normalize(float3((u-.5)*2.-(x-.5)*1.9,-.37,.95));
 float wrap=exp(-sq((x+.18*y+.16-1.48*u)*3.2));
 float shine=pow(saturate(dot(n,H)),28.);
 return c*(.91+.12*wrap+.1*dot(n,H))+mix(float3(1,.79,.54),float3(.84,.93,1),m)*gloss*(.23*wrap+.59*shine);
}
float droplets(float2 uv,float t,float n){
 float2 p=uv*float2(45.,18.)*n;
 p.y+=t*(-6.*n);p.x+=sin(uv.y*3+t*.78);
 float2 id=floor(p);float r=hash(id);
 float2 d=fract(p)-.5+(r-.5)*.63;
 return exp(-sq(d.x*16.)-sq(d.y*8.))*smoothstep(.76,.99,r);
}
float vapour(float2 p,float t){
 p.y+=.19*t;p.x+=.059*t;
 float w=fb(p*float2(6,3)+float2(2.,t*.03));
 float f=fb(float2(13,4)*p+float2(6.*w,w*.66));
 return .75*pow(smoothstep(.34,.78,f),1.7)+.25*exp(-sq((f-.54)*25.));
}

// Coordinates in units of screen height. A damped, dispersive capillary wave packet.
float pool(float2 p,float t){
 if(t<=0.)return 0.;
 float r=length(p),a=atan2(p.y,p.x);
 float q=r-.495*t;
 float wave=.021*sin(44.*q+7.*t-8.*q*q)*exp(-sq(q/(.093+.156*t))-1.32*t);
 wave+=.005*sin(92.*(r-.347*t)-9.*t)*exp(-sq((r-.347*t)/(.1+.072*t))-1.4*t);
 float dimple=-.048*exp(-sq(r/.071)-sq((t-.097)/.094));
 float crown=.056*(.86+.14*cos(16.*a+1.9*sin(3.*a)))*exp(-sq((r-.078-.25*t)/.023)-sq((t-.11)/.073));
 float jet=.112*exp(-sq(r/(.030+.012*cos(14.*t)))-sq((t-.313)/.092));
 float after=-.009*sin((r-.31*(t-.72))*78.)*exp(-sq((r-.31*(t-.72))/.09)-2.*max(0.,t-.72))*smoothstep(.70,.79,t);
 return (wave*smoothstep(.01,.16,t)+dimple+crown+jet+after)*smoothstep(0.,.043,t);
}
float3 studioLight(float3 r){
 float window=exp(-sq((r.y-.45)*6.))*smoothstep(.55,.98,abs(r.x));
 float top=exp(-sq((r.y-.77)*28.))*.6;
 float strip=exp(-sq((r.x-.21)*17.)-sq((r.y-.52)*3.3));
 return float3(.16,.043,.012)+float3(1,.92,.73)*(window*5.+top+strip*4.)+float3(1.,.45,.06)*.59*exp(-sq((r.y+.16)*3.8));
}
float3 bead(float3 base,float2 p,float radius,float squash){
 p.y*=squash;
 float r=length(p)/radius;
 if(r>1.04)return base;
 float3 n=float3(p.x/radius,-p.y/radius,sqrt(max(0.,1.-r*r)));
 float3 refl=reflect(float3(0,0,-1),n);
 float3 glow=studioLight(refl);
 float spec=exp(-sq((n.x+.27)*9.)-sq((n.y-.59)*18.));
 float3 transmission=mix(float3(.19,.048,.004),float3(.98,.55,.065),smoothstep(-.1,.27,n.y))*(.65+.26*refl.x);
 float3 light=transmission+glow*(.22+.48*pow4(r))+.89*spec+float3(.97,.68,.31)*exp(-sq((r-.91)*29.))*.69;
 return mix(base,light,1.-smoothstep(.94,1.03,r));
}
float3 tea(float3 c,float2 sp,float2 uv,texture2d<float> photo,float time){
 float t=time-1.255;
 float2 p=(sp-float2(.5,.754))*float2(1.77778,1.);
 if(t>=0. && sp.y>.532){
  // Trace from the eye toward the disturbed free surface; solve the vertical intersection.
  float2 q=float2(p.x,p.y/.32);
  float low=-.074,hi=.124;
  for(int j=0;j<9;j++){
   float mid=.5*(hi+low);
   float h=pool(q+float2(0,mid*2.96),t);
   if(mid>h) hi=mid;else low=mid;
  }
  q.y+=(hi+low)*1.48;
  float e=.0015;
  float hx=pool(q+float2(e,0),t)-pool(q-float2(e,0),t);
  float hy=pool(q+float2(0,e),t)-pool(q-float2(0,e),t);
  float3 n=normalize(float3(-hx,2.*e,-hy));float3 eye=normalize(float3(0.,.32,.95));
  float3 r=reflect(-eye,n);
  float3 tr=refract(-eye,n,1./1.334);
  float f=.022+.978*pow(1.-saturate(dot(eye,n)),5.);
  float3 env=studioLight(r);
  float2 disp=float2(tr.x,tr.z+.71)*.123;
  float3 local=photo.sample(sm,uv+disp).rgb;
  float3 lit=local*(1.-.83*f)*(.98+.68*dot(n,float3(.39,0.,-.66)))+f*env;
  lit+=float3(.99,.71,.37)*.76*pow(saturate(dot(r,normalize(float3(-.21,.57,-.82)))),56.);
  float amount=smoothstep(.0,.115,length(n.xz)+.003)*smoothstep(.539,.64,sp.y);
  c=mix(c,lit,amount);
 }
 if(t<.02 && t>-.78)c=bead(c,p+float2(0.,.755-1.49*sq(t+.708)),.0365,.87);
 if(t>.29&&t<.745)c=bead(c,p+float2(0.,.159-1.67*sq(t-.449)),.014,.91);
 if(t>0.&&t<.51){
  for(int j=0;j<14;j++){
   float a=6.283185*j/14.,v=.5+.5*hash(float2(3,j));
   float2 flight=float2(cos(a),.32*sin(a))*(.051+t*.49*v);
   flight.y+=1.96*t*t-.92*v*t;
   if(1.96*t<.92*v)c=bead(c,p-flight,.004*v+.001,.92);
  }
 }
 return c;
}

fragment float4 expose(V v [[stage_in]],texture2d<float> photo [[texture(0)]],texture2d<float> depth [[texture(1)]],constant Params& a [[buffer(0)]]){
 float2 uv=v.uv;float2 sp=v.p.xy/float2(a.width,a.height);
 float u=a.u,t=a.t,m=a.m,i=a.i,x=sp.x,y=sp.y;
 float2 step=float2(1./photo.get_width(),1./photo.get_height());
 float2 flow=uv;
 bool leaves=(m==0 && i>=25 && i<=28)||(m==1 && i>=4 && i<=6);
 bool silver=(m==1 && (i==1||i==8||i==9||i==16||i==35));
 bool metal=silver||(m==0&& (i==1||i==2||i==3||i==4||i==5||i==6||i==8||i==12||i==17||i==30));
 bool food=((i>=18&&i<=24&&(m==0||i>=21)))||(m==1 && (i==25||i==27||i==29));
 float steam=0.,glint=0.;
 if(food || i==37 && m==0){
  float h=smoothstep(.19,.61,y)*(1.-smoothstep(.47,.75,y));
  steam=h*vapour(sp,t*1.44)*((i==22||i==21||i==27||i==37||i==18)?.27:.09);
  flow.x+=steam*.006*(noise(sp*42.+t*3.)-.5);
 }
 if(m==1&&i==3){
  float mask=smoothstep(.5,.63,y);
  float waterfall=fb(uv*float2(105.,5.)-float2(0.,u*5.));
  flow.y-=mask*(waterfall-.46)*.13;flow.x+=mask*(waterfall-.52)*.014;
  glint=mask*max(0.,waterfall-.37)*.46;
 }
 if(m==1&&(i==30||i==37||i==29)||m==0&&i==37){
  float amt=(i==37&&m==1)?smoothstep(.795,.836,uv.y):smoothstep(.5,.59,y);
  float waves=(fb(uv*float2(29.,90.)-float2(1.8*t,4.*t))-.5);
  flow+=(i==37&&m==0?.21:1.)*amt*float2(.021*waves,.033*waves);
  glint+=(i==37&&m==0?.12:1.)*amt*(smoothstep(.15,.42,waves)*.18);
 }
 float3 c=photo.sample(sm,flow).rgb;
 // Uninterrupted backdrop. The thin source margin is an actual sampled strip of studio colour.
 if(a.win>1. && uv.y<.046){
   float3 b=0.;
   for(int j=-8;j<=8;j++) b+=photo.sample(sm,float2(.5+.051*j,.012)).rgb/17.;
   float3 col=0.;float scale=clamp(-uv.y*.12,.003,.035);
   for(int j=-9;j<=9;j++) col+=photo.sample(sm,float2(uv.x+scale*j*.112,.006)).rgb/19.;
   b=mix(col,b,smoothstep(-.012,.26,-uv.y));
   float halo=exp(-sq((x-.34-.29*u)*1.9)-sq((y-.59)*2.3));
   b=mix(col,b*mix(.54,1.11,halo)+float3(.014,.009,.012)*halo,smoothstep(-.016,.29,-uv.y));
   c=mix(b,c,smoothstep(-.013,.042,uv.y));
 }
 float L=dot(c,float3(.27,.59,.14));
 if(metal||food||leaves||i==11||i==7){
  float2 g=float2(depth.sample(sm,uv+float2(.004,0.)).x-depth.sample(sm,uv-float2(.004,0.)).x,depth.sample(sm,uv+float2(0.,.008)).x-depth.sample(sm,uv-float2(0.,.008)).x);
  float2 detail=float2(dfdx(L),dfdy(L));
  float3 N=normalize(float3(g*8.-detail*1.75,1.));
  float mask=smoothstep(.41,.58,y);
  float3 lit=metallic(c,y,x,u,silver?1.:0.,N);
  c=mix(c,lit,(metal?.85:.42)*mask);
 }
 if(i==0 || (m==1&&(i==2||i==33||i==37))){
  float amount=(i==37?.41:.28);
  float h=exp(-sq((uv.y-(i==37?.46:.487))*(i==37?8.:11.)));
  float fog=fb(float2(uv.x*6.-.51*t,uv.y*21.+t*.19));
  c=mix(c,i==37?float3(.74,.78,.92):float3(1.,.9,.83),amount*h*smoothstep(.2,.71,fog)*(1.-smoothstep(.22,.41,v.d)));
  if(m==1&&i==37){
    float stage=smoothstep(.18,.45,u*.95-.34*uv.x+.16*sin(29.*uv.x));
    float lights=smoothstep(.32,.86,c.r)*saturate((c.r-c.b)*2.)*smoothstep(.39,.48,uv.y);
    c*=1.-.62*lights*(1.-stage);
    c+=float3(.77,.43,.096)*lights*stage;
    float2 lpos=float2(uv.x,uv.y);
    float haze=fb(lpos*float2(7,22)+float2(.44*t,-.07*t));
    c+=float3(.46,.57,.69)*exp(-sq((uv.y-.754+.034*sin(uv.x*8.+t))*19.))*smoothstep(.33,.82,haze)*.24;
    c*=1.-u*.13*(1.-lights);

    c+=float3(.39,.25,.11)*lights*(.43+.53*sin(t*3.5+24*uv.x));
  }
 }
 if(i==0){
  float warm=exp(-sq((x+.17-.52*u)*1.83)-sq((y-.46)*2.66));
  c+=float3(1.,.62,.24)*warm*.098;
  if(m==1)c+=.1*smoothstep(.55,.76,uv.y)*pow(saturate(c.r),5.)*sin(t*10.+uv.y*137.);
 }
 if(m==0&&i==29)c+=float3(.78,.9,1.)*(droplets(sp,t,1.1)*.53+droplets(sp,t,.65)*.48);
 if(m==1&&i==32){
  c*=1.+.45*(fb(uv*6.+t*3.)-.46);
  c+=float3(1.,.36,.05)*droplets(float2(x,1.-y),t*3.,.94);
 }
 if(m==1&&i==15)c*=.93+.16*exp(-sq((x-.11-.81*u)*4.));
 c+=glint*float3(.89,.95,1.);
 c=mix(c,float3(.96,.90,.82),steam);
 if(i==37 && m==0)c=tea(c,sp,flow,photo,t);
 if(i==0.){
   // A distant flock crosses the valley. Wing foreshortening and lift vary by bird.
   for(int j=0;j<8;j++){
     float fj=float(j);
     float X=(m==0.?1.:-1.)*(sp.x-.50)+.52-.85*t*.57+.038*fj;
     float Y=sp.y-(.220+.019*sin(t*4.+fj)+.008*fj*(j%2?1.:-1.)-.028*t);
     float radius=.0135-.00061*fj;
     if(abs(X)<radius && abs(Y)<.045){
       float f=sin(21.*t+fj*2.96);
       float d=abs(X/radius),h=radius*1.3;
       float arc=-.64*d*(1.-d)-f*d*.60;
       float ydiff=abs(Y-h*arc);
       float body=exp(-sq(Y/(h*.092))-sq(X/(radius*.31)));
       float wing=(1.-smoothstep(h*.024,h*.104*(1.-d*.55),ydiff))*(1.-smoothstep(.84,1.,d));
       c=mix(c,float3(.075,.064,.056),saturate(body+wing)*(.85-.038*fj));
     }
   }
 }
 if(i==1.&&m==0.){
   // Fine driven droplets catching sunlight above wet glazed terracotta
   float z=0.;
   for(int j=0;j<2;j++){
    float2 rain=sp*float2(78.+float(j)*18.,9.+float(j)*9.);
    rain.y-=t*(14.+float(j)*8.);rain.x+=sp.y*3.;
    float rand=hash(floor(rain));
    float2 coords=fract(rain)-.5;
    z+=exp(-sq((coords.x+.66*(rand-.5))*34.)-sq(coords.y*6.5))*smoothstep(.64,1.,rand);
   }
   c+=float3(.35,.47,.55)*z*.36;
 }
 if(m==0&&i==33){
   c+=float3(.45,.28,.06)*pow(saturate(c.r-c.b+.12),2.)*smoothstep(.52,.8,y)*smoothstep(-.2,.4,u-.48*x);
 }
 float shade=1.-.105*dot(sp-.5,sp-.5);
 float grain=(hash(v.p.xy+floor(t*24.)*3.)-.5)*.009;
 return float4(film(c*shade+grain),1.);
}
