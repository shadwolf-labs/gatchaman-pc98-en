# Decisions made while working unattended
(date, what, why, how to reverse)
- 2026-12-25: DOSBox-X 2026.12.01 copied from the Macross project to captures/dosbox-x, nasm from Bubblegum Crisis to work/nasm. Reverse: delete those folders.
- 2026-12-25: created the local git repository (nothing pushed). Reverse: delete .git.
- 2026-12-25: NOTES.md was missing from the folder; written anew from the tools and tests. Reverse: put the original back if it turns up.
- 2026-12-25: English letters are stored two to a cell (tools/english.asm) instead of the first study's narrower columns. Reverse: exe.py and build.py of the first study are not in git; the three old patches were at 0:3406, 0:3437, 0:33C8.
- 2026-12-25: battle tests may make the heroes very strong, in the test copy only (jump.py ... battle).
- 2026-12-25: the heroes' entrance and knocked-out lines corrected (the user's decision). Reverse: OWN_LINES = False in tools/build.py.
- 2026-12-25: wrong name plates of the original corrected where portrait and words both belong to somebody else: SC_224 (Ryu shown as Ken), SC_260 / 261 (Jun and Jinpei swapped), one or two lines in SC_142, 220, 270, 289. Not touched, unclear: SC_281:158, SC_288:38. Reverse: empty SPEAKERS in tools/build.py and delete the five lines with "!" in text/english.tsv.

## 2026-12-25 Pictures (user away, "do the rest")
- Logo: large slanted G and "ATCHAMAN" in the original's orange-to-red with black shadow, "SCIENCE NINJA TEAM" black on white above it, "Translation by shadwolf-labs" bottom left. To change: title() in tools/pics.py; without it in ALL the original picture stays.
- Staff names: no source with readings found online; the usual reading of each name was taken (CREDITS in pics.py). Least certain: Shigeto Fujino, Tsutomu Okochi, Iwao Otsuka, Hiroshi Igarashi, Makiko Yamada.
- Installer translated too (INSTALL in exe.py): needed to put the game on a hard disk.
- Cut scene SC_272 and the unused chapter 2 title picture are translated but not put back into the game.

## 2026-12-25 Proofreading and testing (user away)
- SC_273: the text about Dr. Shiratori's murder now has the plate "Narrator" (the original says Dr. Shiratori). Reverse: the two SC_273 entries of SPEAKERS in build.py.
- Eleven closing quotation marks that the original forgot were added. Reverse: git show of the proofreading commit.
- "Bird, Go!!" everywhere with two exclamation marks (GLOSSARY).
- SC_140 (the user's decision): the original forgets to wait and empty the box after Ryu's line, so the next name was printed over his (the Japanese does the same). Repaired: 3B -> 3A, one byte. The same in SC_160 (after Ryu's first line in the quiz; there 38 -> 3A) and SC_163 (after Ken's "Leave him be."); seen before and after. The cut scene SC_272 has the slip five more times, left alone. Reverse: empty CLOSE in tools/build.py (and its check).

## 2026-12-26: the stuck tone at the turtle picture stays (user's decision)
- The original game does the same (NOTES.md). We leave the sound effect in SC_110 alone. To reverse: drop command 74 (number 20) at SC_110 122 and 134 through tools/build.py; a test copy without it kept its music.

## 2026-12-26 Release 1.0 (the user's order)
- Repository gatchaman-pc98-en, public, as recommended in PLAN.md. Six patches: five floppies ([FD] zip, main copies, not alts/) and the hard disk image ([HD] zip).
- The three saved games that come with the game are converted for the English scripts; otherwise they went on in the wrong place. Reverse: the SAVE_ line in build.py.
- README: the stuck note at the turtle picture is mentioned, because it is known and players will notice it.
