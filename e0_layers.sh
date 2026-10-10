#!/bin/sh
# E0  the same operation (x*2+1) at five representation layers
cd "$(mktemp -d)"
printf 'def f(x):\n    return x * 2 + 1\n' > src.py
printf 'int f(int x) {\n    return x * 2 + 1;\n}\n' > src.c
echo "--- python source ---"; cat src.py
echo "--- CPython bytecode ---"; python3 -c "import dis; exec(open('src.py').read()); dis.dis(f)"
echo "--- C source ---"; cat src.c
echo "--- x86-64 asm (gcc -O0) ---"; gcc -S -O0 -o - src.c 2>/dev/null | grep -A12 '^f:' | grep -v '^\s*\.cfi'
echo "--- raw machine code (objdump) ---"; gcc -c -O0 -o src.o src.c && objdump -d src.o --disassemble=f -M intel | grep -A12 '<f>:'
