; Logic, subtraction and memory test
        LDI   R0, 12       ; 1100
        LDI   R1, 10       ; 1010
        AND   R2, R0, R1   ; 1000 = 8
        OR    R3, R0, R1   ; 1110 = 14
        XOR   R4, R0, R1   ; 0110 = 6
        SUB   R5, R1, R0   ; 10 - 12 = -2 (0xFFFE)
        STORE R3, 102
        LOAD  R6, 102      ; R6 = 14
        HALT