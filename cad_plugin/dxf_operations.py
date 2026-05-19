"""
DXF file operations using ezdxf library
Read, write, and manipulate DXF files without requiring AutoCAD installation
"""

import ezdxf
from pathlib import Path
from typing import Dict, List, Optional, Any
import json


class DXFOperations:
    """Handle DXF file operations"""

    def __init__(self, dxf_path: Optional[str] = None):
        """Initialize with optional DXF file path"""
        self.dxf_path = dxf_path
        self.doc = None
        if dxf_path:
            self.load(dxf_path)

    def load(self, dxf_path: str):
        """Load a DXF file"""
        try:
            self.dxf_path = dxf_path
            self.doc = ezdxf.readfile(dxf_path)
            print(f"✓ Loaded DXF file: {dxf_path}")
            return self.doc
        except IOError as e:
            print(f"✗ Error loading DXF file: {e}")
            raise
        except ezdxf.DXFStructureError as e:
            print(f"✗ Invalid DXF file structure: {e}")
            raise

    def create_new(self, dxf_version: str = "R2010"):
        """Create a new DXF document"""
        self.doc = ezdxf.new(dxf_version)
        print(f"✓ Created new DXF document (version: {dxf_version})")
        return self.doc

    def save(self, output_path: str):
        """Save the current DXF document"""
        if not self.doc:
            raise ValueError("No DXF document loaded")

        try:
            self.doc.saveas(output_path)
            print(f"✓ Saved DXF file: {output_path}")
        except IOError as e:
            print(f"✗ Error saving DXF file: {e}")
            raise

    def get_layers(self) -> List[str]:
        """Get all layer names from the document"""
        if not self.doc:
            raise ValueError("No DXF document loaded")

        layers = [layer.dxf.name for layer in self.doc.layers]
        return layers

    def get_layer_info(self) -> Dict[str, Dict[str, Any]]:
        """Get detailed information about all layers"""
        if not self.doc:
            raise ValueError("No DXF document loaded")

        layer_info = {}
        for layer in self.doc.layers:
            layer_info[layer.dxf.name] = {
                "color": layer.dxf.color,
                "linetype": layer.dxf.linetype,
                "lineweight": getattr(layer.dxf, "lineweight", None),
                "plot": getattr(layer.dxf, "plot", True),
                "locked": layer.is_locked(),
                "frozen": layer.is_frozen(),
                "off": layer.is_off(),
            }
        return layer_info

    def get_entities_by_layer(self, layer_name: str) -> List:
        """Get all entities on a specific layer"""
        if not self.doc:
            raise ValueError("No DXF document loaded")

        msp = self.doc.modelspace()
        entities = [e for e in msp if e.dxf.layer == layer_name]
        return entities

    def get_entity_counts(self) -> Dict[str, int]:
        """Get count of entities by type"""
        if not self.doc:
            raise ValueError("No DXF document loaded")

        msp = self.doc.modelspace()
        counts = {}
        for entity in msp:
            entity_type = entity.dxftype()
            counts[entity_type] = counts.get(entity_type, 0) + 1
        return counts

    def inventory(self) -> Dict[str, Any]:
        """Generate a complete inventory of the DXF file"""
        if not self.doc:
            raise ValueError("No DXF document loaded")

        inventory = {
            "file": self.dxf_path,
            "dxf_version": self.doc.dxfversion,
            "layers": self.get_layer_info(),
            "entity_counts": self.get_entity_counts(),
            "total_entities": len(list(self.doc.modelspace())),
        }

        return inventory

    def print_inventory(self):
        """Print a formatted inventory to console"""
        inv = self.inventory()

        print("\n" + "=" * 60)
        print(f"DXF FILE INVENTORY: {inv['file']}")
        print("=" * 60)
        print(f"DXF Version: {inv['dxf_version']}")
        print(f"Total Entities: {inv['total_entities']}")

        print("\n--- LAYERS ---")
        for layer_name, info in inv['layers'].items():
            status = []
            if info['locked']:
                status.append("LOCKED")
            if info['frozen']:
                status.append("FROZEN")
            if info['off']:
                status.append("OFF")
            status_str = f" [{', '.join(status)}]" if status else ""
            print(f"  {layer_name}: Color={info['color']}, Linetype={info['linetype']}{status_str}")

        print("\n--- ENTITY COUNTS ---")
        for entity_type, count in sorted(inv['entity_counts'].items()):
            print(f"  {entity_type}: {count}")

        print("=" * 60 + "\n")
