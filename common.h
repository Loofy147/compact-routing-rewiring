/* shared harness: a 6-byte x86-64 function  mov eax,edi ; <op> eax,imm8 ; ret
   living in writable+executable memory. The op is selected by ModRM.reg (byte 3),
   the operand by imm8 (byte 4). Only ops that READ operands and never READ flags are used:
   ADD OR AND SUB XOR.  (ADC/SBB read CF = hidden input; CMP never writes EAX.) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <sys/mman.h>
typedef int (*func_t)(int);
static const int op_reg[5] = {0,1,4,5,6};
static inline const char* op_name_for(int i){
    static const char* names[5] = {"ADD","OR","AND","SUB","XOR"};
    return names[i];
}
#define NOPS 5
#define NIMM 256
#define NCAND (NOPS*NIMM)
static unsigned char *mk_buf(void){
    unsigned char code[] = {0x89,0xf8,0x83,0xc0,0x01,0xc3};
    void *m = mmap(NULL,sizeof(code),PROT_READ|PROT_WRITE|PROT_EXEC,MAP_PRIVATE|MAP_ANONYMOUS,-1,0);
    if(m==MAP_FAILED){ perror("mmap(PROT_EXEC) failed - W^X-hardened system?"); exit(1); }
    memcpy(m,code,sizeof(code)); return (unsigned char*)m;
}
static inline int run_candidate(unsigned char *mem,int op_idx,signed char imm,int x){
    mem[3] = 0xC0 | (op_reg[op_idx]<<3); mem[4] = (unsigned char)imm;
    return ((func_t)mem)(x);
}
static inline int target_xor15(int x){ return x ^ 0x0F; }
