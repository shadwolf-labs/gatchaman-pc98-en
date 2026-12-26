; Our text code for MAIN.EXE. Addresses = positions inside the program. Assembled to english.bin by exe.py (nasm); see NOTES, "English letters".
; A text is a row of 16-bit words, each a cell 16 dots wide. New: a word with bit 15 set holds TWO half-width letters: (first | 80h) << 8 | second.
; Everything that draws text calls "letter", so speech, names, menus, item lists and battle messages all understand it. Japanese works as before.
bits 16
cpu 186
org 2BAFh
; ---- letter(position in video memory, word, colour): takes the place of the original at 2BAF and of an unused second version at 2C4F-2CF6
letter: push bp
        mov bp, sp
        push di
        push si
        pushf
        push es
        mov al, 0Bh             ; letter memory: dot access on (as the original)
        out 68h, al
        mov di, [bp+6]
        mov cx, 16
        xor dx, dx              ; dl = row
row:    mov ax, [bp+8]
        test ah, 80h
        jz whole
        and ah, 7Fh
        push ax
        mov al, ah
        call half
        mov bl, al
        pop ax
        call half
        mov ah, al
        mov al, bl
        jmp short draw
whole:  sub ax, 2000h           ; exactly the original's way of reading a Japanese letter
        out 0A1h, al
        xchg al, ah
        out 0A3h, al
        mov al, dl
        out 0A5h, al
        in al, 0A9h
        mov ah, al
        mov al, dl
        or al, 20h
        out 0A5h, al
        in al, 0A9h
draw:   mov si, [bp+10]
        mov bx, 0A800h          ; the four colour planes: A800, B000, B800, E000
plane:  mov es, bx
        shr si, 1
        jc set
        not ax
        and es:[di], ax
        not ax
        jmp short next
set:    or es:[di], ax
next:   add bh, 8
        cmp bh, 0C0h
        jb plane
        ja last
        mov bh, 0E0h
        jmp short plane
last:   add di, 80
        inc dx
        loop row
        mov al, 0Ah
        out 68h, al
        pop es
        popf
        pop si
        pop di
        pop bp
        retf
half:   cmp al, 20h             ; al = letter -> al = its 8 dots in row dl
        je blank
        out 0A1h, al
        mov al, 9               ; row 29h of the letter table: half-width letters
        out 0A3h, al
        mov al, dl
        or al, 20h
        out 0A5h, al
        in al, 0A9h
        ret
blank:  xor al, al
        ret
; ---- convert(two bytes of BTLMES.DAT) -> word: Shift-JIS as in the original; two plain letters -> our double cell
convert: push bp
        mov bp, sp
        mov ax, [bp+6]
        pop bp
        xchg al, ah
        or ah, ah
        js sjis
        or ah, 80h
        retf
sjis:   add ah, ah
        sub al, 1Fh
        js c1
        cmp al, 61h
        adc al, 0DEh
c1:     add ax, 1FA1h
        and ax, 7F7Fh
        retf
        times 2CF7h - 2BAFh - ($ - $$) db 90h
        jmp convert             ; 2CF7: the original's convert
