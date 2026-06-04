# CAD Architecture AI Plugin

A **Windows-ready AutoCAD AI assistant** for DXF file operations and automation. Work with DXF files without requiring AutoCAD installation for basic features, with optional COM automation when AutoCAD is available.

## Features

### 🎯 Core Features
- **DXF File Operations**: Read, write, and manipulate DXF files using `ezdxf` (no AutoCAD required)
- **Batch Automation**: Rename layers, set properties, batch color changes, and more
- **Auto-Dimensioning**: Automatically add dimensions to walls and other entities
- **File Inventory**: Complete analysis of DXF file structure, layers, and entities

### 🤖 AI Assistant
- **Natural Language Commands**: Describe what you want in plain English
- **Code Generation**: Generates ezdxf Python code or AutoLISP scripts
- **Interactive Mode**: Chat with AI to build CAD operations step-by-step
- **Context-Aware**: Analyzes your DXF file for smarter suggestions

### 🪟 Windows COM Automation (Optional)
- **AutoCAD Integration**: Control running AutoCAD instance via COM
- **Command Execution**: Execute AutoCAD commands programmatically
- **Layer Management**: Create, modify, and query layers in active drawing
- **Graceful Fallback**: Works without AutoCAD for DXF operations

## Installation

### Quick Start (Windows)

```bash
# Clone the repository
git clone https://github.com/yourusername/cad-arch-ai-plugin.git
cd cad-arch-ai-plugin

# Install dependencies
pip install -r requirements.txt

# Test installation
python -m cad_plugin --help
```

### Installation Options

**Basic installation** (DXF operations only):
```bash
pip install ezdxf
```

**With AI features**:
```bash
pip install -r requirements.txt
export OPENAI_API_KEY="your-key-here"  # Linux/Mac
set OPENAI_API_KEY=your-key-here       # Windows
```

**With COM automation** (Windows only):
```bash
pip install comtypes
```

## Quick Usage

### Public Architecture Fixture Smoke

Run the standalone parser/validator smoke without AutoCAD, private drawings,
credentials, AI APIs, or live services:

```bash
python scripts/cad_fixture_parser_smoke.py
```

Expected output:

```text
CAD fixture parser smoke: 2 layouts checked, 1 passed, 1 expected failure, 0 failed, 0 unexpected passes
```

The command reads `tests/fixtures/cad-parser-smoke/layouts.json` and writes a
public-safe report to `reports/cad-fixture-parser-smoke.json`. The fixture
checks extracted entity counts, ramp/egress/room-label rule findings, and
human-readable recommendations from synthetic layout data.

### 1. View DXF File Inventory
```bash
python -m cad_plugin --input drawing.dxf --action inventory
```

### 2. Auto-Dimension Walls
```bash
python -m cad_plugin --input drawing.dxf \
  --action auto-dimension \
  --layer WALL \
  --output result.dxf
```

### 3. Batch Rename Layers
```bash
python -m cad_plugin --input drawing.dxf \
  --action rename-layers \
  --map examples/layers.json \
  --output result.dxf
```

### 4. AI Natural Language Command
```bash
python -m cad_plugin ai 'add dimensions to all walls on layer WALL'
```

### 5. Interactive AI Mode
```bash
python -m cad_plugin ai --interactive
```

## CLI Reference

### Main Commands

#### Inventory
View complete file structure:
```bash
python -m cad_plugin --input FILE.dxf --action inventory
```

#### Auto-Dimension
Add dimensions to entities on a layer:
```bash
python -m cad_plugin --input FILE.dxf \
  --action auto-dimension \
  --layer LAYER_NAME \
  [--dimension-layer DIM_LAYER] \
  --output OUTPUT.dxf
```

#### Rename Layers
Batch rename layers from JSON mapping:
```bash
python -m cad_plugin --input FILE.dxf \
  --action rename-layers \
  --map mapping.json \
  --output OUTPUT.dxf
```

**mapping.json format**:
```json
{
  "OLD_NAME1": "NEW_NAME1",
  "OLD_NAME2": "NEW_NAME2"
}
```

#### Set Layer Properties
Apply properties to multiple layers:
```bash
python -m cad_plugin --input FILE.dxf \
  --action set-properties \
  --map properties.json \
  --output OUTPUT.dxf
```

**properties.json format**:
```json
{
  "WALLS": {
    "color": 1,
    "linetype": "Continuous",
    "lineweight": 50,
    "locked": false
  }
}
```

#### Change Layer Color
Change color of all entities on a layer:
```bash
python -m cad_plugin --input FILE.dxf \
  --action change-color \
  --layer LAYER_NAME \
  --color COLOR_INDEX \
  --output OUTPUT.dxf
```

#### Delete Layer Contents
Remove all entities from a layer:
```bash
python -m cad_plugin --input FILE.dxf \
  --action delete-layer \
  --layer LAYER_NAME \
  --output OUTPUT.dxf
```

### AI Commands

#### Generate Code from Natural Language
```bash
# Generate ezdxf Python code
python -m cad_plugin ai "create a circle at 0,0 with radius 100"

# Generate AutoLISP code
python -m cad_plugin ai --format autolisp "draw a rectangle"

# With DXF context
python -m cad_plugin ai --input FILE.dxf "add text to all walls"
```

#### Interactive AI Mode
```bash
python -m cad_plugin ai --interactive
```

### COM Commands (Windows + AutoCAD)

#### List Layers
```bash
python -m cad_plugin com layers
```

#### Zoom Extents
```bash
python -m cad_plugin com zoom-extents
```

#### Execute Command
```bash
python -m cad_plugin com execute --command "LAYER"
```

## Python API Usage

### Basic DXF Operations

```python
from cad_plugin import DXFOperations, Automation

# Load DXF file
dxf_ops = DXFOperations("drawing.dxf")

# Get inventory
inventory = dxf_ops.inventory()
print(f"Total entities: {inventory['total_entities']}")
print(f"Layers: {list(inventory['layers'].keys())}")

# Get layers
layers = dxf_ops.get_layers()
print(f"Found {len(layers)} layers")

# Save to new file
dxf_ops.save("output.dxf")
```

### Automation Tasks

```python
from cad_plugin import DXFOperations, Automation

# Load and setup
dxf_ops = DXFOperations("drawing.dxf")
automation = Automation(dxf_ops)

# Auto-dimension walls
automation.auto_dimension_walls(
    layer_name="WALL",
    dimension_layer="DIMENSIONS"
)

# Rename layers
automation.rename_layers({
    "OLD_LAYER": "NEW_LAYER",
    "Layer1": "WALLS"
})

# Set layer properties
automation.set_layer_properties(
    "WALLS",
    color=1,
    linetype="Continuous",
    lineweight=50
)

# Change entity colors
automation.batch_change_color("DOORS", color=3)

# Save result
dxf_ops.save("modified.dxf")
```

### AI Assistant

```python
from cad_plugin import AIAssistant
import os

# Initialize (requires OPENAI_API_KEY)
os.environ["OPENAI_API_KEY"] = "your-key"
ai = AIAssistant()

if ai.is_available():
    # Generate ezdxf code
    code = ai.generate_ezdxf_code(
        "create a grid of 5x5 circles with radius 10"
    )
    print(code)
    
    # Generate AutoLISP code
    lisp = ai.generate_autolisp_code(
        "draw a line from 0,0 to 100,100"
    )
    print(lisp)
    
    # Get explanation
    result = ai.explain_command(
        "add dimensions to walls",
        output_format="ezdxf"
    )
    print(result["explanation"])
    print(result["code"])
```

### AutoCAD COM

```python
from cad_plugin import AutoCADCOM

# Initialize (Windows + AutoCAD running)
com = AutoCADCOM()

if com.is_available():
    # Get layers
    layers = com.get_layers()
    print(f"Layers: {layers}")
    
    # Create layer
    com.create_layer("NEW_LAYER", color=1)
    
    # Execute command
    com.execute_command("ZOOM E")
    
    # Run AutoLISP
    result = com.run_lisp("(+ 2 2)")
    print(f"Result: {result}")
    
    # Save
    com.save_document("output.dwg")
```

## Project Structure

```
cad-arch-ai-plugin/
├── cad_plugin/
│   ├── __init__.py           # Package initialization
│   ├── __main__.py           # CLI entry point
│   ├── dxf_operations.py     # DXF file operations
│   ├── automation.py         # Batch automation tasks
│   ├── ai_assistant.py       # AI code generation
│   ├── autocad_com.py        # Windows COM automation
│   └── utils.py              # Utility functions
├── examples/
│   ├── sample.dxf            # Sample DXF file
│   ├── layers.json           # Layer mapping example
│   ├── layer_properties.json # Properties example
│   └── usage_examples.md     # Detailed usage guide
├── pyproject.toml            # Project configuration
├── requirements.txt          # Dependencies
├── .gitignore               # Git ignore rules
└── README.md                # This file
```

## Requirements

- **Python**: 3.8 or higher
- **Core**: `ezdxf>=1.1.0` (DXF operations)
- **AI Features**: `openai>=1.0.0` + API key
- **COM Automation**: `comtypes>=1.2.0` (Windows only) + AutoCAD running

## Environment Variables

- `OPENAI_API_KEY`: Required for AI features

```bash
# Linux/Mac
export OPENAI_API_KEY="sk-..."

# Windows CMD
set OPENAI_API_KEY=sk-...

# Windows PowerShell
$env:OPENAI_API_KEY="sk-..."
```

## Examples

See [examples/usage_examples.md](examples/usage_examples.md) for comprehensive usage examples including:
- Basic DXF operations
- Batch processing workflows
- AI assistant usage
- COM automation
- Python API examples
- Troubleshooting tips

## Limitations

- **DXF Format**: Works with DXF files (AutoCAD R2010+ recommended)
- **COM Features**: Windows only, requires AutoCAD installation
- **AI Features**: Requires OpenAI API key and internet connection
- **Complex Entities**: Some advanced entity types may have limited support

## Troubleshooting

### AI features not working
```bash
pip install openai
export OPENAI_API_KEY="your-key"
```

### COM not available
- Ensure you're on Windows
- Install comtypes: `pip install comtypes`
- AutoCAD must be running

### DXF file errors
- Verify file is valid DXF format
- Check layer names exist: `--action inventory`
- Try opening in AutoCAD to validate

### Import errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

## Development

### Setup Development Environment
```bash
git clone https://github.com/yourusername/cad-arch-ai-plugin.git
cd cad-arch-ai-plugin
pip install -e .
pip install pytest black flake8
```

### Run Tests
```bash
pytest
```

### Code Formatting
```bash
black cad_plugin/
flake8 cad_plugin/
```

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

- **Documentation**: See [examples/usage_examples.md](examples/usage_examples.md)
- **Issues**: Report bugs on GitHub Issues
- **Questions**: Open a GitHub Discussion

## Roadmap

- [ ] Support for more entity types (text, hatches, blocks)
- [ ] Advanced dimensioning options
- [ ] DWG file support (requires additional libraries)
- [ ] GUI interface
- [ ] Plugin system for custom operations
- [ ] Cloud-based batch processing
- [ ] Integration with other CAD tools

## Acknowledgments

- Built with [ezdxf](https://github.com/mozman/ezdxf) library
- AI powered by OpenAI API
- COM automation via comtypes

---

**Made for architects, engineers, and CAD professionals who want to automate repetitive tasks and leverage AI assistance.**
