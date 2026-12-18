# Development

The checked-in content, sprites and maps are the runtime source. All tools here run outside the game. From the repository root, run `python3 dev/pack.py` to zip the current files. The packer omits the build tools and macOS metadata.

For a full rebuild, install Python 3, Node.js with npm, and a JDK 17 or newer. Download the server and desktop JARs from the [official Mindustry v160.8 release](https://github.com/Anuken/Mindustry/releases/tag/v160.8). These commands assume the JARs are in a sibling tools directory.

```sh
npm ci --prefix dev
python3 dev/content.py
node dev/art.cjs
python3 dev/test.py ../tools/server-release.jar --maps
python3 dev/test.py ../tools/Mindustry.jar --client
```

- Edit the campaign definitions in `content.py`. This rewrites JSON and the map writer's sector table. Remove obsolete files explicitly when retiring content.
- Edit sprites in `art.cjs`. The drawing grid spans 100 local coordinates across each asset and outputs 32 pixels per building tile.
- Edit map geometry, enemy placements and wave schedules in `Terrain.java`. The maps option builds a temporary package without sector references, writes maps through the game, packages the complete mod, then runs the headless suite. The engine records save timestamps in MSAV files, so rebuilding maps changes their hashes.
- Run `python3 dev/test.py ../tools/server-release.jar` for headless tests on the existing archive. The route check uses flood fill over passable terrain. The progression check models material availability and research gates, without estimating how long a player needs to stockpile each cost. Machine tests inject power and feedstocks. The freight test supplies a mock source save slot and uses the game's launches, export statistics and landing queue.
- The client check needs a working desktop graphics session. It runs in a separate game profile, loads the planet and sprites, starts and saves First Light, opens the tech tree and planet view, and writes three diagnostic screenshots under `.build`. It does not emulate iOS.

The game's map names use the mod prefix. Keep tech tree parent references fully qualified to avoid collisions with built-in content such as the Mass Driver.
