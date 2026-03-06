# Terrain System

Complete reference for terrain types and combat modifiers in Conquest of Delhi.

## Terrain Types

| Terrain | Color | Background | Favored Units | Description |
|---------|-------|-----------|---------------|-------------|
| **Plains** | Light Green | #90EE90 | Artillery, Archers | Open ground favoring ranged and heavy units |
| **Forest** | Dark Green | #006400 | Infantry | Dense cover favoring ground troops |
| **Hills** | Brown | #8B4513 | Infantry, Archers | Elevated terrain; penalizes Cavalry |
| **Desert** | Grey | #A0A0A0 | Cavalry, Infantry, Archers | Arid terrain favoring mobile units |

## Terrain Bonus Matrix

### Attack Power (Base + Terrain Bonus)

| Unit | Plains | Forest | Hills | Desert |
|------|--------|--------|-------|--------|
| Infantry | 2 | **6** | **6** | 2 |
| Cavalry | 2 | 2 | **1** | **8** |
| Artillery | **10** | 2 | 2 | 2 |
| Archers | **6** | 2 | 2 | **6** |
| Knights | **10** | **10** | **10** | **10** |
| Dummy | 0 | 0 | 0 | 0 |

### Defense Power (Attack Power + Defensive Bonus)

Only Artillery has a defensive bonus:

| Unit | Plains | Forest | Hills | Desert |
|------|--------|--------|-------|--------|
| Artillery (def) | **12** | 4 | 4 | 4 |

All other units defend with the same power as they attack.

## Terrain Distribution

- 9 cities per terrain type (36 total + Delhi with no terrain)
- Randomly assigned during setup
- Delhi (Ring 0) has no terrain type

## Terrain Strategy

### Plains

- **Best for**: Artillery-heavy defensive armies
- **Key advantage**: Artillery reaches 10 attack / 12 defense power
- **Archers**: solid 6 power as support
- **Strategy**: fortify Plains cities with Artillery for near-impregnable defense

### Forest

- **Best for**: cost-effective Infantry armies
- **Key advantage**: Infantry at 6 power for only 2 gold cost
- **Strategy**: mass Infantry deployment, excellent power-to-cost ratio
- **Note**: no unit has a penalty in Forest

### Hills

- **Best for**: Infantry + Archers combined armies
- **Key advantage**: Infantry at 6 power, Archers at 2 (standard)
- **Warning**: Cavalry reduced to 1 power (severe penalty)
- **Strategy**: avoid deploying Cavalry; Infantry-focused defense

### Desert

- **Best for**: Cavalry-led mobile armies
- **Key advantage**: Cavalry reaches 8 power (highest mobile unit power)
- **Archers**: solid 6 power as support
- **Strategy**: Cavalry + Archers combination for powerful mobile forces

## Terrain and Knights

Knights receive +10 power bonus on ALL terrains, making them terrain-independent at 10 effective power. This makes Knights the only unit with no terrain weakness, but their 10 gold cost and 3-same-terrain-cities purchase requirement limits availability.

## Terrain and Victory Strategy

| Strategy | Preferred Terrain | Why |
|----------|------------------|-----|
| **Economic Rush** | Any (focus on quantity) | Claim cities regardless of terrain |
| **Central Push** | Plains (for defense) | Artillery defends approach to Ring 1 |
| **Terrain Specialist** | Match army to terrain | Maximize power in chosen terrain type |
| **Bluff Master** | Any (deception focus) | Terrain less relevant when using dummies |
