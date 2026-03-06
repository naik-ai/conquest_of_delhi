# Maps Directory

This directory contains saved map configurations and game files for Conquest of Delhi.

## File Structure

### Map Files
- `default_map.json` - The default map configuration used by the map generator
- `game_YYYYMMDD_HHMMSS.json` - Exported map configurations for external use or backup

### File Types

#### Default Map (`default_map.json`)
- Contains the saved default map configuration
- Used automatically when the map generator loads
- Created when you click "Save as Default Map" in the map generator
- Includes city positions, terrain assignments, dice numbers, and connection matrix

#### Exported Maps (`game_*.json`)
- Timestamped exports of map configurations
- Created when you click "Export Map Copy" in the map generator
- Can be used for backup or sharing map configurations
- Contains the same data as default map but with export metadata

#### Game State Files
- Game simulation results are also saved here with similar naming
- Contains complete game state including player data, city control, and events

## Usage

### In Map Generator
1. The map generator automatically loads `default_map.json` if it exists
2. If no default map exists, it creates one with standard settings
3. Use "Save as Default Map" to update the default configuration
4. Use "Export Map Copy" to create timestamped backups

### In Game Simulation
1. Game simulations use the default map configuration automatically
2. Game results are saved as timestamped files in this directory
3. Each game gets its own unique file for tracking progress

## File Format

All files use JSON format with the following structure:
```json
{
  "game_info": {
    "map_version": "2.0",
    "generated_timestamp": "ISO timestamp",
    "random_seed": 42,
    "map_type": "default|export|game"
  },
  "map_parameters": { /* UI settings */ },
  "board_configuration": {
    "city_positions": { /* X,Y coordinates */ },
    "terrain_assignments": { /* City terrain types */ },
    "dice_assignments": { /* City dice numbers */ },
    "connection_matrix": { /* City adjacency */ }
  },
  "metadata": { /* Game rules and settings */ }
}
```

## Backup

It's recommended to backup this directory regularly, especially `default_map.json`, as it contains your preferred map configuration. 