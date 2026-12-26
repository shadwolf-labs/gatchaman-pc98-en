# Gatchaman (PC-98) translation - project guide

Our own English translation of the PC-98 game *Kagaku Ninjatai Gatchaman: Taose! Galactor* (Family Soft, 1994, 5 disks): an adventure with
choices and simple battles. No English translation of it is known. Translation only, not a port.
Sister projects: ..\Harlock PC-98 (finished), ..\Bubblegum Crisis PC-98, ..\Macross PC-98\Macross Skull Leader Complete Pack. Read their CLAUDE.md
and docs/ for working method and the invisible DOSBox-X set-up (tools/emu.py there); never edit those folders. Their format tools don't apply: this game
has its own script format, also different from Family Soft's Macross games.

**Read NOTES.md first**, then docs/PLAN.md. The feasibility study (2026-12-25) solved script, picture and text formats, wrote the tools, and has English
running in the real game in DOSBox-X.

## The user
- Not a programmer. Plain English, explain any jargon. Short reports; say clearly what you need from them.
- Decisions: the options, what each means for the game, and a recommendation with reasons. One step at a time when they must do something.
- Never claim something works without proof (screenshots, test runs); say what is a guess.
- Ask before anything that can't be undone (deleting, pushing to GitHub, publishing).

## Ground rules
- This project lives entirely in this folder. Never modify, move or rename the two original zips; work on copies in work/.
- Never edit a script file by hand, only through tools/build.py, which recalculates every address and checks every jump.
- Names from docs/GLOSSARY.md: the original Gatchaman names, not Battle of the Planets / G-Force.
- Only translation-related program changes, valid on a real PC-98. "Translation by shadwolf-labs" on the title screen.
- Emulator automation stays invisible (hidden desktop, private emulator copy in captures/, never take focus).
- Git: user shadwolf-labs, 344594856+shadwolf-labs@users.noreply.github.com. Commit after each working step. Never commit game data or anything extracted
  from it (zips, images, work/, captures/, the full Japanese script).
- **v1.0 released on 2026-12-26 (the user's order): github.com/shadwolf-labs/gatchaman-pc98-en, branch main.** Further versions and releases only when the user says so. Release patches: tools/release.py (uses smallpatch.py from ..\_patch tool; read CLAUDE_section.md there).

## Every task
- At the end, update docs/progress.md (finished, learned, didn't work, next step). Working unattended: log decisions in docs/DECISIONS.md with how to reverse them.

## Tools (`python -X utf8 tools/X.py`, plain Python 3; apr.py also needs Pillow)
unpack.py (first! zip -> work/ja, disk images) · extract.py (texts -> work/script.tsv with speakers, unique.tsv) · build.py [file.tsv] (-> work/en, runs) ·
jump.py SCENE [en|ja] [battle] (test copy whose New Game starts in one scene or its battle) · play.py (copy to play by hand, work/play) · play_neko.py (the same for Neko Project) · np21.py (invisible runs in Neko Project) · emu.py (invisible runs, clicks, screenshots) · fight.py (plays a battle blindly) · contact.py (contact sheets) · disasm.py (reads MAIN.EXE; capstone) · apr.py out / in (pictures <-> PNG) · script.py (decompiler / compiler) · todo.py (texts still Japanese) · faces.py (portrait against name plate) · reach.py (scenes no path leads to) · pics.py (the 16 English pictures; build.py calls it; needs Pillow, numpy, Windows fonts) · floppies.py (English floppy images) · harddisk.py (English hard disk image) · release.py VERSION (patches, checksums) · bot.py (plays by itself, logs and pictures in captures/bot) · boxes.py (contact sheets of what it saw) · seen.py (what it has not seen) · exe.py + english.asm, number.asm (program changes; nasm) ·
dosbox-x.conf (settings that run the game) · game.py (paths)
