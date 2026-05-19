"""
Automation tasks for repetitive CAD operations
Batch rename layers, set properties, auto-dimension, etc.
"""

import ezdxf
from typing import Dict, List, Optional, Tuple
import json
from pathlib import Path
from .dxf_operations import DXFOperations


class Automation:
    """Handle automated batch operations on DXF files"""

    def __init__(self, dxf_ops: DXFOperations):
        """Initialize with a DXFOperations instance"""
        self.dxf_ops = dxf_ops

    def rename_layers(self, mapping: Dict[str, str]) -> int:
        """
        Rename layers according to mapping dictionary

        Args:
            mapping: Dict mapping old layer names to new layer names

        Returns:
            Number of entities updated
        """
        if not self.dxf_ops.doc:
            raise ValueError("No DXF document loaded")

        doc = self.dxf_ops.doc
        entities_updated = 0
        layers_renamed = []

        # Rename the layers themselves and update all entities
        for old_name, new_name in mapping.items():
            if old_name not in [layer.dxf.name for layer in doc.layers]:
                print(f"⚠ Layer '{old_name}' not found, skipping")
                continue

            # Get or create the new layer
            if new_name not in [layer.dxf.name for layer in doc.layers]:
                new_layer = doc.layers.new(name=new_name)
                # Copy properties from old layer
                old_layer = doc.layers.get(old_name)
                new_layer.dxf.color = old_layer.dxf.color
                new_layer.dxf.linetype = old_layer.dxf.linetype
                if hasattr(old_layer.dxf, 'lineweight'):
                    new_layer.dxf.lineweight = old_layer.dxf.lineweight

            # Update all entities on the old layer
            msp = doc.modelspace()
            for entity in msp:
                if entity.dxf.layer == old_name:
                    entity.dxf.layer = new_name
                    entities_updated += 1

            # Remove old layer if it's now empty
            try:
                doc.layers.remove(old_name)
                layers_renamed.append(f"{old_name} → {new_name}")
            except Exception as e:
                print(f"⚠ Could not remove old layer '{old_name}': {e}")

        print(f"✓ Renamed {len(layers_renamed)} layers, updated {entities_updated} entities")
        for rename in layers_renamed:
            print(f"  {rename}")

        return entities_updated

    def rename_layers_from_file(self, mapping_file: str) -> int:
        """Load layer mapping from JSON file and rename"""
        with open(mapping_file, 'r') as f:
            mapping = json.load(f)
        return self.rename_layers(mapping)

    def set_layer_properties(self, layer_name: str, **properties) -> bool:
        """
        Set properties for a layer

        Args:
            layer_name: Name of the layer
            **properties: color, linetype, lineweight, plot, locked, frozen, off
        """
        if not self.dxf_ops.doc:
            raise ValueError("No DXF document loaded")

        doc = self.dxf_ops.doc

        if layer_name not in [layer.dxf.name for layer in doc.layers]:
            print(f"✗ Layer '{layer_name}' not found")
            return False

        layer = doc.layers.get(layer_name)

        # Set basic properties
        if 'color' in properties:
            layer.dxf.color = properties['color']
        if 'linetype' in properties:
            layer.dxf.linetype = properties['linetype']
        if 'lineweight' in properties:
            layer.dxf.lineweight = properties['lineweight']
        if 'plot' in properties:
            layer.dxf.plot = properties['plot']

        # Set state properties
        if 'locked' in properties:
            if properties['locked']:
                layer.lock()
            else:
                layer.unlock()
        if 'frozen' in properties:
            if properties['frozen']:
                layer.freeze()
            else:
                layer.thaw()
        if 'off' in properties:
            if properties['off']:
                layer.off()
            else:
                layer.on()

        print(f"✓ Updated properties for layer '{layer_name}'")
        return True

    def batch_set_properties(self, layer_properties: Dict[str, Dict]) -> int:
        """
        Set properties for multiple layers

        Args:
            layer_properties: Dict mapping layer names to their properties
        """
        count = 0
        for layer_name, props in layer_properties.items():
            if self.set_layer_properties(layer_name, **props):
                count += 1
        return count

    def auto_dimension_walls(self, layer_name: str = "WALL",
                            dimension_layer: str = "DIMENSIONS") -> int:
        """
        Automatically add dimensions to walls on specified layer

        Args:
            layer_name: Layer containing wall entities (typically lines)
            dimension_layer: Layer to place dimensions on

        Returns:
            Number of dimensions created
        """
        if not self.dxf_ops.doc:
            raise ValueError("No DXF document loaded")

        doc = self.dxf_ops.doc
        msp = doc.modelspace()

        # Create dimension layer if it doesn't exist
        if dimension_layer not in [layer.dxf.name for layer in doc.layers]:
            doc.layers.new(name=dimension_layer)

        # Get wall entities (lines, polylines, etc.)
        wall_entities = self.dxf_ops.get_entities_by_layer(layer_name)

        dimensions_created = 0

        for entity in wall_entities:
            # Handle LINE entities
            if entity.dxftype() == "LINE":
                start = entity.dxf.start
                end = entity.dxf.end

                # Calculate dimension offset (perpendicular to line)
                import math
                dx = end[0] - start[0]
                dy = end[1] - start[1]
                length = math.sqrt(dx*dx + dy*dy)

                if length < 0.001:  # Skip very short lines
                    continue

                # Perpendicular offset (normalized)
                offset = 200  # Offset distance in drawing units
                perp_x = -dy / length * offset
                perp_y = dx / length * offset

                # Create dimension
                dim_point = (start[0] + perp_x, start[1] + perp_y, start[2] if len(start) > 2 else 0)

                try:
                    dim = msp.add_linear_dim(
                        base=dim_point,
                        p1=start,
                        p2=end,
                        dimstyle="EZDXF",
                    )
                    dim.dxf.layer = dimension_layer
                    dimensions_created += 1
                except Exception as e:
                    print(f"⚠ Could not create dimension: {e}")
                    continue

            # Handle LWPOLYLINE entities
            elif entity.dxftype() == "LWPOLYLINE":
                points = list(entity.get_points())
                # Create dimensions between consecutive points
                for i in range(len(points) - 1):
                    p1 = points[i]
                    p2 = points[i + 1]

                    # Similar logic as LINE
                    import math
                    dx = p2[0] - p1[0]
                    dy = p2[1] - p1[1]
                    length = math.sqrt(dx*dx + dy*dy)

                    if length < 0.001:
                        continue

                    offset = 200
                    perp_x = -dy / length * offset
                    perp_y = dx / length * offset

                    dim_point = (p1[0] + perp_x, p1[1] + perp_y, 0)

                    try:
                        dim = msp.add_linear_dim(
                            base=dim_point,
                            p1=(p1[0], p1[1], 0),
                            p2=(p2[0], p2[1], 0),
                            dimstyle="EZDXF",
                        )
                        dim.dxf.layer = dimension_layer
                        dimensions_created += 1
                    except Exception as e:
                        continue

        print(f"✓ Created {dimensions_created} dimensions on layer '{dimension_layer}'")
        return dimensions_created

    def batch_change_color(self, layer_name: str, color: int) -> int:
        """Change color for all entities on a layer"""
        if not self.dxf_ops.doc:
            raise ValueError("No DXF document loaded")

        entities = self.dxf_ops.get_entities_by_layer(layer_name)
        count = 0

        for entity in entities:
            entity.dxf.color = color
            count += 1

        print(f"✓ Changed color to {color} for {count} entities on layer '{layer_name}'")
        return count

    def delete_layer_contents(self, layer_name: str) -> int:
        """Delete all entities on a specific layer"""
        if not self.dxf_ops.doc:
            raise ValueError("No DXF document loaded")

        msp = self.dxf_ops.doc.modelspace()
        entities = self.dxf_ops.get_entities_by_layer(layer_name)
        count = len(entities)

        for entity in entities:
            msp.delete_entity(entity)

        print(f"✓ Deleted {count} entities from layer '{layer_name}'")
        return count
