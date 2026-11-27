// Box.asm for K = 83:
// Starts at row 83, height = 20 rows (rows 83..102), width = 64 pixels (4 words per row).
// Draws black box while any key is pressed (KBD != 0); clears it when released (KBD == 0).

(LOOP)
    @KBD
    D=M
    @CLEAR
    D;JEQ         // If no key is pressed, clear box

    @color
    M=-1          // Black (-1 = all 16 bits 1)
    @DRAW
    0;JMP

(CLEAR)
    @color
    M=0           // Clear / white (0 = all 16 bits 0)

(DRAW)
    @83
    D=A
    @row
    M=D           // row = 83

(ROW_LOOP)
    @row
    D=M
    @103
    D=D-A         // D = row - 103
    @LOOP
    D;JGE         // If row >= 103 (done rows 83..102), go back to LOOP

    // Compute addr = SCREEN + 32 * row (shift row left 5 times)
    @row
    D=M
    @addr
    M=D
    @shiftCount
    M=0

(SHIFT_LEFT_5)
    @shiftCount
    D=M
    @5
    D=D-A
    @SHIFT_DONE
    D;JGE

    @addr
    D=M
    M=D+M
    @shiftCount
    M=M+1
    @SHIFT_LEFT_5
    0;JMP

(SHIFT_DONE)
    @SCREEN
    D=A
    @addr
    M=D+M         // addr = SCREEN + 32 * row

    // Draw 4 words (= 64 pixels) from left edge of this row
    @color
    D=M
    @addr
    A=M
    M=D           // Word 0 (pixels 0..15)

    @addr
    M=M+1
    @color
    D=M
    @addr
    A=M
    M=D           // Word 1 (pixels 16..31)

    @addr
    M=M+1
    @color
    D=M
    @addr
    A=M
    M=D           // Word 2 (pixels 32..47)

    @addr
    M=M+1
    @color
    D=M
    @addr
    A=M
    M=D           // Word 3 (pixels 48..63)

    // Next row
    @row
    M=M+1
    @ROW_LOOP
    0;JMP