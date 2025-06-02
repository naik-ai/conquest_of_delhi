# Cursor Rules System

This directory contains **ALL** development rules and guidelines that are automatically loaded by Cursor and provided to the AI assistant as context for every conversation.

## File Structure

### 🚨 `critical_rules.md` - **HIGHEST PRIORITY**

Contains the 3 unbreakable rules that MUST ALWAYS be followed:

1. Streamlit Application Testing and Debugging protocols
2. File Organization for Testing/Debugging
3. Environment Management (uv-based)

**The AI will ALWAYS check these rules first before any task.**

### 🎮 `data_pipeline_patterns.md` - **ESSENTIAL GAME PATTERNS**

Contains proven code patterns for:

- Streamlit state management
- Game board visualization with Plotly
- Player action validation
- Game state persistence
- Combat resolution mechanics
- Caching strategies for game components
- Game-specific architectural patterns

### 📚 `comprehensive_guidelines.md` - **ADVANCED PATTERNS**

Contains comprehensive development patterns:

- Memory and performance management for game simulations
- Advanced caching strategies for Streamlit
- Game data validation and integrity
- Streamlit UI/UX best practices
- Security guidelines for game state
- Logging and monitoring for gameplay
- Testing strategies for game mechanics

### ⚡ `quick_commands.md` - **IMMEDIATE REFERENCE**

Contains all essential commands for:

- Environment setup with uv
- Streamlit testing protocol
- Running game scripts
- Code quality checks
- Game component testing
- Debugging protocol for Streamlit apps

### ⚙️ `general.md` - **FOUNDATIONAL GUIDELINES**

Contains the core development guidelines:

- Code organization principles for game development
- Naming conventions for game components
- Type annotations for game entities
- Error handling for game logic
- Performance considerations for Streamlit

## How the AI Uses These Rules

1. **Automatic Loading**: All `.md` files in this directory are automatically loaded by Cursor
2. **Priority Order**: The AI reads files in this order:
   - `critical_rules.md` (unbreakable rules)
   - `data_pipeline_patterns.md` (essential game patterns)
   - `quick_commands.md` (immediate commands)
   - `comprehensive_guidelines.md` (advanced patterns)
   - `general.md` (foundational guidelines)
3. **Context Application**: These rules are applied to every coding task, game testing, debugging session, etc.

## What's in .cursor/rules/ (for AI):

**Game Development Rules:**

- ✅ `.cursor/rules/critical_rules.md` - Streamlit and uv environment rules
- ✅ `.cursor/rules/data_pipeline_patterns.md` - Game simulation patterns
- ✅ `.cursor/rules/quick_commands.md` - Streamlit and game testing commands
- ✅ `.cursor/rules/comprehensive_guidelines.md` - Advanced game development patterns
- ✅ `.cursor/rules/general.md` - Core game development guidelines

**Remaining in docs/ (domain-specific human documentation):**

- ✅ `docs/PDR_2.0` - Game rules and mechanics documentation
- ✅ Board game design documents and player rules

## Benefits

✅ **Complete AI Context**: AI has ALL rules and guidelines automatically
✅ **Immediate Access**: No need to reference external docs
✅ **Consistent Behavior**: All guidelines applied automatically
✅ **Version Controlled**: Rules evolve with the game codebase
✅ **Team Alignment**: Everyone's AI follows the same comprehensive rules
✅ **No Manual Copy-Paste**: Never need to remind AI of guidelines again

## Result

The AI assistant now automatically knows:

- 🚨 Critical unbreakable rules for Streamlit development
- 🎮 All game simulation patterns and best practices
- ⚡ Every essential command for game development
- 📚 Advanced Streamlit and game development patterns
- ⚙️ Foundational guidelines for game architecture

**No more manual reminders needed for game development!** 🚀
