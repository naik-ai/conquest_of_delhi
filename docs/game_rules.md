# Game Rules

Complete rules reference for Conquest of Delhi v2.0.

## Game Specifications

| Attribute | Value |
|-----------|-------|
| **Players** | 2-6 |
| **Duration** | 60-90 minutes |
| **Age** | 12+ |
| **Complexity** | Medium |

## Theme

You and your rivals take the roles of former generals of the Delhi Empire, each vying for the throne after the Emperor's sudden death. The game features major Indian cities arranged in concentric rings around Delhi. Your goal is to conquer territory, build armies, and claim victory through strategic warfare, economic management, and tactical bluffing.

## Board Structure

### Ring Layout

| Ring | Cities | Income | Description |
|------|--------|--------|-------------|
| **Ring 0** | 1 (Delhi) | 0 gold | Neutral center — cannot be attacked |
| **Ring 1** | 6 cities | 10 gold | Inner ring — highest income |
| **Ring 2** | 12 cities | 7 gold | Middle ring |
| **Ring 3** | 18 cities | 5 gold | Outer ring — starting positions |

**Total**: 37 cities

### Connection Pattern

- **Ring 0 (Delhi)**: Connects to all 6 Ring 1 cities
- **Ring 1**: Each city connects to 2 Ring 1 neighbors + Delhi + 2 nearest Ring 2 cities (5 connections)
- **Ring 2**: Each city connects to 2 Ring 2 neighbors + 2 Ring 1 cities + 2 Ring 3 cities (6 connections)
- **Ring 3**: Each city connects to 2 Ring 3 neighbors + 2 Ring 2 cities (4 connections)

### Terrain Types

Four terrain types distributed across all cities (Delhi has no terrain):

| Terrain | Color | Favored Units |
|---------|-------|---------------|
| **Plains** | Light Green | Artillery, Archers |
| **Forest** | Dark Green | Infantry |
| **Hills** | Brown | Infantry, Archers |
| **Desert** | Grey | Cavalry, Infantry, Archers |

## Game Setup

### Starting Resources (Per Player)

| Resource | Amount |
|----------|--------|
| Gold | 20 |
| Infantry | 5 |
| Archers | 5 |
| Cavalry | 5 |
| Artillery | 1 |
| Knights | 1 |
| Scout Tokens | 2 (non-replenishable) |
| Capital Token | 1 real + 14 decoys |

### Setup Procedure

1. **Determine player order**: Roll dice — highest goes first, then clockwise
2. **Choose starting cities**: In turn order, each player selects a Ring 3 city (must be different)
3. **Place starting units**: All units go in chosen starting city
4. **Assign terrain**: Randomly distribute terrain types to cities
5. **Assign dice numbers**: Each city in Rings 1-3 gets a number 1-6

## Turn Structure

Each turn has **3 mandatory phases in order**:

### Phase 1: Combat & Movement (Choose ONE)

You must choose exactly one of:

- **Attack cities** — unlimited attacks per turn, each army attacks once
- **Move armies** — one move per army per turn (distance 1, must be adjacent)
- **Scout action** — costs 1 scout token, reveals unit types at target city

### Phase 2: Gold Collection (Mandatory)

- Collect income from controlled cities
- Receive dice roll payouts
- Collect plunder from captured cities this turn
- Capital establishment bonus if applicable

### Phase 3: Army Purchase (Optional)

- Buy units using available gold (active gold or treasury)
- Place purchased units immediately in any controlled city
- No limit on purchases per turn (gold permitting)
- Knights require controlling 3 cities of the same terrain type

## Movement Rules

- **Adjacency required**: can only move to directly connected cities
- **Range limit**: 1 city per move
- **Must control origin**: can only move from cities you control
- **Cannot move through enemy**: blocked by enemy-controlled cities
- **Cannot move through neutral**: must claim first
- **One move per army per turn**: each army at a city gets one move
- **Can split before movement**: split army parts each get one move
- **No stack limits**: unlimited units per city

## Combat System

### Combat Resolution

1. **Reveal units**: both sides reveal all units in battle
2. **Calculate power**: sum base power + terrain bonuses for each side
3. **Unit cancellation**: same type units cancel 1-for-1
4. **Determine winner**: higher total power wins; ties go to defender
5. **Casualties**:
   - Loser loses ALL remaining units
   - Winner loses units equal to loser's remaining count
   - Winner chooses which of their units are lost

### Unit Stats

| Unit | Base Power | Cost | Terrain Bonuses |
|------|-----------|------|-----------------|
| **Dummy** | 0 | 0 | None |
| **Infantry** | 2 | 2 | Forest +4, Hills +4 |
| **Cavalry** | 2 | 3 | Desert +6, Hills -1 (penalty) |
| **Artillery** | 2 | 5 | Plains +8 attack, Plains +10 defense, Other terrain +2 defense |
| **Archers** | 2 | 2 | Plains +4, Desert +4 |
| **Knights** | 0 | 10 | +10 on ALL terrains (requires 3 same-terrain cities to purchase) |

### Special Combat Rules

- **Empty city**: automatic capture, no combat
- **All dummy vs all dummy**: defender wins, no casualties
- **Delhi**: cannot be attacked — permanently neutral
- **Capital required**: must have established capital to initiate battles
- **No retreat**: combat is mandatory once declared
- **Mutual destruction**: city stays with original controller

## City Claiming

| Ring | Claim Cost |
|------|-----------|
| Ring 3 | 10 gold |
| Ring 2 | 20 gold |
| Ring 1 | 30 gold |

- Cost must be paid after winning a battle to claim the city
- Also required when claiming neutral cities
- Accumulated gold at neutral cities is collected upon claiming

## Gold Economy

### Pre-Capital Economy (Early Game)

- All income goes to **active gold** (immediately spendable)
- Maximum spending flexibility for rapid expansion
- Gold vulnerability is distributed

### Post-Capital Economy (Mid/Late Game)

- All income routed to **treasury** at capital city
- Treasury accessible during your turn like regular gold
- Treasury vulnerable only to capital capture (50% lost)

### Income Sources

- **City income**: from controlled cities matching dice roll
- **Dice payouts**: 4 dice rolled per round (one per ring 1-3)
- **Plunder**: gold from captured cities
- **Accumulated gold**: at neutral cities when claimed
- **Capital defense reward**: +5 gold for successful defense
- **Capital establishment bonus**: +15 gold one-time

## Capital System

### Establishment

- **Requires**: controlling 4+ cities
- **Bonus**: +15 gold added to treasury
- **Effect**: all future income routed to treasury
- **One-time**: can only receive establishment bonus once per game

### Capital Tokens

- **1 real capital token** + **14 identical decoy tokens**
- All tokens look the same — opponents cannot distinguish real from decoy
- Can place decoys in any controlled cities for misdirection
- Can relocate capital to any controlled city (treasury moves with it)

### Capital Combat

**Successful defense**: +5 gold reward, attacker pays 5 gold penalty

**Capital captured**:
- Attacker receives 10 gold base + 50% of treasury
- Remaining 50% of treasury is destroyed
- Captured player must re-establish capital elsewhere (no bonus)

## Dice System

- **4 dice** rolled at start of each round (one per Ring 1-3, plus one extra)
- Cities in each ring numbered 1-6
- Matching cities receive their ring's income
- Rolling player rotates each round
- Unowned cities accumulate gold from dice payouts

## Victory Conditions

First player to achieve any one wins immediately:

| Condition | Requirement |
|-----------|-------------|
| **Territorial Control** | Control 18+ cities simultaneously |
| **Battle Master** | Win 15 battles as attacker |
| **Last Standing** | Eliminate all other players |

**Removed conditions**: road building, wealth accumulation, Delhi conquest

### Tiebreakers

- **Simultaneous victory**: player whose turn it is wins
- **Max game length**: 20 rounds — highest total gold wins
- **Gold tie**: most cities controlled wins
- **Complete tie**: player controlling Delhi wins (or closest)

## Scouting

- **2 scout tokens** per player (non-replenishable)
- Reveals unit types and counts at target city
- Does NOT reveal dummy vs. real distinction
- Does NOT reveal capital location
- Free action (no gold cost), consumes 1 token

## Hidden Information

### Visible to All Players

- City ownership, terrain, income, dice numbers
- Total token count at each city
- Accumulated gold at neutral cities

### Hidden from Opponents

- Unit composition and types in cities
- Dummy vs. real token distinction
- Player gold and treasury amounts
- Capital location (until revealed in battle)
- Strategy preferences

## Edge Cases

### Elimination

- **No units AND no gold**: player is eliminated
- **Eliminated cities**: become neutral, accumulated gold remains
- **No re-entry**: eliminated players cannot return

### Economy

- **Cannot go negative**: gold floor is 0
- **No maintenance**: units and cities have no upkeep
- **No trading**: cannot give units or cities to other players

### Combat

- **Cannot attack own cities**
- **Cannot combine units from multiple cities** in one attack
- **No retreat** once declared
- **Resolve in turn order** for simultaneous attacks
