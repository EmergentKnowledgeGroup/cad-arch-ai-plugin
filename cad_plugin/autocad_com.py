"""
AutoCAD COM automation via comtypes (Windows only)
Optional feature with graceful fallback if AutoCAD is not available
"""

import sys
import os
from typing import Optional, Any


class AutoCADCOM:
    """Handle AutoCAD COM automation when available"""

    def __init__(self):
        """Initialize COM interface with graceful fallback"""
        self.acad = None
        self.doc = None
        self.available = False

        # Only attempt COM on Windows
        if sys.platform != "win32":
            print("ℹ AutoCAD COM automation only available on Windows")
            return

        try:
            import comtypes.client

            # Try to connect to running AutoCAD instance
            try:
                self.acad = comtypes.client.GetActiveObject("AutoCAD.Application")
                self.doc = self.acad.ActiveDocument
                self.available = True
                print(f"✓ Connected to AutoCAD {self.acad.Version}")
            except (OSError, AttributeError):
                print("ℹ AutoCAD not running or not installed")
                print("  COM automation features will not be available")

        except ImportError:
            print("ℹ comtypes package not installed")
            print("  Install with: pip install comtypes")

    def is_available(self) -> bool:
        """Check if AutoCAD COM is available"""
        return self.available

    def execute_command(self, command: str) -> bool:
        """
        Execute an AutoCAD command

        Args:
            command: AutoCAD command string

        Returns:
            True if successful
        """
        if not self.is_available():
            print("✗ AutoCAD COM not available")
            return False

        try:
            self.doc.SendCommand(command + "\n")
            print(f"✓ Executed command: {command}")
            return True
        except Exception as e:
            print(f"✗ Error executing command: {e}")
            return False

    def run_lisp(self, lisp_code: str) -> Any:
        """
        Run AutoLISP code in AutoCAD

        Args:
            lisp_code: AutoLISP code string

        Returns:
            Result from AutoLISP evaluation
        """
        if not self.is_available():
            print("✗ AutoCAD COM not available")
            return None

        try:
            result = self.doc.Utility.Eval(lisp_code)
            print(f"✓ Executed AutoLISP code")
            return result
        except Exception as e:
            print(f"✗ Error running AutoLISP: {e}")
            return None

    def get_layers(self):
        """Get all layers from active AutoCAD document"""
        if not self.is_available():
            return []

        try:
            layers = []
            for layer in self.doc.Layers:
                layers.append(layer.Name)
            return layers
        except Exception as e:
            print(f"✗ Error getting layers: {e}")
            return []

    def create_layer(self, layer_name: str, color: int = 7) -> bool:
        """
        Create a new layer in AutoCAD

        Args:
            layer_name: Name of the layer
            color: AutoCAD color index (default 7 = white)
        """
        if not self.is_available():
            return False

        try:
            layer = self.doc.Layers.Add(layer_name)
            layer.Color = color
            print(f"✓ Created layer: {layer_name}")
            return True
        except Exception as e:
            print(f"✗ Error creating layer: {e}")
            return False

    def set_current_layer(self, layer_name: str) -> bool:
        """Set the active layer in AutoCAD"""
        if not self.is_available():
            return False

        try:
            self.doc.ActiveLayer = self.doc.Layers.Item(layer_name)
            print(f"✓ Set active layer: {layer_name}")
            return True
        except Exception as e:
            print(f"✗ Error setting active layer: {e}")
            return False

    def zoom_extents(self) -> bool:
        """Zoom to extents in AutoCAD"""
        if not self.is_available():
            return False

        try:
            self.doc.SendCommand("._ZOOM _E\n")
            print("✓ Zoomed to extents")
            return True
        except Exception as e:
            print(f"✗ Error zooming: {e}")
            return False

    def save_document(self, filename: Optional[str] = None) -> bool:
        """
        Save the active AutoCAD document

        Args:
            filename: Optional filename (if None, saves to current name)
        """
        if not self.is_available():
            return False

        try:
            if filename:
                self.doc.SaveAs(filename)
                print(f"✓ Saved document as: {filename}")
            else:
                self.doc.Save()
                print("✓ Saved document")
            return True
        except Exception as e:
            print(f"✗ Error saving document: {e}")
            return False

    def close_document(self, save: bool = True) -> bool:
        """Close the active AutoCAD document"""
        if not self.is_available():
            return False

        try:
            self.doc.Close(save)
            print("✓ Closed document")
            return True
        except Exception as e:
            print(f"✗ Error closing document: {e}")
            return False
