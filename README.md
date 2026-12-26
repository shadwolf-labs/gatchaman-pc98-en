# Science Ninja Team Gatchaman: Defeat Galactor! (PC-98) — English Translation

An English fan translation of *Kagaku Ninjatai Gatchaman: Taose! Galactor* (科学忍者隊ガッチャマン 倒せ!ギャラクター, Family Soft, 1994) for the
NEC PC-98, by **shadwolf-labs**. An adventure in two chapters with choices and turn-based battles: Ken, Joe, Jun, Jinpei and Ryu take on
Galactor's monster mecha, from the raid of the Turtle King to the fight for the UE Facility.

**Also known as:** Kagaku Ninja-Tai Gatchaman, Battle of the Planets, G-Force. **Platform:** NEC PC-98 (PC-9801 / PC-9821).

**Current version: 1.0** (26 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![The title screen](screenshots/title.png)
![The opening scene](screenshots/opening.png)

![Gatchaman faces Galactor](screenshots/team.png)
![Leader X](screenshots/leader_x.png)

![At Snack J](screenshots/snack_bar.png)
![A choice](screenshots/choice.png)

![A battle](screenshots/battle.png)
![A profile of Ryu](screenshots/file.png)

## Translated

- The whole story: both chapters, all choices and wrong turns, game over, ending and credits
- The battles: messages, battle cries, and all names of characters, enemies, weapons and items
- Menus, save and load, disk messages, and the installer
- The pictures with Japanese writing: title logo, chapter title, credits (with a credit line on the title screen)

Names follow the original Science Ninja Team series (Ken the Eagle, Joe the Condor, Jun the Swan, Jinpei the Swallow, Ryu the Owl,
Berg Katse, Leader X, Dr. Nambu, God Phoenix), not *Battle of the Planets* / *G-Force*.

## Also fixed

A few slips of the original are put right:

- In battle, the heroes said each other's entrance and knocked-out lines. Now everyone says their own.
- Some lines had the wrong speaker's name above them.
- In three scenes, one speaker's name was printed over another's.
- The saved games that come with the game were made to fit the English version.

## Patching

There are two versions of the game: five floppy disks, or one hard disk image. **The hard disk version is the easier one:** it starts by
itself and you never have to change disks. You need the patches for one version only.

| Your disk image | Patch |
|---|---|
| `Kagaku Ninjatai Gatchaman - Taose! Galactor.hdi` | `Gatchaman.Taose.Galactor.PC-98.Hard.Disk.English.1.0.xdelta` |
| `Kagaku Ninjatai Gatchaman - Taose! Galactor (Disk 1).hdm` | `Gatchaman.Taose.Galactor.PC-98.Disk.1.English.1.0.xdelta` |
| `Kagaku Ninjatai Gatchaman - Taose! Galactor (Disk 2).hdm` | `Gatchaman.Taose.Galactor.PC-98.Disk.2.English.1.0.xdelta` |
| `Kagaku Ninjatai Gatchaman - Taose! Galactor (Disk 3).hdm` | `Gatchaman.Taose.Galactor.PC-98.Disk.3.English.1.0.xdelta` |
| `Kagaku Ninjatai Gatchaman - Taose! Galactor (Disk 4).hdm` | `Gatchaman.Taose.Galactor.PC-98.Disk.4.English.1.0.xdelta` |
| `Kagaku Ninjatai Gatchaman - Taose! Galactor (Disk 5).hdm` | `Gatchaman.Taose.Galactor.PC-98.Disk.5.English.1.0.xdelta` |

Apply them with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another xdelta patcher, on copies of your images. Your
file names may differ; the checksums are what counts. The game writes its saves to disk 1 or the hard disk, so an image you have played on
will not match. Saves made with the Japanese version do not work in the English one.

Checksums before patching:

| Disk | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| 1 | 1,261,568 | 0BA4052A | 3f14241c17805684cb22291b8e4660b7 | 33af68303be89d4886cc26f80b07ed5ab8f6a94c |
| 2 | 1,261,568 | F65606CC | 0417fa64edf035435353c89f852e6c45 | 2951f8b06201595513fa1bf94cc52046afbf5496 |
| 3 | 1,261,568 | 135AAC82 | 81eccd75c6b699b79b3d2d668dc1fb5c | 7bd3ea51d0e89408037eb8a26622da910090f73d |
| 4 | 1,261,568 | 1F935430 | 2a112d2e4aafbbde8cb51f2fbb765b8f | 864f980e3f4ae9faa02b14c3102ecb1d5be99506 |
| 5 | 1,261,568 | 931C2684 | 57ab675c34a3f05e746ef61658f46536 | a1f2b65b144c15e78b952a7851b93c4754334a0c |
| Hard disk | 10,479,616 | DA4B45A9 | 850adb1d386d55b0a4817e42e4937314 | ab70d06e56deac5440da30f3b770c5e406c198db |

After patching (English 1.0):

| Disk | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| 1 | 1,261,568 | E3554456 | 6ce45b3ea44b1a659fe273818b289e8a | 70fcc915fe5ce3c1112e2743e0f4ed40cf6c4472 |
| 2 | 1,261,568 | 67A13971 | 023ef224ab24862be049fc6fc8b609b8 | eff3fb88af22e5fde34e542074ec5e66f932f847 |
| 3 | 1,261,568 | 6404CB71 | 19ac322043403832d2cb9d6516c5f1e4 | f791deb89e471ebf7cba595e84642f1870008e73 |
| 4 | 1,261,568 | 03C2D1D3 | 887c1522721120bd04e0445c59739a8e | 36b373b24e410a7a31efa5da12bce9797679c1c7 |
| 5 | 1,261,568 | D0A7B5E6 | 33ac462632e510e73512fbdb9a84d42e | 517b846910397f25f5f2ecc567979d8075970675 |
| Hard disk | 10,479,616 | E0E80F22 | 468df208736efc50e64b3970d37da958 | e34356b1d6570e554157ea203161528b9e40e37a |

## Playing

**Hard disk:** set the `.hdi` as the first hard disk and start the machine without floppies. **Floppies:** put disk 1 in drive 1 and disk 2
in drive 2. When the game asks for another disk ("Please insert disk 3 in drive 2."), change it and click.

The game is played with the mouse; the keyboard works too:

| Mouse | Keyboard | |
|---|---|---|
| Move | Arrow keys or number pad | moves the pointer |
| Left button | Space or Enter | next text, choose |
| Right button | Esc | back, in battle |

- **Click the portraits** on the right to talk to people. The story usually goes on when you have talked to everyone, sometimes more than once.
- **YES·NO:** when a question ends with "(Yes / No)", click the left half of the emblem for yes, the right half for no.
- **Battles:** choose who will fight on the right, then **P** (normal attack), **I** (items) or **S** (special attacks, which cost SP), then
  the enemy. HP is health.
- **Saving:** the game offers it at certain points in the story. There are three slots.

## Notes

- Tested in Neko Project 21/W and DOSBox-X.
- At the first picture of the story, a sound effect makes the music hang on one note until the next tune starts. The Japanese original
  does the same.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, Pillow, NumPy; Windows fonts for the
pictures). No game data is included in this repository. Put the two zips with the images (`[FD]` and `[HD]` at the end of their names) in
the project folder, then run `unpack.py`, `extract.py`, `build.py`, `floppies.py` and `harddisk.py` from `tools/`, each with
`python -X utf8`; the English images appear in `work/en_disks/`. The texts are in [`text/`](text/); [`NOTES.md`](NOTES.md) describes the
game's formats.

## Credits

Translation and tools by shadwolf-labs.

*Kagaku Ninjatai Gatchaman* © Tatsunoko Production, game by Family Soft 1994. This is an unofficial fan translation; it contains no game
data.
