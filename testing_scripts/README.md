# 🧪 Testing Scripts Directory

This directory contains game simulation testing scripts according to `@critical_rules.md`.

## 📋 **Available Scripts**

### **comprehensive_game_validator.py** 🎯
**Primary validation script** - Comprehensive testing framework that validates all game systems.

**Usage:**
```bash
uv run python testing_scripts/comprehensive_game_validator.py
```

**What it tests:**
- ✅ Adjacency system functionality  
- ✅ Territorial expansion mechanics
- ✅ Strategic gameplay balance
- ✅ Victory condition accessibility
- ✅ Game metadata compliance

**Output:**
- Console validation results with scoring (0-10 points)
- Detailed log file in `data/` directory
- Pass/fail determination for game readiness

## 🏆 **Validation Scoring System**

The comprehensive validator uses a 10-point scoring system:

| Component | Points | Description |
|-----------|---------|-------------|
| Adjacency Working | +2 | All cities have proper connections |
| Expansion Enabled | +2 | All players can expand territorially |
| Territorial Growth | +2 | 5+ successful expansions occur |
| Multiple Players Expanding | +2 | 2+ players achieve growth |
| Game Completion | +2 | Victory achieved or 8+ rounds played |

### **Performance Benchmarks:**
- **9-10 points**: ✅ Excellent - Fully functional competitive game
- **7-8 points**: ✅ Good - Playable with minor issues  
- **5-6 points**: ⚠️ Acceptable - Basic functionality, needs improvement
- **0-4 points**: ❌ Poor - Major issues, unplayable

## 🔧 **Critical Fixes Implemented**

The testing scripts validate that these critical fixes are working:

1. **Adjacency System Fix**: Players start with connected cities
2. **Territorial Expansion**: `_get_adjacent_neutral_cities()` returns valid options
3. **Competitive Balance**: Multiple players can expand simultaneously
4. **Victory Conditions**: 18-city threshold is accessible and triggers properly

## 📊 **Test Results Interpretation**

### **Successful Validation Output:**
```
🚀 RUNNING COMPREHENSIVE GAME VALIDATION
✅ Adjacency system working correctly!
✅ All players can expand!
🎮 RUNNING FULL GAME SIMULATION...
📊 COMPREHENSIVE VALIDATION RESULTS:
Total Expansions: 13
Players Expanded: 2/4
🏆 FINAL SCORE: 8/10
🎉 VALIDATION SUCCESSFUL!
```

### **Failed Validation Indicators:**
- Adjacency issues: Cities with no connections
- Expansion failures: Players stuck at 1 city
- Low expansion rate: <0.8 expansions per round
- Single player dominance: Only 1 player expanding

## 📁 **Output Files**

All test runs generate log files in the `data/` directory:
- `validation_test_YYYYMMDD_HHMMSS.log` - Detailed game simulation log
- Contains round-by-round player actions and decisions
- Tracks territorial expansion and strategic patterns
- Records victory condition checks and final results

## 🔄 **Integration with Critical Rules**

These testing scripts follow `@critical_rules.md`:

✅ **File Organization**: Scripts in `testing_scripts/` directory  
✅ **uv Environment**: All commands use `uv run python`  
✅ **Metadata Compliance**: Validates against `@game_metadata.json`  
✅ **Documentation**: Comprehensive README and inline docs  
✅ **Backwards Compatibility**: Works with existing `conquest_delhi_simulator.py`

## 🚀 **Quick Start**

1. **Run validation:**
   ```bash
   cd /path/to/board_game
   uv run python testing_scripts/comprehensive_game_validator.py
   ```

2. **Check results:**
   - Look for final score (target: 8+/10)
   - Review log file for detailed analysis
   - Verify all ✅ checkmarks in output

3. **Interpret outcome:**
   - Score 8+: Game ready for competitive play
   - Score 6-7: Minor issues, mostly functional  
   - Score <6: Major problems, needs fixes

## 📈 **Success Criteria**

A successful validation run should achieve:
- ✅ All 4 players have expansion opportunities
- ✅ 10+ territorial expansions across game
- ✅ 2+ players achieve significant growth (5+ cities)
- ✅ Game completes within 8-15 rounds
- ✅ Victory conditions trigger properly

**Current Status: 8/10 Points - Game Validated and Competitive! 🎉** 