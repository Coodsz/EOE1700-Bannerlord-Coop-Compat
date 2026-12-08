# Empires of Europe 1700 - Bannerlord Co-op compatibility

Makes **Empires of Europe 1700** (v1.4.7.1) playable with **Bannerlord Co-op** (v0.1.7) on Co-op's dedicated server,
and makes the mod's field artillery work in Co-op battles.

Tested with: Bannerlord 1.4.8, Harmony v2.4.2.248, Bannerlord Co-op v0.1.7, Empires of Europe 1700 v1.4.7.1.

| Part | Folder | Runs on | Version |
| --- | --- | --- | --- |
| Client module `DedicatedServer.EOE1700CoopClient` | `client/` | every player's game | v1.13.38 |
| Server module `DedicatedServer.EOE1700Compat` | `server/` | Co-op dedicated server | v0.5.6 |
| Co-op data fix `coop_minor_factions.xml` | `coop/` | players + server | - |

## What it does

### Server (`DedicatedServer.EOE1700Compat`)
- Loads the Europe1700 world map on the dedicated server. The full map scene cannot load there (it references ~12k
  meshes/prefabs the server has no assets for), so the module ships a stripped server-only `Main_map`
  (generated with `tools/make_server_map.py`, see below).
- Removes workshop production lines that consume materials and produce nothing in Europe1700
  (shields that are not merchandise) - `eoe_coop_workshops.xslt`.
- **Battle scene choice:** Co-op picks the battle scene from the map patch's `MapIndices`, and when there are none it
  effectively picks at random (Europe1700 marks all terrain as "Plain"). The module scores the candidate scenes against
  the terrain around the battle (25 navmesh faces sampled: forest, relief, water, base terrain) using
  `ModuleData/eoe_scene_profiles.txt` and the forest values measured by the client
  (`Documents\Mount and Blade II Bannerlord\EOE1700_scene_forest.txt`). Logged as `battle scene: ...`.

### Client (`DedicatedServer.EOE1700CoopClient`)
- **Cannon sync** (`EOE1700CoopClient.CannonSync.dll`): the cannons of the mod's BattleArtilleryReworked
  (`Ballista69` field cannons) are shown at the same place on both players' screens, shots are sent to the other
  player, extra damage is applied only on the PC that fired. Works in field battles and sieges
  (Co-op's own siege engines are left alone).
- **Ballistics measured in game** (3 battles, 101 shots): effective launch speed = 1.24 x ShootingSpeed, effective drag
  = game value + 0.00095. Aim uses a cached numeric solver; cannons skip targets beyond reach or behind trees/hills,
  retarget to enemies within 100 m. Ball drag lowered to 0.001 (reach ~600 m instead of ~390 m).
- Round shot grazes and bounces through the line (hit chance 60% -> 25% along the path, max 6 men), 3 m blast,
  Gaussian side scatter.
- **Canister** under ~100 m: cone damage plus a visual of 41 pellets with smoke trails replacing the ball.
- Minimum 12 s between shots, holds fire while friendlies stand in front of the muzzle, traverse limited to 90 degrees
  so neighbouring guns cannot hit each other.
  Targets outside the traverse are never picked or fired at (the engine clamps the aim to the traverse limit and
  would otherwise fire along it into empty ground).
- Player vs player: the other player's troops only appear after his deployment is committed, so the mod's
  "face the enemy" placement had no enemy to face; guns now face his cannons (or his side's spawn path) until then.
- **Cannons per lord:** every lord in an army deploys guns from his own gunners (gunners/4, max 4 per lord,
  max 12 per side); AI armies deploy automatically.
- Ottoman gunners (`artillery_ottoman_*`) are the best gunners (less scatter, every 3rd shot exact, +30% damage,
  +40% reload speed).
- Grenade fixes (explosion effect/sound, missing `cla_act_reload_bomb` action type, stack 2 -> 8), optional battle
  music / Turkish order voice hooks for the separate *1700 Sound Overhaul - CO-OP UYUMLU* module.
- Measures how wooded each battle scene is (ray probe) and reports it to the server's scene choice.

All values are in `client/Module/DedicatedServer.EOE1700CoopClient/ModuleData/ayarlar.txt` ("ayarlar" = settings).
The setting names are Turkish, every line has an English comment. Both players must use the same values.

## Repository layout

| Path | Contents |
| --- | --- |
| `client/src`, `client/*.csproj` | client module source |
| `client/Module/DedicatedServer.EOE1700CoopClient` | ready-to-copy client module (built DLLs v1.13.38 included) |
| `server/src`, `server/*.csproj` | server module source |
| `server/Module/DedicatedServer.EOE1700Compat` | ready-to-copy server module (built DLL v0.5.6 and the server-only `SceneObj/Main_map` included) |
| `server/Europe1700` | the server copy's changed Europe1700 files: `SubModule.xml`, `ModuleData/project.mbproj`, `ModuleData/items/items_guns.xml`, `bin/Win64_Shipping_Server/` |
| `coop/coop_minor_factions.xml` | Co-op data fix |
| `tools/` | scripts that rebuild the server map and the Europe1700 server changes from your own Europe1700 copy |
| `docs/` | install guides for players and the server host |

Files from Empires of Europe 1700 (the server DLLs, the changed XML files and the server map derived from its world map)
are included only so the server can be set up; they belong to the Empires of Europe 1700 team.
*1700 Sound Overhaul* and the Turkish translation module are optional extras and are not included.

### Changes to the server copy of Europe1700 (verified against v1.4.7.1)
- `SubModule.xml`: BattleArtilleryReworked tagged `DedicatedServerType=none` (battles run on the clients);
  ClansResourceAdder and Customizable Clan Tier: `DedicatedServerType=none` removed (campaign logic, must run on the server).
- `ModuleData/project.mbproj`: `action_sets.xml` and `collision_infos.xml` entries removed.
- `ModuleData/items/items_guns.xml`: `bs_throwing_bomb` stack_amount 2 -> 8 (same as the client's `eoe_coop_items.xslt`).
- `bin/Win64_Shipping_Server/`: Bannerlord.EOEPatches, BattleArtilleryReworked, ClansResourceAdder, CustomizableClanTier,
  Europe1700, RF_BattleAI DLLs and `conf_clans_resource_adder.xml`, copied unchanged from `bin/Win64_Shipping_Client`.
- The `Prefabs` folder is renamed to `_Prefabs_disabled_on_server` (missing models crash the server).
- Server `Main_map`: Europe1700's `Main_map` with `<entities>` emptied and `<terrain>` removed (line endings LF);
  `navmesh.bin` and `atmosphere.xml` unchanged.

`tools/patch_europe1700_server.py` and `tools/make_server_map.py` produce byte-identical files from Europe1700 v1.4.7.1;
use them if a new Europe1700 version comes out.

## Installation

Players: `docs/INSTALL.txt` (the folder to copy is `client/Module/DedicatedServer.EOE1700CoopClient`). Server host: `docs/SERVER_INSTALL.txt`.
Step 3 of the server guide (the files from `into_engine_Modules`) maps to this repository as follows
(`SM` = `<Co-op>\DedicatedServer\engine\Modules`):
1. Copy `server/Module/DedicatedServer.EOE1700Compat` to `SM\`.
2. Copy the whole Europe1700 folder from the Workshop to `SM\Europe1700`, then copy the contents of `server/Europe1700`
   over it and rename `SM\Europe1700\Prefabs` to `_Prefabs_disabled_on_server`.
3. Copy `coop/coop_minor_factions.xml` to `<Co-op>\ModuleData\` (players) and `SM\Coop\ModuleData\` (server).

## Building

.NET SDK 6+ on Windows; the projects reference the game's and Co-op's own assemblies (not included).

```
cd client
dotnet build EOE1700CoopClient.CannonSync.csproj -c Release -p:GameDir="C:\Program Files (x86)\Steam\steamapps\common\Mount & Blade II Bannerlord" -p:CoopDir="C:\Program Files (x86)\Steam\steamapps\workshop\content\261550\3770450698"
cd ..\server
dotnet build EOE1700Compat.csproj -c Release -p:CoopDir="C:\Program Files (x86)\Steam\steamapps\workshop\content\261550\3770450698"
```
Outputs: `DedicatedServer.EOE1700CoopClient.dll` + `EOE1700CoopClient.CannonSync.dll`
-> `Modules\DedicatedServer.EOE1700CoopClient\bin\Win64_Shipping_Client\`;
`DedicatedServer.EOE1700Compat.dll` -> `...\DedicatedServer.EOE1700Compat\bin\Win64_Shipping_Server\`.
The client targets netstandard2.0 (game client), the server netstandard2.1 (dedicated server).

## Known limits
- The scene choice can only pick from scenes the mod ships; the forest calibration (measured value / 0.25) is still
  being verified.
- The cannon sync needs the same client version and the same `ayarlar.txt` values on both players.
- One on-screen line is Turkish: `Savas haritasi: <scene> (agac/engel olcumu %N)` = battle map + tree/obstacle measurement.

## Credits
- Empires of Europe 1700 team (the mod, including BattleArtilleryReworked)
- Bannerlord Co-op team
- Bannerlord.Harmony
