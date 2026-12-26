# Technical findings
Written anew on 2026-12-25 (the feasibility study's own NOTES.md was missing). **[proved]** = checked in the data or the running game, **[likely]**, **[open]**.

## Running it
- DOSBox-X runs the game from a folder with all files of the 5 disks (work/ja, work/en): `pmd.com /m8 /e2 /v0 /k`, then `main.exe /h` (/h = hard disk). No ROMs needed [proved].
- tools/emu.py: hidden desktop, no sound, several runs at once. Pointer and buttons go through the game's variables (data segment 0:8E60): 04B2 / 04B4 pointer x, y,
  04B8 / 04B9 last mouse counter, 0659 left button (Space, Enter), 065B right (Esc). Number pad / arrows move the pointer 8 dots.
- The pointer's active point is about 15 dots below the position emu.py prints. Title menu lines: x 40, y 58 / 74 / 90 / 106.
- Start: click skips the title picture (about 12 s after start), then the menu.
- Battle: fighters at x 568, y 40 / 112 / 184 / 256 / 328 (Ken, Joe, Jun, Jinpei, Ryu); P normal attack (460,28), I items (460,62), S specials (460,94), right click = back;
  enemies (112,34) (210,34) (112,84) (210,84); special 4 = Tornado Fighter (240,92), hits everybody. Every message waits for a click.

## Scripts (SC_*.DAT, PASS000.DAT): format in the header of tools/script.py [proved]
- 100 scenes. SC_000 title picture, SC_001 title menu, SC_110-166 chapter 1, SC_210-295 chapter 2, SC_300 game over [likely]. Command 11 1 n = load SC_n.
- Command 12 3 n = battle n: 17 of them, SC_117 130 132 152 161 162 163 234 254 243 256 261 263 263 290 293 294 (n = 0-16; 254 is 8, 243 is 9). Flag 4B0 = lost.
- Commands 15 / 17 n: save / load slot n. A save holds the speakers' names and menu lines as they were.

## English letters (tools/english.asm, number.asm) [proved in the running game]
- Every text is a row of 16-bit cells, drawn by one routine (0:2BAF). A cell with bit 15 set now holds two half-width letters. The original's second, unused drawing
  routine (0:2C4F) gave the room. All changed places are free of addresses that the loader changes (exe.py checks).
- Room: speech 18 cells x 4 lines (36 letters), speaker 20 letters, menu line 20, character and weapon names 20 (10 cells), battle message 15 cells x 3 lines (30 letters).
- Letters appear two at a time, so English runs at the speed of the Japanese.
- On DOSBox-X the half-width letters are read from row 29h of the letter table; Neko Project 21/W shows them too [seen].

## Other text files
- CHR.DAT: 128 records of 112 bytes: name (10 cells), then hit points, special points, abilities. WEPON.DAT: 128 records of 64 bytes, name (10 cells) first.
- BTLMES.DAT: 127 lines of Shift-JIS, ended by 0D 0A; plain letters are used in pairs in our build. Messages are put together: name + line 0 (attack), name + line 1 + number + line 2
  (damage), name + 5 (beaten). A name of odd length is followed by one space more. The damage line must stay within 30 letters or it splits a word.
- Pictures (.APR): tools/apr.py. "Yes / No", P / I / S, HP / SP and HIDE ENEMY are English already.

## text/english.tsv
- Lines "PLACE <tab> English", PLACE = file:position as in work/script.tsv (SC_110:143, CHR:0, WEPON:5, BTLMES:5); counts for the same Japanese everywhere, "!" = only in that file.
  tools/todo.py [PREFIX ...] lists what is still Japanese. Name + battle message together have 30 letters: names in CHR.DAT at most 18; build.py checks it.

## Text box and choices
- Commands 38 = wait for a click, 39 = empty the box, 3A = both, 3B = new line (0:3457, 0:3535, 0:3519) [read in the program; 38 / 39 likely]. A full box (after line 4) waits for a click and
  empties itself, so nothing is ever cut off. After a Yes / No question the box is not emptied: the next speech starts below it [seen in SC_160].
- Portraits as buttons: (384,80) (462,80) (542,80) (384,175) (462,175); YES / NO emblem at (512,330) = one of the two answers [seen working].

## A mistake in the original's battle lines [proved in the Japanese game: SC_132, SC_161]
- CHR.DAT, the last two numbers of records 0-8 (bytes 108 and 110): message said when entering / when knocked out. They are 71-79 and 81-89, but the texts are BTLMES 70-78 and 80-88:
  Joe says Jun's line, Ryu "We're counting on you, Ryu", Onishi's knocked-out line is empty. Attack cries (WEPON.DAT) are right.
- Corrected on 2026-12-25 (OWN_LINES in build.py), seen in SC_132 and SC_161. Wrong name plates: tools/faces.py, SPEAKERS in build.py.

## Cut material [read in the scripts, tools/reach.py]
- No path leads to SC_272 (the cafe, Dr. Shiratori's murder) or PASS000; SC_272 has no portraits to click and stops there in the original too. SC_273 still tells of the murder.
  Also unreachable: a few lines in SC_144, 221, 236, 271, 283, 289, 290. All are translated anyway.
- YES = left half of the emblem (500,315), NO = right half (x 528 and more). Save menu lines like the title menu (x 40, y 58 + 16 per line). Saves: SAVE_00n.DAT.

## Pictures and messages (tools/pics.py, tools/exe.py)
- 16 pictures: BASE_003 title (drawn on the game's own clean BASE_002), CG_000 small logo, CG_012 chapter 1 title, CG_079 chapter 2 title (no script shows it: cut), BASE_201-210 credits, BASE_211 (c) line, ARAM disk messages.
- ARAM: the program copies the drive and disk numbers into the message (0:278B, 0:27AE); their places were moved for the English word order ("Please insert disk 2 in drive 1."). Both messages seen in runs.
- MESSAGES (MAIN.EXE) and INSTALL (INSTALL.EXE): in place, never longer than the Japanese. The /d test messages and pmd.com (music driver, not Family Soft's) stay Japanese.
- Where the game is in the script [read, used by bot.py]: ds:06EE = position in words, ds:19DE = far pointer to the script, ds:18A6 = faces of the six buttons (0 = empty, can't be chosen).

## Floppies (tools/floppies.py -> work/en_disks) and automatic play (tools/bot.py)
- The English files fit on the five floppies; they boot in DOSBox-X (`imgmount a disk1.img -t floppy`, b = disk2, `boot a:`) [proved].
- Disk 1 holds older versions of BTLMES.DAT and SC_117.DAT than disks 4 and 2; the installer ends up with the newer ones, and so do our floppies. With the OLD BTLMES.DAT (one more blank line) the heroes'
  battle lines are right: the mix-up came with the newer file, so our correction restores what was meant.
- "Freeze" in invisible runs (Japanese original too): the emulator falls asleep now and then, taking a picture wakes it (an empty window message does not). Cause inside the emulator unknown. Only seen on the hidden desktop; bot.py does it by itself.
- During a battle the script's memory is used for something else; afterwards the script is loaded again.
- tools/seen.py [FOLDER] counts what bot.py has photographed (PICS=name for another picture folder); give the folder the players ran, since positions move when texts change.
- Installer [run to its end in DOSBox-X]: the floppy drive must be the current drive and a later letter than A: (hard disk = A:, as on a PC-98 started from its hard disk).
- SC_273 from 408 on (Dr. Shiratori murdered) needs flag 23, which in chapter 2's second half only the cut scene SC_272 sets (3319): cut material too, cannot be reached. SC_271 loads SC_273 at 958; the
  load of SC_272 at 962 behind it is never carried out [read]. seen.py ignores flags and still counts such texts as reachable.
- Flags [read]: 1280 bytes at ds:0FA6; 08 = clear all (0:57CC), 09 n = set, 0A n = clear, 02 n a = jump if set, 03 n a = jump if not set. SC_270 starts with 08, so flag 23 from SC_243 does not last until SC_273.

## Stuck music at the turtle picture (2026-12-26): in the original too
- The user heard it in DOSBox-X (English and untouched Japanese) and in Neko Project 21/W (English). Recordings of both versions in DOSBox-X are alike: after New Game, SC_110, the music turns into one held tone (131 Hz) until the next tune starts. Not caused by the translation.
- Trigger, proved by test copies: the sound effect (script command 74, number 20, from EFC_000.EFC). Without it the music plays on; with it once, or with "effect off" (75) after it, the tone sticks.
- Inside the music driver PMD.COM: right after the effect starts, its counters stand still while it is not busy: the sound chip's timer signal no longer reaches it. WHY is not found. No difference with CPU speed 4000 / 20000 / 60000, sound board 26K or 86, bigger driver buffers.
- Test helpers (not in git): captures/rec5.py (records, judges the sound), captures/drv.py (driver's counters), captures/pmdasm.py.

## Neko Project 21/W
- tools/np21.py: invisible runs (from the Bubblegum Crisis project); tools/play_neko.py: copy to play by hand, floppies named .hdm. Emulator in captures/np21w (never in git).

## Saved games (SAVE_00n.DAT) [read, tested]
- 1309 words: 0-639 flags (bytes); 640 + 16 k name of speaker k; 1158-1163 places the faces lead to; 1164 + 16 k menu lines; 1260-1265 places the menu lines lead to; 1307 scene; 1308 place where the game goes on.
- So a save fits only the scripts it was made with: Japanese saves go on in the wrong place in the English version, and so may old English saves after texts change.
- The game comes with three used slots (SC_117, after the first battle). build.py (old_save) converts them: seen loading in English. SAVE_001 and SAVE_002 without .DAT are strays, left alone.

## Hard disk image ([HD] zip) [tested in Neko Project]
- .hdi, 4096 bytes of header, one DOS 6.20 partition, game in A:\GACCHA, same game files as the floppies, started by AUTOEXEC.BAT. tools/harddisk.py writes the 122 changed files into it.
- Neko Project 21/W takes the .hdi through HDD1FILE= in its .ini, not on the command line (np21.py X.hdi - does it).
