; number(n): a damage number in a battle message, 0-99, as one double cell. Takes the place of the original at 3632-366D (which drew wide digits).
bits 16
cpu 186
org 3632h
        push bp
        mov bp, sp
        mov ax, [bp+6]
        cmp ax, 0
        jge plus
        xor ax, ax
plus:   cmp ax, 99
        jle ok
        mov ax, 99
ok:     mov bl, 10
        div bl                  ; al = tens, ah = ones
        xchg al, ah
        add al, '0'
        or ah, ah
        jz one
        add ah, 10h
one:    add ah, 0A0h            ; tens or a space, with the mark of a double cell
        push ax
        push cs
        call 36A2h              ; the game's "draw one cell of a battle message"
        pop cx
        pop bp
        retf
        times 366Eh - 3632h - ($ - $$) db 90h
