/* E3  Twin-constructibility audit, EXHAUSTIVE over the declared space (all 1280 candidates).
   Part 1: for each of 15 declared train/test splits, find candidate groups that agree on all 16 train
           points; does any group disagree on held-out points (test-64, and anywhere on 0..255)?
   Part 2: full-domain function-identity groups (which candidates compute the literal same function?). */
#include "common.h"
static int full_out[NCAND][256];
static void nm(int c,char*buf){ sprintf(buf,"(%s,%d)",op_name_for(c/NIMM),(int)(signed char)(c%NIMM-128)); }
int main(void){
    unsigned char*mem=mk_buf();
    for(int c=0;c<NCAND;c++) for(int x=0;x<256;x++) full_out[c][x]=run_candidate(mem,c/NIMM,(signed char)(c%NIMM-128),x);
    int tgt = 4*NIMM + (15+128);   /* (XOR,15) */
    { int ok=1; for(int x=0;x<256;x++) if(full_out[tgt][x]!=target_xor15(x)) ok=0;
      printf("sanity: candidate (XOR,15) reproduces x^15 on all 256 inputs: %s\n\n", ok?"yes":"NO"); }
    int tg_total=0,tw_test=0,tw_full=0;
    printf("PART 1 (per split):\n");
    for(int s=0;s<15;s++){
        int dom[256]; for(int i=0;i<256;i++)dom[i]=i;
        srand(9000+s); for(int i=255;i>0;i--){int j=rand()%(i+1);int t=dom[i];dom[i]=dom[j];dom[j]=t;}
        int*tr=dom,*te=dom+16; static int used[NCAND]; memset(used,0,sizeof(used));
        int groups=0,twt=0,twf=0;
        for(int c=0;c<NCAND;c++){ if(used[c])continue; int g[NCAND],gn=0; g[gn++]=c; used[c]=1;
            for(int d=c+1;d<NCAND;d++){ if(used[d])continue; int same=1;
                for(int t=0;t<16;t++) if(full_out[c][tr[t]]!=full_out[d][tr[t]]){same=0;break;}
                if(same){g[gn++]=d;used[d]=1;} }
            if(gn>1){ groups++; int dt=0,df=0;
                for(int i=1;i<gn;i++){ for(int t=0;t<64;t++) if(full_out[g[0]][te[t]]!=full_out[g[i]][te[t]]){dt=1;break;}
                    if(memcmp(full_out[g[0]],full_out[g[i]],sizeof(int)*256)!=0) df=1; }
                twt+=dt; twf+=df; } }
        tg_total+=groups; tw_test+=twt; tw_full+=twf;
        printf("  split %2d: train-coincident groups=%d  diverging on test-64=%d  diverging anywhere on 0..255=%d\n",s,groups,twt,twf); }
    printf("TOTAL over 15 splits: groups=%d  twins(test-64)=%d  twins(anywhere)=%d\n\n",tg_total,tw_test,tw_full);

    printf("PART 2 (full-domain function identity over all 1280 candidates):\n");
    static int used[NCAND]; memset(used,0,sizeof(used)); static int hist[NCAND+1]; memset(hist,0,sizeof(hist)); int add_sub_pairs=0, tgt_group=0;
    for(int c=0;c<NCAND;c++){ if(used[c])continue; int g[NCAND],gn=0; g[gn++]=c; used[c]=1;
        for(int d=c+1;d<NCAND;d++){ if(used[d])continue; if(!memcmp(full_out[c],full_out[d],sizeof(int)*256)){g[gn++]=d;used[d]=1;} }
        hist[gn]++;
        for(int i=0;i<gn;i++) if(g[i]==tgt) tgt_group=gn;
        if(gn==2){ int a=g[0],b=g[1]; int oa=a/NIMM,ob=b/NIMM; int ia=(signed char)(a%NIMM-128), ib=(signed char)(b%NIMM-128);
            if(oa==0&&ob==3&&ia==-ib) add_sub_pairs++; }
        if(gn>2){ char buf[64]; printf("  group of %d:",gn); for(int i=0;i<gn;i++){nm(g[i],buf);printf(" %s",buf);} printf("\n"); } }
    for(int i=1;i<NCAND+1;i++) if(hist[i]) printf("  size %d: %d groups (%d candidates)\n",i,hist[i],i*hist[i]);
    printf("  size-2 groups that are exactly {ADD k, SUB -k}: %d\n",add_sub_pairs);
    printf("  group size containing the target (XOR,15): %d  (1 = unique function in the space)\n",tgt_group);
    return 0; }
