#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <dlfcn.h>
#include <fcntl.h>
#include <unistd.h>
#include <time.h>
#include "epcgapi.h"
static FILE *out;
static void *ma(size_t n){return malloc(n);} static void mf(void*p){free(p);}
static EPS_INT32 glt(EPS_LOCAL_TIME*t){t->year=2026;t->mon=12;t->day=3;t->hour=12;t->min=0;t->sec=0;return 0;}
static EPS_INT32 ro(EPS_INT8*p){return open(p,O_RDONLY);}
static EPS_INT32 rr(EPS_INT32 f,EPS_INT8*b,EPS_INT32 n){return read(f,b,n);}
static EPS_INT32 rs(EPS_INT32 f,EPS_INT32 o,EPS_SEEK w){return lseek(f,o,w==EPS_SEEK_SET?SEEK_SET:w==EPS_SEEK_CUR?SEEK_CUR:SEEK_END);}
static EPS_INT32 rc(EPS_INT32 f){return close(f);}
static EPS_INT32 ps(EPS_INT8*d,EPS_INT32 n){return fwrite(d,1,n,out);}
#define L(n) n=dlsym(h,#n); if(!n){fprintf(stderr,"missing %s\n",#n);return 1;}
int main(int argc,char**argv){
  /* usage: h <lib> <res> <out> [opt=choice ...]  (no opts: list) */
  void*h=dlopen(argv[1],RTLD_NOW); if(!h){fprintf(stderr,"%s\n",dlerror());return 1;}
  EPS_ERR_CODE(*epcgInitialize)(EPS_INT8*,EPS_RES_FUNC*);EPS_ERR_CODE(*epcgSetResource)(EPS_INT32,EPS_INT8*);
  EPS_ERR_CODE(*epcgGetOptionList)(EPS_INT32*,EPS_INT8**);EPS_ERR_CODE(*epcgGetChoiceList)(EPS_INT8*,EPS_INT32*,EPS_INT8**);
  EPS_ERR_CODE(*epcgSetPrintOption)(EPS_INT8*,EPS_INT8*);EPS_ERR_CODE(*epcgGetPageAttribute)(EPS_UINT32,EPS_PVOID);
  EPS_ERR_CODE(*epcgStartJob)(EPS_PrintStream,const EPS_INT8*);EPS_ERR_CODE(*epcgStartPage)(void);
  EPS_ERR_CODE(*epcgRasterOut)(EPS_INT8*,EPS_INT32,EPS_INT32);EPS_ERR_CODE(*epcgEndPage)(EPS_BOOL);EPS_ERR_CODE(*epcgEndJob)(void);
  L(epcgInitialize)L(epcgSetResource)L(epcgGetOptionList)L(epcgGetChoiceList)L(epcgSetPrintOption)L(epcgGetPageAttribute)
  L(epcgStartJob)L(epcgStartPage)L(epcgRasterOut)L(epcgEndPage)L(epcgEndJob)
  EPS_RES_FUNC rf={sizeof rf,ma,mf,glt,ro,rr,rs,rc};
  int e=epcgInitialize("L365 Series",&rf); printf("init=%d\n",e);
  e=epcgSetResource(1,argv[2]); printf("res=%d\n",e);
  EPS_INT32 oc=0; epcgGetOptionList(&oc,NULL); EPS_INT8**ol=malloc(oc*sizeof*ol); epcgGetOptionList(&oc,ol);
  for(int i=0;i<oc;i++){
    EPS_INT32 cc=0; epcgGetChoiceList(ol[i],&cc,NULL); EPS_INT8**cl=malloc((cc+1)*sizeof*cl); epcgGetChoiceList(ol[i],&cc,cl);
    const char*pick=NULL; for(int a=4;a<argc;a++){size_t k=strlen(ol[i]); if(!strncmp(argv[a],ol[i],k)&&argv[a][k]=='=')pick=argv[a]+k+1;}
    if(argc<=4){printf("%s:",ol[i]);for(int j=0;j<cc;j++)printf(" %s",cl[j]);printf("\n");}
    if(!pick&&cc>0)pick=cl[0];
    e=epcgSetPrintOption(ol[i],(EPS_INT8*)pick); if(e)printf("setopt %s=%s -> %d\n",ol[i],pick,e);
  }
  if(argc<=4)return 0;
  out=fopen(argv[3],"wb");
  e=epcgStartJob(ps,"test"); printf("startjob=%d\n",e);
  e=epcgStartPage(); printf("startpage=%d\n",e);
  EPS_UINT32 w=0,hh=0; epcgGetPageAttribute(EPS_PAGEATTRIB_PRINTABLEAREA_WIDTH,&w); epcgGetPageAttribute(EPS_PAGEATTRIB_PRINTABLEAREA_HEIGHT,&hh); printf("printable %u x %u\n",w,hh);
  unsigned char*row=malloc(w*3);
  unsigned LINE=atoi(getenv("LINE")); int CR=atoi(getenv("CR")),CG=atoi(getenv("CG")),CB=atoi(getenv("CB")); for(unsigned y=0;y<hh;y++){ for(unsigned x=0;x<w;x++){unsigned char*p=row+x*3; int on=(y==LINE); p[0]=on?CR:255;p[1]=on?CG:255;p[2]=on?CB:255;}
    e=epcgRasterOut((EPS_INT8*)row,w*3,w); if(e){printf("raster %u -> %d\n",y,e);break;} }
  e=epcgEndPage(0); printf("endpage=%d\n",e); e=epcgEndJob(); printf("endjob=%d\n",e); fclose(out); return 0; }
