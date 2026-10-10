/* E2  Paired-budget search comparison over a declared finite candidate space.
   hidden target x^15 over a 1280-candidate space (5 ops x 256 imm8).
   16 train points / 64 disjoint held-out test points, drawn per seed from 0..255.
   hill-climb / annealing / random search, SAME candidate-evaluation budget, no early stop.
   every method/seed gets its own stream; budget comparisons reuse the same stream prefix. */
#include "common.h"
static int fitness(unsigned char*mem,int op,signed char imm,int*set,int n){
    int e=0; for(int i=0;i<n;i++){int d=run_candidate(mem,op,imm,set[i])-target_xor15(set[i]); e+=d<0?-d:d;} return e; }
typedef struct{int op; signed char imm; int err;} R;
static R hill(unsigned char*mem,int*tr,int n,long B){
    int op=rand()%NOPS; signed char im=(signed char)(rand()%256-128); int err=fitness(mem,op,im,tr,n);
    R b={op,im,err};
    for(long i=1;i<B;i++){ int no=op; signed char ni=im;
        if(rand()%2) no=rand()%NOPS; else ni=(signed char)(im+(rand()%11-5));
        int ne=fitness(mem,no,ni,tr,n); if(ne<=err){op=no;im=ni;err=ne;}
        if(err<b.err){b.op=op;b.imm=im;b.err=err;} }
    return b; }
static R anneal(unsigned char*mem,int*tr,int n,long B){
    int op=rand()%NOPS; signed char im=(signed char)(rand()%256-128); int err=fitness(mem,op,im,tr,n);
    R b={op,im,err}; double T=50.0,Tm=0.05,cool=pow(Tm/T,1.0/(double)(B-1));
    for(long i=1;i<B;i++){ T*=cool; int no=op; signed char ni=im;
        if(rand()%2) no=rand()%NOPS; else ni=(signed char)(im+(rand()%21-10));
        int ne=fitness(mem,no,ni,tr,n); double p=ne<=err?1.0:exp(-(ne-err)/T);
        if((double)rand()/RAND_MAX<p){op=no;im=ni;err=ne;}
        if(err<b.err){b.op=op;b.imm=im;b.err=err;} }
    return b; }
static R rnd(unsigned char*mem,int*tr,int n,long B){
    int bo=rand()%NOPS; signed char bi=(signed char)(rand()%256-128); int be=fitness(mem,bo,bi,tr,n);
    for(long i=1;i<B;i++){ int o=rand()%NOPS; signed char im=(signed char)(rand()%256-128);
        int e=fitness(mem,o,im,tr,n); if(e<be){bo=o;bi=im;be=e;} }
    R r={bo,bi,be}; return r; }
static void wilson(int k,int n,double*lo,double*hi){
    double z=1.96,p=(double)k/n,d=1+z*z/n,c=(p+z*z/(2.0*n))/d,h=z*sqrt(p*(1-p)/n+z*z/(4.0*n*n))/d; *lo=c-h;*hi=c+h; }
int main(void){
    unsigned char*mem=mk_buf(); long budgets[2]={300,3000}; int NS=40;
    const char*nm[3]={"hill-climb","annealing ","random    "};
    printf("space=%d candidates; train=16, test=64 (disjoint); %d seeds, paired across budgets\n\n",NCAND,NS);
    for(int bi=0;bi<2;bi++){ long B=budgets[bi];
        int solved[3]={0},overfit[3]={0}; double st[3]={0},se[3]={0};
        for(int s=0;s<NS;s++){
            int dom[256]; for(int i=0;i<256;i++)dom[i]=i;
            srand(9000+s); for(int i=255;i>0;i--){int j=rand()%(i+1);int t=dom[i];dom[i]=dom[j];dom[j]=t;}
            int*tr=dom,*te=dom+16;
            R r[3];
            srand(1000003u*1+s); r[0]=hill(mem,tr,16,B);
            srand(1000003u*2+s); r[1]=anneal(mem,tr,16,B);
            srand(1000003u*3+s); r[2]=rnd(mem,tr,16,B);
            for(int m=0;m<3;m++){ int e=fitness(mem,r[m].op,r[m].imm,te,64);
                st[m]+=r[m].err; se[m]+=e; if(r[m].err==0){solved[m]++; if(e>0)overfit[m]++;} } }
        printf("budget=%ld evaluations per method\n",B);
        for(int m=0;m<3;m++){ double lo,hi; wilson(solved[m],NS,&lo,&hi);
            printf("  %s solved_train=%2d/%d  95%%CI[%.2f,%.2f]  mean_train_err=%7.2f  mean_test_err=%8.2f  overfit(train=0,test>0)=%d\n",
                   nm[m],solved[m],NS,lo,hi,st[m]/NS,se[m]/NS,overfit[m]); }
        printf("\n"); }
    return 0; }
