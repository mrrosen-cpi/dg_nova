;;; Echo Plus Program
;;;  Two Modes:
;;;   1. If switch 0 is ON, send the chacter from switches 8-15 every PERIOD seconds
;;;   2. If switch 0 is OFF, echo anything from TTI
;;;
;;;  C-style implementation:
;;;
;;;   irq_disable();
;;;   stack_init();
;;;   rtc_set_freq(FREQ);
;;;   rtc_start();
;;;   tti_start();
;;;
;;;   while (1) {
;;;     if (rtc_done()) {
;;;       rtc_start();
;;;       if (time) time--;
;;;     }
;;;
;;;     switch = read_switches();
;;;     if (switch & 0100000) {
;;;       if (time == 0) {
;;;         time = 0;
;;;         push(switch & 077);
;;;       }
;;;     } else {
;;;       if (tti_done()) {
;;;         push(read_tti());
;;;       }
;;;     }
;;;
;;;     if (!stack_empty()) {
;;;       if (!tto_busy()) {
;;;         write_tto(pop());
;;;       }
;;;     }
;;;   }
;;;

    .LOC 100
    ;; Initialization
ENTRY:
    NIOC    CPU                 ; Disable interrupts
    LDA     0, STACK            ; Initialize stack
    MTSP    0
    MTFP    0

    LDA     0, FREQ             ; Set RTC frequency
    DOAS    0, RTC
    SUB     2, 2                ; Initialize time to 0

    NIOS    TTI                 ; Start TTI

    ;; Main Loop
LOOP:
    SKPDN   RTC                 ; If RTC.DONE is set, skip the jump over RTC handling code
    JMP     READ_SWITCHES

    NIOS    RTC                 ; Restart RTC
    SUBZL   1, 1                ; Load 1 into AC1
    SUB#    1, 2, SNC           ; Test if time is zero
    SUB     1, 2                ; Decrement time

READ_SWITCHES:
    DIA     0, CPU              ; Read switches
    MOVL    0, 0, SNC           ; Move switch 0 to carry and test it
    JMP     READ_TTY

    SUB#    1, 2, SNC           ; Test if time is zero
    JMP     CHECK_STACK

    LDA     2, PERIOD           ; Load time period
    MOVR    0, 0                ; Shift back swiches and push
    PSHA    0
    JMP     CHECK_STACK

READ_TTY:
    SKPDN   TTI                 ; If TTI.DONE is set, skip the jump over TTY handling code
    JMP     CHECK_STACK

    DIAS    0, TTI              ; Read TTY and push
    PSHA    0
    JMP     CHECK_STACK

CHECK_STACK:
    MFSP    0                   ; Check if stack is empty
    MFFP    3
    SUB#    0, 3, SNR
    JMP     LOOP

    SKPDN   TTO                 ; If TTO.BUSY is set, skip the jump over TTO handling code
    JMP     LOOP

    POPA    0                   ; Pop from stack
    DIAS    0, TTO              ; Write to TTO
    JMP     LOOP

    ;; Variables
PERIOD:  20.                    ; 2 seconds
FREQ:    1                      ; 10 Hz
STACK:   JMP	ENTRY           ; Stack; jump used by program loader
