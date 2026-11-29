# 10b — Brindlewick, the Frontier Town (Ring 1 hub)

> *"Every legend in Aldmere starts the same way: a wooden card, a bowl of stew at the Sleeping Griffon, and Mina saying 'Welcome to Brindlewick!' a little too loudly."*

**Region:** `reg_whisperwood` (town, with Millbrook; Canon §6 "Brindlewick's region", decided 2026-11-07). Aldmere City lies up the Reeve's Road. **Rank band of surroundings:** F–E. **Population:** ~600. **Prosperity at start:** Stage 2 · Stable (see Systems → Settlement Prosperity). **NPCs:** `Data/NPCs/npcs.json` (filter `settlement: "Brindlewick"`). **Quests:** `Data/Quests/quests.json` (Ring 1).

## 1. History in Brief
- **~300 SC:** a palisade fort built on a ley-line crossing to guard the road north into Whisperwood after the Gorrumvar war.
- **~520 SC:** the fort becomes a market town; the mill on the Brindle river makes it rich in flour, hence the name ("Brindle-wick," the river village).
- **~880 SC:** the Adventurers' Guild opens its frontier branch here. Brindlewick becomes *the* town where rookies register; the Guild calls it "the Cradle."
- **1019–1024 SC:** goblin raids grow organized, Vesper swells early, and more Veilborn wander out of Whisperwood than ever before.

## 2. Map & Districts
```
                    NORTH GATE ── road to Whisperwood (Hollowpine, the ruins, the White Stag)
                         │
   OLD WATCHTOWER ─── TEMPLE HILL ─────────── HOLLIS'S YARD
   (ruin, secret)     (Morrowyn & Solenne shrines,  (training posts,
                       Orphanage of the Small Lantern) dummies, broom)
                         │
   FORGE LANE ─────── GUILD SQUARE ──────────── MARKET ROW
   (Brannoc's forge,  (Guild hall "The Oaken Card",  (general store, herbalist,
    Torvald's bench)   notice board, ley-fountain)    baker, tailor, stalls)
                         │
   MILLRACE ───────── THE SLEEPING GRIFFON ──── EAST GATE ── road to Millbrook & Ashby
   (river, mill,      (inn, tavern, stables;         (Granny Mabel's farm 20 min east)
    fishing dock)      Whiskers lives here)
```
| District | Mood | Key places | Day / night |
|---|---|---|---|
| **Guild Square** | Busy, hopeful | The Oaken Card (guild hall), notice board, ley-fountain where rank cards are re-forged | Day: crowded with rookies. Night: lanterns, a few drunk veterans |
| **Market Row** | Warm, noisy | Gilda's General Goods, Fennick's Herbs, Hugo's Bakery, Ines's Needle & Thread | Closes at dusk; the baker starts at 4 a.m. |
| **The Sleeping Griffon** | Cozy | Inn rooms, tavern, stage, stables | The town's living room. Fights on payday |
| **Temple Hill** | Quiet, candlelit | Shrines of Morrowyn and Solenne, **Orphanage of the Small Lantern** (Brother Caspian) | The orphanage is "closed for prayer" every Blood Vesper |
| **Forge Lane** | Hot, loud | Brannoc's forge, Torvald's repair bench | Hammering until late |
| **Millrace** | Peaceful | The mill, fishing dock, washing stones | Fishing at dawn; frogs at night |
| **Hollis's Yard** | Sweaty | Training posts, sparring ring | Hollis trains at dawn, every day, no exceptions |
| **Old Watchtower** | Eerie | Ruined fort tower | **Secret:** a hidden cellar with Old Weave-tongue carvings (the first clue to the Forgotten Ninth) |

## 3. Daily Rhythm (90-minute day)
| Time | What happens |
|---|---|
| Dawn | Hollis trains; the baker sells first bread; fishermen at the dock |
| Morning | **Guild rush**: new contracts posted; rookies crowd the board |
| Noon | Market busiest; children play in Guild Square; Caspian brings the orphans to buy bread |
| Afternoon | Adventurers return; loot sold; Torvald grumbles over broken swords |
| Evening | The Sleeping Griffon fills; Rosie sings; rumors on the tavern board |
| Night | Gate guards double; undead walk on the road north; the Smiling Scarecrow changes fields in Millbrook |

## 4. People (highlights; full list in the data)
| NPC | Role | Hook |
|---|---|---|
| **Mina Feathersby** | Guild receptionist | Your first friend in town; replaced by Nocturne in Act III |
| **Rodrick "Old Bear" Hale** | Guild Master | Retired S-Rank bear-kin; may die in Act III–IV |
| **Lyra Brightwood** | Companion | Registers the same day you do |
| **Brother Caspian** | Orphanage | Gives you your first meal. The Red Prophet's host |
| **Marta Gruel** | Innkeeper, the Sleeping Griffon | Feeds every rookie on credit, remembers every debt |
| **Whiskers** | The inn cat | Vex in disguise; 400 years old |
| **Old Hollis** | Swordsman trainer | Teaches with a broom |
| **Sister Pell** | Cleric trainer | Cheerful nun who boxes on weekends |
| **Magistra Eolande Fairweather** | Mage trainer, librarian | Fired from the Academy for asking the wrong questions |
| **Brannoc Emberfist** | Artisan trainer, smith | Weeps at good steel |
| **Rosie Quill** | Bard trainer, singer | A spy for someone. Nobody knows who |
| **"Nobody"** | Rogue trainer | Voice behind the curtain; Mina's sister |
| **Brutus Kale** | Tavern bully (D-Rank) | Picks on your "F" card; the first Rank-Reveal event |
| **The Crimson Wolves** | Rival rookie party | Dax, Isolde and Pim: they steal your first bounty |

## 5. Ring 1 Content Map
| Quest | Type | Where | Teaches |
|---|---|---|---|
| *Status Granted* | Main | Whisperwood clearing → Brindlewick | Movement, first fight, meeting Lyra |
| *The Wooden Card* | Main | Guild Square | Registration, Status Window, guild board |
| *A Bowl of Stew* | Main | The Sleeping Griffon, Temple Hill | Meeting Caspian and the orphans (foreshadowing) |
| *Rabbit Season* | Subjugation | Meadows | Combat basics, rookie-killer rabbits |
| *Slime in the Well* | Odd job | Millbrook | Peaceful vs violent choices |
| *Mina's Lost Earring* | Odd job | Crow nest, Whisperwood edge | Climbing, exploration |
| *The Crying Mandrake* | Gathering | Whisperwood | Menace system: the mandrake's mother |
| *A Thousand Swings* | Class | Hollis's Yard | Swordsman class quest, parry tutorial |
| *The Tavern Brawl* | Hidden / event | The Sleeping Griffon | First Rank-Reveal moment |
| *Goblins in the Granary* | Defense | Millbrook granary | Pack AI, mercy choice with a goblin child |
| *Night of the Smiling Scarecrow* | Investigation | Millbrook fields at night | First horror quest |
| *The Mural of Nine Thrones* | Exploration | Whisperwood ruins | Mystery #1 |
| *The Crimson Wolves* | Rival | Whisperwood | Rival-party encounters |
| *The Goblin Chief of Hollowpine* | Trial (F→E) | Hollowpine camp | Rank trial, first boss, cult runes |

## 6. Secrets in Brindlewick
1. **Whiskers** follows you if you pet him 30 times (*The Cat Who Was a God*).
2. **The Old Watchtower cellar**: Old Weave-tongue carvings of nine thrones.
3. **Hollis's buried sword** under the third training post (after losing to his broom 10 times).
4. **The orphanage songs** are in Old Weave-tongue; once you can read it, they're hymns to the red moon.
5. **The first copper** you nailed to the guild wall is still there at the end of the game, with a note from Mina.

## 7. Town-life expansion options
The town's tavern and civic spaces should be expanded through scenes and state variants before adding new districts. See [[Design Bible/10 World/Anime Town Places And Taverns|Anime Town Places And Taverns]] for a detailed tavern floor plan, a dawn-to-night event rhythm, liberation-state cues and optional proposals for a Hall of Cards memorial, market canopy, clinic corner, washhouse and guild route map. These additions remain proposals pending the Canon lock.
