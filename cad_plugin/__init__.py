"""
CAD Architecture AI Plugin
A Windows-ready AutoCAD AI assistant for DXF operations and automation
"""

__version__ = "0.1.0"
__author__ = "CAD Plugin Team"

from .dxf_operations import DXFOperations
from .automation import Automation
from .ai_assistant import AIAssistant

__all__ = ["DXFOperations", "Automation", "AIAssistant"]
