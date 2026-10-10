/* E4  compact target-oblivious state: narrow 1-op base + exact patches vs full table, three targets.
   Exhaustive best 1-op fit over 256 inputs. Output patches use target-output offsets;
   the lower offset is counted in the bit estimate. Fixed schema/header costs are excluded. */
#include "common.h"
static int T1(int x){return x^0x0F;} static int T2(int x){return (x^0x0F)+5;} static int T3t[256];
int main(void){
    unsigned char*mem=mk_buf(); for(int i=0;i<256;i++)T3t[i]=i; srand(777);
    for(int i=255;i>0;i--){int j=rand()%(i+1);int t=T3t[i];T3t[i]=T3t[j];T3t[j]=t;}
    int(*tf[3])(int)={T1,T2,NULL};
    const char*tn[3]={"T1 x^15 (in family)","T2 (x^15)+5 (needs 2 ops)","T3 fixed random permutation"};
    for(int ti=0;ti<3;ti++){
        int bd=257,bo=-1; signed char bi=0;
        for(int c=0;c<NCAND;c++){ int op=c/NIMM; signed char im=(signed char)(c%NIMM-128); int d=0;
            for(int x=0;x<256;x++){ int w=ti==2?T3t[x]:tf[ti](x); if(run_candidate(mem,op,im,x)!=w) d++; }
            if(d<bd){bd=d;bo=op;bi=im;} }
        int lo=1<<30,hi=-(1<<30); for(int x=0;x<256;x++){int w=ti==2?T3t[x]:tf[ti](x); if(w<lo)lo=w; if(w>hi)hi=w;}
        int ob=1; while((1<<ob)<(hi-lo+1)) ob++;
        int offset_bits = lo > 0 ? (int)ceil(log2((double)lo + 1.0)) : 0;
        long narrow=11;
        /* Store patched outputs as (target_output - lo), requiring offset_bits
           to encode lo. If bd==0, the base already computes the whole target. */
        long list = bd ? narrow + offset_bits + (long)bd*(8+ob) : narrow;
        long mask = bd ? narrow + offset_bits + 256 + (long)bd*ob : narrow;
        long table = offset_bits + 256L*ob;
        long best = bd ? list : narrow;
        const char*w = bd ? "list-hybrid" : "base-only";
        if(bd && mask<best){best=mask;w="mask-hybrid";}
        if(table<best){best=table;w="full-table";}
        printf("%s\n  best 1-op base (%s,%d) disagrees on %d/256, output needs %d bits\n",tn[ti],op_name_for(bo),(int)bi,bd,ob);
        printf("  bits: narrow-alone=%ld (error unless disagree=0)  list-hybrid=%ld  mask-hybrid=%ld  full-table=%ld (offset metadata=%d bits)\n",narrow,list,mask,table,offset_bits);
        printf("  adaptive min = %ld bits via [%s]  (%.1f%% vs full table)\n\n",best,w,100.0*(1.0-(double)best/(double)table)); }
    return 0; }
