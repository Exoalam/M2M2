# M2M2 Setup Guide

## Prerequisites

1. **Python 3.8+** with Conda
2. **MongoDB** - Database for storing object information
3. **OpenAI API Key** - For GPT-4 integration

## Step 1: Install MongoDB on Windows

### Option A: MongoDB Community Server (Recommended)

1. Download MongoDB Community Server from: https://www.mongodb.com/try/download/community
2. Run the installer (`.msi` file)
3. Choose "Complete" installation
4. Install MongoDB as a Windows Service
5. Verify installation:
   ```bash
   mongod --version
   ```

### Option B: Using Chocolatey

```bash
choco install mongodb
```

### Starting MongoDB

If installed as a service, MongoDB should start automatically. Otherwise:

```bash
# Start MongoDB manually
mongod --dbpath C:\data\db
```

Create the data directory if it doesn't exist:
```bash
mkdir C:\data\db
```

## Step 2: Set Up Python Environment

### Create Conda Environment

```bash
# Create new conda environment
conda create -n m2m2 python=3.10

# Activate environment
conda activate m2m2
```

### Install Dependencies

```bash
cd d:\Workspace\M2M2
pip install -r requirements.txt
```

## Step 3: Configure Environment Variables

1. Copy `.env.example` to `.env`:
   ```bash
   copy .env.example .env
   ```

2. Edit `.env` and add your OpenAI API key:
   ```
   OPENAI_API_KEY=sk-your-actual-api-key-here
   MONGODB_URI=mongodb://localhost:27017/
   DATABASE_NAME=m2m2_db
   ```

## Step 4: Verify Setup

### Check MongoDB Connection

```bash
# Using MongoDB Shell (mongosh)
mongosh

# In MongoDB shell:
show dbs
exit
```

### Test Python Environment

```bash
python -c "import pymongo; import openai; print('All packages imported successfully!')"
```

## Step 5: Run the Demo

```bash
# Make sure MongoDB is running
# Make sure conda environment is activated: conda activate m2m2

python run_demo.py
```

## Project Structure

```
M2M2/
├── database/
│   ├── __init__.py
│   └── db_manager.py              # MongoDB operations
├── main_program/
│   ├── __init__.py
│   └── main_processor.py          # LLM-based property extraction
├── interfacing_program/
│   ├── __init__.py
│   ├── interfacing_processor.py   # Scenario processing
│   └── object_matcher.py          # Object similarity matching
├── demo/
│   ├── __init__.py
│   └── demo_scenarios.py          # Demo test scenarios
├── .env                           # Environment variables (create this)
├── .env.example                   # Example environment file
├── requirements.txt               # Python dependencies
├── run_demo.py                   # Main demo entry point
├── README.md                      # Project overview
└── SETUP_GUIDE.md                # This file
```

## Databases

The system uses two MongoDB collections:

1. **static_properties** (Managed by Interfacing Program)
   - `uid`: Unique identifier
   - `location`: {x, y, z} coordinates
   - `class`: Object class/category

2. **dynamic_properties** (Managed by Main Program)
   - `uid`: Unique identifier
   - `properties`: Object properties (color, brand, size, etc.)
   - `relations`: Array of related object UIDs

## How It Works

### Normal Flow

1. **Interfacing Program** receives scenario descriptions
2. Parses scenarios using LLM to extract object information
3. Checks if object exists at location
4. Updates **static database** with location/class/UID
5. Sends description to **Main Program**
6. **Main Program** uses LLM to extract properties and relationships
7. Updates **dynamic database** with extracted information

### Object Relocation

1. When object not found at expected location
2. System retrieves all objects of same class
3. **Object Matcher** compares properties using LLM
4. If similarity ≥ 90%, objects are merged
5. Original UID is kept, location updated
6. Properties and relationships merged

## Troubleshooting

### MongoDB Connection Error

```
pymongo.errors.ServerSelectionTimeoutError
```

**Solution**: Ensure MongoDB is running
```bash
# Check if MongoDB is running
tasklist | findstr mongod

# If not running, start it
mongod --dbpath C:\data\db
```

### OpenAI API Error

```
openai.error.AuthenticationError
```

**Solution**: Check your `.env` file has valid API key

### Import Errors

```
ModuleNotFoundError: No module named 'pymongo'
```

**Solution**: Ensure conda environment is activated and dependencies installed
```bash
conda activate m2m2
pip install -r requirements.txt
```

## Next Steps

1. Run the demo to see the system in action
2. Modify scenarios in `demo/demo_scenarios.py`
3. Create your own test scenarios
4. For production: Integrate with YOLO, computer vision, etc.

## Future Enhancements

- [ ] Integrate with YOLO for real object detection
- [ ] Add Vision LLM for image analysis
- [ ] Implement robot navigation interface
- [ ] Add visualization dashboard
- [ ] Support for temporal tracking (object history)
- [ ] Multi-robot coordination
