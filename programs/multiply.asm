; Multiply 6 x 7 by repeated addition
        LDI   R0, 6
        LDI   R1, 7        ; how many times to add
        LDI   R2, 0        ; result
loop:   JZ    R1, done
        ADD   R2, R2, R0
        ADDI  R1, -1
        JMP   loop
done:   STORE R2, 101
        HALT