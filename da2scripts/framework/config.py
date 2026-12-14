"""
Global configuration settings for the AITOAD test framework.
"""

TIMEOUT_SECONDS = 5

ASM_SOURCE = "prog.asm"
ASM_OBJECT = "prog.o"

LIB_SOURCE = "IO32Linux.asm"
LIB_OBJECT = "IO32Linux.o"

EXECUTABLE = "prog"

NASM_ARGS = [
    "nasm",
    "-g",
    "-F", "dwarf",
    "-f", "elf"
]

LD_ARGS = [
    "ld",
    "-melf_i386"
]