# NewtonRanger

Version 1.0.3. See [CHANGELOG.md](CHANGELOG.md) for what changed in each version.

A turn-based space patrol game for the MessagePad 2000/2100 (Newton OS 2.1). You command the patrol ship *Halcyon* in the Lantern Reach, 64 sectors of space, and must destroy every Skarn raider before time runs out.

It's in the same genre as HollyTrek, but it is an original game: its own setting, ships, crew, pictures and rules, and no code from HollyTrek or Super Star Trek.

![Upright and sideways, from the test simulator](screenshots.png)

## Installing

Install `NewtonRanger.pkg` like any other package, in Einstein or on the 2100. It appears in Extras as **Ranger**.

## Playing

Tap **New**, then choose a rank (Cadet to Legend) and a length (12, 20 or 32 days).

- **Fly:** tap a cell on the map to choose it, tap it again to go there.
- **Jump:** tap a sector on the chart to see the time and energy it takes, then tap it again or tap **Jump**. Higher **Speed** is quicker but costs far more energy, and 7 or 8 can damage the drive.
- **Beams:** hit the chosen Skarn, or share the energy among all of them if none is chosen. Beams weaken with distance and lose a quarter of their power through your own raised shields.
- **Torpedo:** choose a target first. A torpedo can drift on long shots, and one that hits a sun may set off a flare that burns everything beside it.
- **Shields:** raise or lower them, or move energy in and out. Jumps cost half as much again with shields up.
- **Dock:** next to an outpost. It refills everything, repairs go four times faster, and the Skarn can't hurt you there.
- **Rest:** passes time for repairs. The solar panels add 100 energy a day.
- **Drone:** scans every sector on the way to the chosen one, and those around it.
- **More...:** stealth, surveying and mining worlds, burning ore for energy, venting the core (once, risky), calling for a tow (costs 50 points), and your score so far.

| On the map | On the chart |
|---|---|
| Finned rocket: the *Halcyon*; a ring means shields are up | Thick frame: where you are |
| Four horns: Raider | Number: Skarn when last scanned |
| Thin dart: Lancer (also fires missiles) | Black square: outpost; framed when under attack |
| Eight points with an eye: Warlord | Circle: world |
| Crossed square: outpost | Gray: not scanned |
| Ringed ball: world. Flat oval: rift, which throws you to another sector | Black: destroyed by a nova |

Warlords attack outposts, may snare you during a jump, and try to escape when badly hurt. Destroying one gains you a day.

The game is saved at each jump and when you close it.

## Files

| File | What it is |
|---|---|
| `NewtonRanger.pkg` | The ready-to-install package |
| `NewtonRanger.f` | The whole program as one NTK text file, with Mac (CR) line endings |
| `NewtonRanger.ns` | The same source with Unix line endings |
| `icon/` | Extras icon: Mac resource file for NTK, plus PICT and PNG |
| `pkg/` | Script and compiler patch for building without NTK |
| `tests/` | A simulated Newton and a robot player (Python 3 with Pillow) |

After changing `NewtonRanger.ns`, make the NTK copy again:

    tr '\n' '\r' < NewtonRanger.ns > NewtonRanger.f

## Building with NTK 1.6.4

1. **File > New Project**, then **Project > Settings**: Application Name `Ranger`, Application Symbol `NewtonRanger:fstltna`, Platform `Newton 2.1`.
2. Add `NewtonRanger.f` to the project.
3. **File > New Layout**, draw one plain **clView**, save it as `NewtonRanger.lyt`, add it and mark it as the main layout. Keep `NewtonRanger.f` above it.
4. Give the clView an **afterScript** slot:

   ```
   foreach slot, val in kRgBase do thisView.(slot) := val;
   ```

5. For the icon, copy `icon/NewtonRanger Icons` with its `.rsrc` and `.finf` entries into the BasiliskII shared folder and add it to the project.
6. **Project > Build Package**.

## Building without NTK

Build [tntk](https://github.com/ekoeppen/tntk) with `pkg/newt0-fixes.patch` applied, exactly as in NewtonGammon's README, then:

    python3 pkg/build.py ../tntk/build/tntk ../tntk/examples/native

## What's been tested

`python3 tests/test_game.py` checks the rules in a simulated Newton, then has a robot captain play whole patrols at every rank, checking the game's state after each turn. With `-p` it runs the compiled package instead.

In Einstein, starting a patrol, jumping and destroying a raider with beams have been seen to work.

**Not tested yet:** a whole patrol in Einstein, a real Newton, and building in NTK.

## License

GPL v3, see `LICENSE`. (C) 2026 Marisa Giancarla
