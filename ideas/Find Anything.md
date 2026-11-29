---
tags: [index]
---
# Find Anything

The same map as `FIND_ANYTHING.md` at the top of the repo. Files outside the vault are shown as paths: open them from the repo folder.

## ...see where the project stands
- `13_Production/handover/handover_2026-11-02.md`: the newest hand-over: state, unfinished work, what waits on you
- [[Design Bible/13 Production/Progress Log|progress_log.md]]: everything done, newest first
- `2026-11-30.md`: today's note

## ...play or see the game
- `Tools/pc/update_and_verify.cmd`: double-click: pulls, checks, builds the game and takes screenshots
- `Game/`: the Unity project (open in Unity Hub)
- `Game/Assets/_Game/Scenes/`: the scenes
- `13_Production/screenshots/`: recent screenshots
- The built game appears in Game\Builds\Ring0\ after a build (not kept in git).

## ...read the story
- [[Design Bible/Canon|Canon.md]]: settled facts and spoilers (this file wins)
- [[Design Bible/02 Lore/Story|story.md]]: the main story
- [[Design Bible/02 Lore/Act1 Scene Scripts|act1_scene_scripts.md]]: act 1, scene by scene
- `07_Characters/`: characters and companions
- `02_Lore/`: all lore

## ...change a monster
- `Data/Monsters/species.json`: all 680 species: stats, habitats, looks
- `Data/Monsters/`: attacks, loot, rigs, motion, boss phases
- `08_Bestiary/`: bestiary lore and design rules
- `Tools/blender/aethwyrd_creatures/`: the Blender creature builder
- [[Design Bible/13 Production/Creature System|creature_system.md]]: how the creature builder works

## ...find a quest
- `Data/Quests/quests.json`: every quest
- `Data/Quests/story_flags.json`: story flags
- `11_Quests_Encounters/`: quest and encounter design

## ...find the world map
- `Tools/atlas/aethwyrd_atlas.html`: the world atlas: open it in a browser
- `10_World/maps/`: map images
- `Data/World/regions.json`: all regions
- [[Design Bible/10 World/Gazetteer|gazetteer.md]]: what is in each region
- `10_World/`: world design

## ...find music and art
- [[Design Bible/13 Production/Art Direction|art_direction.md]]: how the game looks
- [[Design Bible/13 Production/Audio Music Cue Sheet|audio_music_cue_sheet.md]]: music cues
- [[Design Bible/12 Systems/Audio And Immersion|audio_and_immersion.md]]: audio design
- `Data/Audio/`: music and sound data
- `Game/Assets/_Game/Art/`: art inside Unity
- `Art/`: Blender sources
- [[Design Bible/13 Production/Third Party Assets|third_party_assets.md]]: every outside asset and its licence

## ...change items, classes or skills
- `Data/Items/`: items, gear, recipes, shops
- `Data/Classes/`: classes and skills
- `04_Classes/`: class design
- `05_Skills_Magic/`: skills and magic
- `09_Equipment/`: equipment design

## ...find the game code
- `Game/Assets/_Game/Runtime/`: Unity game code
- `Code/Ascend.Core/`: game rules in plain C#
- `Game/Assets/_Game/Editor/`: Unity editor tools and menu items

## ...run the checks
- `package.json`: `npm run build` checks all data and runs the rules tests
- `Tools/validate/`: the data validator
- `Code/Ascend.Core.Tests/`: rules tests
- `Game/Assets/_Game/Tests/`: Unity PlayMode tests
- `Tools/pc/update_and_verify.cmd`: everything at once, including Unity

## ...find the build
- `Game/Assets/_Game/Editor/BuildPlayer.cs`: how the player build is made
- `Tools/pc/`: the build and verify scripts
- Output: Game\Builds\Ring0\ (made by the build; not kept in git).

## ...browse ideas in Obsidian
- [[Home]]: open the ideas folder as a vault; start at Home

## ...make 3D models or images
- `13_Production/model_requests/README.md`: ask for a 3D model
- `Tools/ai_images/README.md`: AI concept images
- `Tools/blender/`: Blender pipelines
- [[Design Bible/13 Production/Building System|building_system.md]]: buildings
- [[Design Bible/13 Production/Character System|character_system.md]]: human characters

## ...know the rules for working here
- `CLAUDE.md`: rules for Claude sessions and agents
- [[Design Bible/13 Production/Agent Team|agent_team.md]]: the agent team and who owns what
- [[Design Bible/README|README.md]]: the design bible index

