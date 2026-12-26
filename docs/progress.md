# Progress

## 2026-12-25 Feasibility study
- Finished: see NOTES.md and milestone 0 in PLAN.md.
- Next: milestone 1.

## 2026-12-25 User decisions
- Names as on PlayStation (glossary filled from there); title logo to be redrawn in English.

## 2026-12-25 Milestones 1 and 2
- Finished: invisible runs (emu.py), start in any scene or battle (jump.py), blind fighter (fight.py). Seen in the original and our build: title menu, first scenes,
  save and load, battle 0 (SC_117) won, story goes on; battle 1 (SC_130) played nearly to its end in both.
- Finished: two half-width letters per cell everywhere (story, names, menus, weapon and item lists, battle messages), numbers in battle; builder and extractor for
  CHR.DAT, WEPON.DAT, BTLMES.DAT. Seen running. The first study's build squeezed untranslated Japanese; now it is drawn normally.
- Learned: NOTES.md had to be written anew (missing). Skipping SC_000 gives wrong colours, so jump.py goes through the title menu.
- Didn't work: emu.py waited for ever for a run that had ended (fixed).
- Next: the user approves the "proposed" names (milestone 3), then translate chapter 1.

## 2026-12-25 Milestone 3: names
- Finished: names checked online (GLOSSARY.md says where each was found). Changed: Blackbird -> Black Bird. Everything else stayed.
- 正木 and 鬼石 = Masaki and Onishi (the user, from the Gatchaman Wiki). Not found: English for the yo-yo and the boomerang knife. The fan wiki and TV Tropes pages refuse automated reading; only search excerpts of them were seen.
- Next: translate chapter 1 (SC_110-166).

## 2026-12-25 Chapter 1, first part
- Finished: SC_110-117 (opening to the first battle) and the title and save menus in text/english.tsv; 195 of chapter 1's 660 different texts. Samples of SC_110, 111, 114, 116
  and of the battle seen in the game. Texts are addressed by file:position, so no Japanese gets into git; build.py wraps lines and lists all texts that don't fit.
- Damage line "Galactor Soldier: 87 damage!" fits and reads well.
- Open: names of odd length are followed by two spaces ("Ken the Eagle  attacks!").
- Next: SC_120-166, then weapon names and battle cries.

## 2026-12-25 Chapter 1 complete, battle texts
- Finished: all of chapter 1 (SC_110-166), all character, weapon and battle texts. Seen in the game: samples of SC_120, 124, 130, 144, 146, 153, 154, 160, 163; portrait buttons, menu, Yes / No, quiz;
  battles SC_132, SC_161.
- Names from the English episode list: Renzilla, Kamisoral, Angler, Mechanika, Mecha Ball, Gallack X, Megazainer (GLOSSARY).
- Learned: the original's entrance / knocked-out lines are one message off (NOTES). SC_142:295 shows Ken's name in the original over a line in Jinpei's words: left as it is.
- Fixed: emu.py threw away steps sent while a run was starting.
- Open for the user: correct the 18 numbers or not. Next: chapter 2 (SC_210-295).

## 2026-12-25 Chapter 2, whole script in English
- Finished: all texts (1929 entries); left are 5 internal placeholders and one blank line. Battle lines (user's decision) and wrong name plates corrected.
- Seen in the game: parts of SC_210, 220, 224, 240, 260, 271, 280, 293; save, restart, load with the current build (slot 1, SC_133).
- Learned: SC_272 is cut material (NOTES).
- Next: pictures (title logo with credit, 16 pictures), then a full playthrough.

## 2026-12-25 Pictures, proofreading, automatic play (user away)
- Finished: all 16 pictures, start-up messages, installer (run to its end; installed files identical to work/en), English floppy images (boot; "Please insert disk 3 in drive 2." seen).
- Whole script read against the Japanese by two fresh readers: no serious error of meaning; about 15 lines improved, 11 missing closing quotes added, narrator's plate in SC_273 corrected.
- Boxes that spill over by a single word reworded.
- Automatic players (bot.py; strong heroes; first build of the evening): 1558 of 1723 reachable text boxes photographed, all battle scenes played, both endings reached.
- Learned: the "freeze" is the emulator falling asleep on the hidden desktop (NOTES).

## 2026-12-26
- Finished: the game runs in Neko Project 21/W, play copy with sound (work/play/Play en in Neko.bat). Automatic player f262 went on to SC_400 and back to the opening.
- Learned: the stuck tone at the turtle picture is in the original game too, set off by a sound effect (NOTES.md).
- Didn't work: other speeds, sound boards, driver buffers; the cause inside the driver is not found.
- Decided by the user: the stuck tone stays, as in the original.

## 2026-12-26 Release 1.0
- Finished: hard disk version, converted saves, release.py, README, screenshots. All six patches applied with xdelta3 and with Delta Patcher: identical to the English images. The patched hard disk image starts in
  Neko Project and was played by keys into SC_110. Both automatic players reached the ending and came back to the title.
- Learned: saves hold places in the script (NOTES.md).
- Next: reports go into a 1.1 when the user says so.
