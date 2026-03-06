# Unit Reference Guide

Complete reference for all military units in Conquest of Delhi.

## Unit Summary

| Unit | Symbol | Base Power | Cost | Terrain Bonuses | Role |
|------|--------|-----------|------|-----------------|------|
| **Dummy** | (blank) | 0 | 0 | None | Deception |
| **Infantry** | * | 2 | 2 | Forest +4, Hills +4 | Attack & Defense |
| **Cavalry** | + | 2 | 3 | Desert +6, Hills -1 | Attack & Defense |
| **Artillery** | > | 2 | 5 | Plains +8/+10 def | Defense Specialist |
| **Archers** | @ | 2 | 2 | Plains +4, Desert +4 | Attack & Defense |
| **Knights** | crown | 0 | 10 | +10 all terrains | Elite |

## Terrain Bonus Matrix

| Unit | Plains | Forest | Hills | Desert |
|------|--------|--------|-------|--------|
| Infantry | 2 | **6** | **6** | 2 |
| Cavalry | 2 | 2 | **1** | **8** |
| Artillery (atk) | **10** | 2 | 2 | 2 |
| Artillery (def) | **12** | 4 | 4 | 4 |
| Archers | **6** | 2 | 2 | **6** |
| Knights | **10** | **10** | **10** | **10** |

Bold = optimal terrain. Values are base + terrain bonus.

## Detailed Unit Profiles

### Dummy

- **Purpose**: deception and misdirection only
- **Appearance**: identical to real tokens from opponent's perspective
- **Detection**: only revealed during battle or scout action
- **Tactics**: inflate apparent army size, create false concentrations, force opponents to over-defend

### Infantry

- **Cost efficiency**: 1.0 (best value per gold spent)
- **Strengths**: excellent in Forest (6 power) and Hills (6 power) for just 2 gold
- **Weaknesses**: baseline power on Plains and Desert
- **Use**: primary unit for early expansion, mass deployment, holding forest/hills positions
- **Starting count**: 5 per player

### Cavalry

- **Cost efficiency**: 0.67 (moderate)
- **Strengths**: devastating in Desert (8 power), mobile strike capability
- **Weaknesses**: severe Hills penalty (1 power), average elsewhere
- **Use**: desert domination, rapid territory expansion, flanking maneuvers
- **Starting count**: 5 per player

### Artillery

- **Cost efficiency**: 0.4 (specialized)
- **Strengths**: unmatched Plains defense (12 power defending), strong Plains attack (10)
- **Weaknesses**: expensive, weak outside Plains terrain
- **Defense bonus**: +10 on Plains, +2 on other terrains (when defending)
- **Use**: fortify key Plains cities, capital defense, late-game decisive battles
- **Starting count**: 1 per player

### Archers

- **Cost efficiency**: 1.0 (excellent)
- **Strengths**: effective on both Plains (6) and Desert (6), most terrain-flexible unit
- **Weaknesses**: no terrain where they dominate alone
- **Use**: versatile support, complement Artillery on Plains or Cavalry in Desert
- **Starting count**: 5 per player

### Knights

- **Cost efficiency**: 1.0 (10 power / 10 gold)
- **Strengths**: 10 power on ALL terrains, no weaknesses
- **Purchase requirement**: must control 3 cities of the same terrain type
- **Starting knight**: exempt from terrain requirement
- **Use**: game-changing battles, decisive strikes, late-game victory pushes
- **Starting count**: 1 per player

## Army Composition by Game Phase

### Early Game (Rounds 1-3)

Focus on cost-effective expansion:
- 60% Infantry, 40% Archers
- Include 10-20% Dummies for basic deception
- Avoid Artillery (too expensive) and Knights (terrain requirement)

### Mid Game (Rounds 4-6)

Terrain specialization:
- **Plains**: 60% Artillery, 30% Archers, 10% Infantry
- **Forest**: 70% Infantry, 20% Archers, 10% Cavalry
- **Hills**: 80% Infantry, 20% Artillery
- **Desert**: 60% Cavalry, 30% Archers, 10% Infantry

### Late Game (Rounds 7+)

Elite forces and victory push:
- Add Knights when terrain requirements are met
- 80%+ optimal units for controlled terrain
- Quality over quantity

## Combat Power Calculation

```
Unit Power = Base Power + Terrain Bonus + Defensive Bonus (if defending)
Army Power = Sum of all unit powers
```

### Battle Selection Guidelines

- **Safe attack**: your power >= enemy power + 7
- **Risky attack**: your power = enemy power + 3 to 6
- **Avoid**: your power <= enemy power + 2
- Defender wins ties
