#include <metal_stdlib>
using namespace metal;
float hash(float2 p){
 float3 p3=fract(p.xyx*float3(.1031,.1030,.0973));p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);
}
float noise(float2 p){
 float2 f=fract(p);p=floor(p);f=f*f*(3.-2.*f);
 return mix(mix(hash(p),hash(p+float2(1,0)),f.x),mix(hash(p+float2(0,1)),hash(p+float2(1)),f.x),f.y);
}
kernel void glaze(device const uchar4* src [[buffer(0)]],device uchar4* dst [[buffer(1)]],constant float *a [[buffer(2)]],uint2 xy [[thread_position_in_grid]]){
 int w=int(a[0]),h=int(a[1]),i=xy.x+w*xy.y;
 float2 uv=float2(xy)/float2(w,h),p=uv*float2(1920,1080);
 float t=a[2],u=a[3],silver=a[4];
 float3 c=float3(src[i].bgr)/255.;
 float3 L=float3(.26,.64,.10);
 float l=dot(c,L),grain=hash(float2(xy))-.5;
 float paper=(noise(p*.24)-.5)*.052+(noise(p*float2(.06,.57))-.5)*.03+(noise(p*.025)-.5)*.042;
 float3 glow=0.; float edge=0.;
 for(int k=1;k<=3;k++){
  int r=max(int(float(w)/1920.*float(k*k)*.85),1);
  float3 up=float3(src[max(0,i-w*r-r)].bgr)/255.,dn=float3(src[min(w*h-1,i+w*r+r)].bgr)/255.;
  glow+=max(float3(0.),(up+dn)*.5-.74);
  edge+=(dot(dn-up,L))*.099/float(k);
 }
 float glint=uv.x+.16*uv.y+.025*sin(uv.y*7.+t*3.)-(-.16+1.64*u);
 float light=exp(-glint*glint*60.);
 float metall=smoothstep(.44,.83,l)*smoothstep(.43,.53,uv.y);
 float3 foil=mix(float3(1,.81,.50),float3(.72,.9,1),silver);
 c*=1.+paper+.04*noise(p*.009)-.1*dot((uv-.5)*float2(1.65,1.),(uv-.5)*float2(1.65,1.));
 c+=edge+grain*(.028+.026*l)+glow*.126;
 c+=foil*metall*(.12+noise(floor(p*1.15))*.22)*light;
 c+=foil*.025*light*smoothstep(.46,.9,uv.y);
 dst[i]=uchar4(uchar3(saturate(c.bgr)*255.+.5),255);
}
