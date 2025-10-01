# M2M2 - Object Tracking and Relationship Network System

## Overview
A dual-program system for tracking objects, their properties, and relationships in dynamic environments. The system intelligently detects object relocations by revisiting locations and matching properties with 90% similarity threshold.

## How It Works

### Normal Flow
1. **Robot scans Location A** → Interfacing Program creates object entries
2. **Object moves to Location B** → When robot scans Location B, it creates NEW entries (doesn't know if same object)
3. **Robot revisits Location A** → Detects missing objects
4. **System searches for matches** → Compares missing objects with all objects of same class
5. **If 90%+ similarity** → Objects are merged, original UID kept, location updated

This mirrors real-world robot behavior - objects are only identified as "moved" when their absence is detected at the original location.

## Architecture

### Interfacing Program
- Parses scenario descriptions using LLM
- Manages static properties database (location, class, UID)
- Detects missing objects when revisiting locations
- Triggers object matching for relocated objects

### Main Program
- Uses LLM (GPT-4o-mini) to extract properties and relationships
- Manages dynamic properties database
- Analyzes object descriptions to identify attributes
- Builds relationship networks between objects

### Object Matcher
- Compares object properties using LLM
- Calculates similarity scores (0.0 to 1.0)
- Merges objects when similarity ≥ 90%
- Preserves original UID and combines all properties

## Databases

### Database 1 (Static Properties) - Managed by Interfacing Program
- `uid`: Unique identifier
- `location`: {x, y, z} coordinates
- `class`: Object category (bottle, mug, laptop, etc.)

### Database 2 (Dynamic Properties) - Managed by Main Program
- `uid`: Unique identifier (links to static DB)
- `properties`: {color, brand, size, material, ...}
- `relations`: [array of related object UIDs]

## Setup

See [SETUP_GUIDE.md](SETUP_GUIDE.md) for detailed installation instructions.

### Quick Start

```bash
# 1. Create conda environment
conda create -n m2m2 python=3.10
conda activate m2m2

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
copy .env.example .env
# Edit .env and add your OpenAI API key

# 4. Start MongoDB
mongod

# 5. Run interactive chat OR demo
python interactive_chat.py   # For manual interaction
python run_demo.py           # For automated demo
```

## Usage

### Interactive Mode (Recommended for Testing)

```bash
python interactive_chat.py
```

Then describe what you see:
```
You> I see a blue Sprite bottle on the kitchen table at position 5.0, 3.0, 0.8

You> The bottle is half empty now. Alice is drinking from it.

You> revisit 5.0 3.0 0.0
> The table is empty, no bottle here

You> I found a blue Sprite bottle in the bedroom at 15.0, 10.0, 0.6

You> list
```

### Demo Mode

```bash
python run_demo.py
```

Runs comprehensive demo scenarios showing:
- Basic object detection
- Property updates
- Multiple object relationships
- Object relocation detection
- Merging of duplicate entries

## Example Workflow

### Scenario 1: Initial Detection
```
You> I see a red coffee mug with "World's Best Dad" written on it.
     It's on the living room table at position 10.0, 5.0, 0.5.
     The mug is filled with hot coffee.
```

**System creates:**
- Static DB: `{uid: "mug_abc123", location: {x:10, y:5, z:0.5}, class: "mug"}`
- Dynamic DB: `{uid: "mug_abc123", properties: {color: "red", text: "World's Best Dad", state: "filled"}, relations: []}`

### Scenario 2: Object Found Elsewhere
```
You> In the kitchen, there's a red coffee mug with "World's Best Dad" on it
     at position 20.0, 8.0, 0.9. The mug is empty with coffee stains.
```

**System creates NEW entry** (doesn't know if same mug yet):
- Static DB: `{uid: "mug_xyz789", location: {x:20, y:8, z:0.9}, class: "mug"}`
- Dynamic DB: `{uid: "mug_xyz789", properties: {color: "red", text: "World's Best Dad", state: "empty"}, relations: []}`

### Scenario 3: Revisit Original Location
```
You> revisit 10.0 5.0 0.0
> The living room table is empty. Nothing on it.
```

**System detects:**
- ❌ `mug_abc123` is MISSING from location (10, 5, 0.5)
- 🔍 Searches for matching mugs at different locations
- ✓ Finds `mug_xyz789` with 95% similarity
- 🔄 Merges: keeps `mug_abc123`, updates location to (20, 8, 0.9), deletes `mug_xyz789`

## Project Structure

```
M2M2/
├── database/
│   ├── __init__.py
│   └── db_manager.py              # MongoDB operations
├── main_program/
│   ├── __init__.py
│   └── main_processor.py          # LLM property extraction
├── interfacing_program/
│   ├── __init__.py
│   ├── interfacing_processor.py   # Scenario processing
│   └── object_matcher.py          # Similarity matching
├── demo/
│   ├── __init__.py
│   └── demo_scenarios.py          # Demo scenarios
├── interactive_chat.py            # Interactive chat interface
├── run_demo.py                    # Demo entry point
├── requirements.txt               # Python dependencies
├── .env.example                   # Example environment file
├── SETUP_GUIDE.md                 # Detailed setup guide
└── README.md                      # This file
```

## Key Features

✅ **Natural Language Processing** - Describe scenes in plain English
✅ **Automatic Property Extraction** - LLM extracts color, brand, size, etc.
✅ **Relationship Mapping** - Tracks interactions between objects
✅ **Smart Relocation Detection** - 90% similarity matching
✅ **Dual Database System** - Separate static and dynamic properties
✅ **Interactive Chat Interface** - Real-time scenario updates
✅ **Comprehensive Demo** - Pre-built test scenarios

## Future: Robot Integration

This system is designed for integration with autonomous robots:

- **YOLO** - Real-time object detection
- **Image Analysis** - Extract visual properties
- **Vision LLM** - Describe object appearances
- **Navigation** - Autonomous environment mapping
- **Multi-Robot** - Coordinate multiple agents

The current implementation simulates robot perception through manual input, making it perfect for prototyping and testing before hardware integration.

## Commands Reference

### Interactive Chat Commands

- **Describe scenario** - Just type what you see naturally
- **`revisit <x> <y> <z>`** - Revisit a location to check for missing objects
- **`list`** - Show all tracked objects
- **`show <uid>`** - Show detailed info for specific object
- **`help`** - Show help message
- **`exit`** - Exit the program

## License

MIT License - See LICENSE file for details
