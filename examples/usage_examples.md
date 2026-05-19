# CAD Plugin Usage Examples

This file contains practical examples of using the CAD Architecture AI Plugin.

## Basic Operations

### 1. View DXF File Inventory

Get a complete overview of layers, entities, and structure:

```bash
python -m cad_plugin --input examples/sample.dxf --action inventory
```

### 2. Auto-Dimension Walls

Automatically add dimensions to all walls on a specific layer:

```bash
python -m cad_plugin --input examples/sample.dxf \
  --action auto-dimension \
  --layer WALL \
  --output examples/sample_dimensioned.dxf
```

With custom dimension layer:

```bash
python -m cad_plugin --input examples/sample.dxf \
  --action auto-dimension \
  --layer WALL \
  --dimension-layer MY_DIMS \
  --output examples/sample_dimensioned.dxf
```

### 3. Batch Rename Layers

Rename multiple layers using a JSON mapping file:

```bash
python -m cad_plugin --input examples/sample.dxf \
  --action rename-layers \
  --map examples/layers.json \
  --output examples/sample_renamed.dxf
```

The `layers.json` file should contain:
```json
{
  "OLD_NAME": "NEW_NAME",
  "Layer1": "WALLS",
  "Layer2": "DOORS"
}
```

### 4. Set Layer Properties

Apply properties to multiple layers at once:

```bash
python -m cad_plugin --input examples/sample.dxf \
  --action set-properties \
  --map examples/layer_properties.json \
  --output examples/sample_modified.dxf
```

The `layer_properties.json` file format:
```json
{
  "WALLS": {
    "color": 1,
    "linetype": "Continuous",
    "lineweight": 50,
    "locked": false
  },
  "DOORS": {
    "color": 3,
    "linetype": "Continuous",
    "lineweight": 35
  }
}
```

### 5. Change Entity Colors

Change color of all entities on a specific layer:

```bash
python -m cad_plugin --input examples/sample.dxf \
  --action change-color \
  --layer WALL \
  --color 1 \
  --output examples/sample_colored.dxf
```

AutoCAD color indices:
- 1 = Red
- 2 = Yellow
- 3 = Green
- 4 = Cyan
- 5 = Blue
- 6 = Magenta
- 7 = White/Black

### 6. Delete Layer Contents

Remove all entities from a specific layer:

```bash
python -m cad_plugin --input examples/sample.dxf \
  --action delete-layer \
  --layer TEMP \
  --output examples/sample_cleaned.dxf
```

## AI Assistant Features

### 1. Generate ezdxf Code

Ask the AI to generate Python code using ezdxf:

```bash
export OPENAI_API_KEY="your-api-key-here"

python -m cad_plugin ai "create a circle at 0,0 with radius 100 on layer GEOMETRY"
```

Output will be executable Python code:
```python
# Get or create layer
if "GEOMETRY" not in [layer.dxf.name for layer in doc.layers]:
    doc.layers.new(name="GEOMETRY")

# Add circle
msp = doc.modelspace()
circle = msp.add_circle(center=(0, 0, 0), radius=100)
circle.dxf.layer = "GEOMETRY"
```

### 2. Generate AutoLISP Code

Generate AutoLISP code for use in AutoCAD:

```bash
python -m cad_plugin ai --format autolisp "draw a rectangle from 0,0 to 1000,500"
```

### 3. Interactive AI Mode

Start an interactive session with the AI assistant:

```bash
python -m cad_plugin ai --interactive
```

Then type commands:
```
[ezdxf] > create a line from 0,0 to 100,100
[ezdxf] > autolisp
[autolisp] > draw a circle at the origin
[autolisp] > exit
```

### 4. AI with DXF Context

Provide context about a DXF file for better AI suggestions:

```bash
python -m cad_plugin ai --input examples/sample.dxf \
  "add text labels to all walls showing their lengths"
```

The AI will have access to the file's layer structure and entities.

## AutoCAD COM Automation (Windows Only)

These features require AutoCAD to be running on Windows.

### 1. List Layers in Active Drawing

```bash
python -m cad_plugin com layers
```

### 2. Zoom to Extents

```bash
python -m cad_plugin com zoom-extents
```

### 3. Execute AutoCAD Command

```bash
python -m cad_plugin com execute --command "LAYER"
```

## Scripting Examples

### Batch Process Multiple Files

```bash
#!/bin/bash
for file in *.dxf; do
  echo "Processing $file..."
  python -m cad_plugin --input "$file" \
    --action auto-dimension \
    --layer WALL \
    --output "processed_$file"
done
```

### Python Script Integration

```python
from cad_plugin import DXFOperations, Automation, AIAssistant

# Load and process DXF
dxf_ops = DXFOperations("drawing.dxf")
automation = Automation(dxf_ops)

# Perform operations
automation.auto_dimension_walls("WALL", "DIMENSIONS")
automation.rename_layers({"OLD": "NEW"})

# Save result
dxf_ops.save("output.dxf")

# Use AI for code generation
ai = AIAssistant()
code = ai.generate_ezdxf_code("create a grid of circles")
print(code)
```

## Tips and Best Practices

1. **Always specify output path** to avoid overwriting original files
2. **Check inventory first** before batch operations to understand the file structure
3. **Use layer mapping files** for complex rename operations
4. **Set OPENAI_API_KEY** as environment variable for AI features
5. **Test on sample files** before running on production drawings
6. **Back up original files** before batch processing
7. **Use descriptive layer names** for better AI understanding
8. **COM features require** AutoCAD to be running on Windows

## Troubleshooting

### AI features not working
```bash
# Install OpenAI package
pip install openai

# Set API key
export OPENAI_API_KEY="sk-..."  # Linux/Mac
set OPENAI_API_KEY=sk-...        # Windows CMD
$env:OPENAI_API_KEY="sk-..."    # Windows PowerShell
```

### COM features not available
```bash
# Install comtypes (Windows only)
pip install comtypes

# Make sure AutoCAD is running
# Check that you're on Windows
```

### DXF file errors
- Ensure the file is a valid DXF file
- Check that layers referenced exist in the file
- Use `--action inventory` to inspect the file structure
