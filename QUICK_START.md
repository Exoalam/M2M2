# M2M2 Quick Start Guide

## Installation (5 minutes)

### 1. Create Environment
```bash
conda create -n m2m2 python=3.10
conda activate m2m2
```

### 2. Install Dependencies
```bash
cd d:\Workspace\M2M2
pip install -r requirements.txt
```

### 3. Setup MongoDB
```bash
# Install MongoDB (if not installed)
# Download from: https://www.mongodb.com/try/download/community

# Start MongoDB
mongod
```

### 4. Configure API Key
```bash
# Copy example env file
copy .env.example .env

# Edit .env and add your OpenAI API key
notepad .env
```

Add:
```
OPENAI_API_KEY=sk-your-actual-api-key-here
```

## Usage

### Option 1: Interactive Chat (Recommended)

```bash
python interactive_chat.py
```

**Example conversation:**
```
You> I see a blue Sprite bottle on the kitchen table at 5.0, 3.0, 0.8.
     The bottle is full and unopened.

[System processes and shows what was saved]

You> The bottle is now half empty. Alice is drinking from it.

[System updates the bottle properties]

You> I found a blue Sprite bottle in the bedroom at 15.0, 10.0, 0.6.

[System creates NEW entry - doesn't know if same bottle yet]

You> revisit 5.0 3.0 0.0
> The kitchen table is empty. Nothing on it.

[System detects missing bottle and matches it with bedroom bottle!]
[Merges entries, keeps original UID]

You> list

[Shows all tracked objects]
```

### Option 2: Run Demo

```bash
python run_demo.py
```

Runs 9 pre-built scenarios demonstrating all features.

## Key Concepts

### 1. Initial Detection
When you describe an object, the system:
- ✅ Creates static entry (location, class, UID)
- ✅ Extracts properties using LLM (color, brand, etc.)
- ✅ Identifies relationships with other objects
- ✅ Stores everything in MongoDB

### 2. Updates at Same Location
When you describe the same location again:
- ✅ Finds existing object
- ✅ Appends new properties
- ✅ Adds new relationships
- ✅ Keeps same UID

### 3. Object Relocation Detection
**The robot doesn't immediately know if an object moved!**

Flow:
1. Robot sees blue bottle at Kitchen (creates `bottle_001`)
2. Robot sees blue bottle at Bedroom (creates `bottle_002` - NEW entry!)
3. Robot **revisits Kitchen** and sees bottle is MISSING
4. System searches all bottles for matches
5. Finds `bottle_002` with 90%+ similarity
6. Merges: keeps `bottle_001` UID, updates location, deletes `bottle_002`

### 4. Property Matching
System compares:
- Color, brand, text/labels
- Size, material, condition
- Unique identifiers
- Visual characteristics

Uses LLM to calculate similarity (0.0 to 1.0)
Threshold: 0.90 (90% similarity required)

## Commands

### Interactive Chat Commands

| Command | Description | Example |
|---------|-------------|---------|
| Just type | Describe what you see | `I see a red mug on the desk` |
| `revisit <x> <y> <z>` | Check a location for changes | `revisit 5.0 3.0 0.0` |
| `list` | Show all objects | `list` |
| `show <uid>` | Show object details | `show bottle_001` |
| `help` | Show help | `help` |
| `exit` | Exit program | `exit` |

## Example Scenarios

### Scenario 1: Track a Coffee Mug

```
You> I see a red coffee mug with "World's Best Dad" text on the living room
     table at 10.0, 5.0, 0.5. It's filled with hot coffee.

You> The mug is now in the kitchen at 20.0, 8.0, 0.9. It's empty with stains.

You> revisit 10.0 5.0 0.0
> The living room table is empty

[System: Detected relocation! Merged entries.]
```

### Scenario 2: Track Object Relationships

```
You> I see a laptop at 15.0, 10.0, 0.7 on a desk. A person named Bob is
     sitting at 15.0, 9.5, 0.4. Bob is typing on the laptop.

You> A coffee mug is now next to the laptop at 15.3, 10.0, 0.7. Bob is
     drinking from the mug while working.

[System: Creates relationship: Bob -> Laptop, Bob -> Mug]
```

### Scenario 3: Update Object State

```
You> Blue water bottle on desk at 5.0, 3.0, 0.8. Bottle is full.

You> The water bottle at 5.0, 3.0, 0.8 is now half empty.

[System: Updates properties, keeps same UID]
```

## Troubleshooting

### MongoDB Not Running
```bash
# Start MongoDB
mongod

# Or check if running
tasklist | findstr mongod
```

### API Key Error
```bash
# Check .env file exists
dir .env

# Verify API key is set
type .env
```

### Import Errors
```bash
# Ensure conda environment is activated
conda activate m2m2

# Reinstall dependencies
pip install -r requirements.txt
```

## Understanding Output

When you input a scenario, the system shows:

```
[Processing your input as Scenario #1]

Parsed 2 objects from scenario

--- Processing Bottle ---
New object detected: bottle_abc123

Extracted Properties: {
  "color": "blue",
  "brand": "Sprite",
  "cap_color": "white",
  "state": "full"
}

📊 DATABASE UPDATE SUMMARY
Total objects tracked: 1

Recently processed objects:
  UID: bottle_abc123
  Class: Bottle
  Location: {'x': 5.0, 'y': 3.0, 'z': 0.8}
  Properties:
    - color: blue
    - brand: Sprite
    - cap_color: white
    - state: full
```

## Next Steps

1. ✅ Run `python interactive_chat.py` and describe some scenarios
2. ✅ Try updating objects at the same location
3. ✅ Move an object and use `revisit` to detect relocation
4. ✅ Run `python run_demo.py` to see all features in action
5. ✅ Check MongoDB to see stored data: `mongosh` → `use m2m2_db` → `db.static_properties.find()`

## Integration with Robot (Future)

Replace manual input with:
- **YOLO** for object detection
- **Computer Vision** for property extraction
- **Vision LLM** for scene understanding
- **Navigation** for autonomous movement

The architecture is ready - just swap the input source!
