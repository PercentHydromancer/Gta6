// Continuous, domain-warped terrain. Tile edges share the same world coordinates.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
using namespace std;
using byte_t=uint8_t;
struct RGB { byte_t r,g,b; };
constexpr int N=2000, S=1024;
static RGB col[3][S*S], normalMap[3][S*S];
static RGB colorPlane[N*N];
static byte_t response[N/2][N/2][4];
static unsigned seed;
static inline float sat(float x){return clamp(x,0.f,1.f);}
static inline float smooth(float t){t=sat(t);return t*t*(3-2*t);}
static inline float lerp1(float a,float b,float m){return a+m*(b-a);}
static inline float hash2(int x,int y){
 unsigned n=x*1597334677u+y*3812015801u+seed;
 n=(n^(n>>16))*0x7feb352du;n=(n^(n>>15))*0x846ca68bu;
 return float((n^(n>>16))>>8)*(1.f/16777216);
}
static inline float noise(float x,float y){
 int a=floorf(x),b=floorf(y);
 float u=smooth(x-a),v=smooth(y-b);
 return lerp1(lerp1(hash2(a,b),hash2(a+1,b),u),lerp1(hash2(a,b+1),hash2(a+1,b+1),u),v);
}
static inline int indexAt(float x,float z){
 return (int(floorf(x))&1023)+((int(floorf(z))&1023)<<10);
}
static inline byte_t channel(float v){return byte_t(clamp(v+.5f,0.f,255.f));}
int main(int argc,char** argv){
 if(argc!=4||sizeof(RGB)!=3)return 1;
 int id=atoi(argv[1]),first=atoi(argv[2]),count=atoi(argv[3]);
 seed=4831u+14771u*id;
 if(fread(col,1,sizeof(col),stdin)!=sizeof(col)||fread(normalMap,1,sizeof(normalMap),stdin)!=sizeof(normalMap))return 2;
 // Slightly different white balance and soil saturation for each operation.
 float palette[8][3]={{.92,1.13,.9},{1.15,1.05,.88},{1.06,1.1,1.13},{1.1,1.01,.96},{1.04,1.23,.97},{1.14,1.07,1.03},{.86,.96,1.04},{1.03,1.04,1.14}};
 auto tint=palette[id];
 for(int tile=first;tile<first+count;tile++){
  #pragma omp parallel for schedule(static)
  for(int j=0;j<N;j++){
   float z=(tile/10*N+j+.5f)*.032f;
   for(int i=0;i<N;i++){
    float x=(tile%10*N+i+.5f)*.032f;
    float a=noise(x*.034f,z*.034f),b=noise(z*.067f+32,x*.067f);
    float u=x+3.1f*b,v=z+3.7f*a;
    float c=noise(u*.24f,v*.24f),d=noise(v*1.34f,u*1.34f);
    float scatter=noise(x*7.5f,z*7.5f);
    float moisture=a*.39f+b*.24f+c*.21f+d*.10f+scatter*.06f;
    float bank=smooth((moisture-.48f)*8);
    float rock=smooth((b*.33f+c*.36f+d*.22f+scatter*.09f-.56f)*9);
    float layers[3]={(1-bank)*(1-rock),bank*(1-rock),rock};
    float r=0,g=0,bl=0,nx=0,ny=0;
    const float cs[3]={1,.8f,-.6f},sn[3]={0,.6f,.8f};
    for(int k=0;k<3;k++){
     float w=layers[k]; if(w<=0)continue;
     float scale=41.f+7.5f*k+id*.87f;
     float du=x+1.63f*a+.21f*c, dv=z+1.51f*b+.13f*c;
     int idx=indexAt(scale*(du*cs[k]-dv*sn[k]),scale*(du*sn[k]+dv*cs[k]));
     RGB rgb=col[k][idx],normal=normalMap[k][idx];
     r+=w*rgb.r;g+=w*rgb.g;bl+=w*rgb.b;
     float mx=normal.r-128.f,my=128.f-normal.g;
     nx+=w*(mx*cs[k]+my*sn[k]);ny+=w*(my*cs[k]-mx*sn[k]);
    }
    float sun=.86f+.26f*noise(v*.014f,u*.014f)+.12f*(scatter-.5f);
    colorPlane[j*N+i]={channel(r*sun*tint[0]),channel(g*sun*tint[1]),channel(bl*sun*tint[2])};
    if(!((i|j)&1)){
     auto dst=response[j/2][i/2];
     dst[0]=channel(128+nx);dst[1]=channel(128+ny);
     dst[2]=channel(moisture*255);dst[3]=channel(rock*255);
    }
   }
  }
  if(fwrite(colorPlane,1,sizeof(colorPlane),stdout)!=sizeof(colorPlane)||
     fwrite(response,1,sizeof(response),stdout)!=sizeof(response))return 3;
 }
 return fflush(stdout);
}
