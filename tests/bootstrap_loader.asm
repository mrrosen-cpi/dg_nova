    ;; Bootstrap Loader from Instruction Reference Card
.LOC 7757
GET: SUBO    1, 1
GET1: SKPDN   TTI
    JMP     .-1
    DIAS    0, TTI
    ADDL    1, 1
    ADDL    1, 1
    ADD     0, 1, SNC
    JMP     GET1
    JMP     0, 3
    NIOS    TTI
    JSR     GET
    STA     1,.+2
    JSR     GET
