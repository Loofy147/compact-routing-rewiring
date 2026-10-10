/* E1  Level A: editing ONE byte of executing machine code changes behaviour */
#include "common.h"
int main(void){
    unsigned char *m = mk_buf(); func_t f = (func_t)m;
    printf("[state 0] f(10) = %d   (add eax,1)\n", f(10));
    m[4] = 0x0a; printf("[state 1] f(10) = %d   (add eax,10)  after editing the imm8 byte\n", f(10));
    m[3] = 0xe8; printf("[state 2] f(10) = %d   (sub eax,10)  after editing the ModRM.reg field (000->101)\n", f(10));
    return 0;
}
