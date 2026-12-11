; Sum of numbers 1..5
        LDI   R0, 5        ; counter
        LDI   R1, 0        ; running total
loop:   ADD   R1, R1, R0   ; total = total + counter
        ADDI  R0, -1       ; counter = counter - 1
        JNZ   R0, loop     ; repeat while counter != 0
        STORE R1, 100      ; save result to memory
        HALT 