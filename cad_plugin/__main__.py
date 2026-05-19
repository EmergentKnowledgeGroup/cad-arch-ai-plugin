"""
CLI entry point for CAD Architecture AI Plugin
Supports various operations on DXF files with AI assistance
"""

import argparse
import sys
import os
from pathlib import Path
from .dxf_operations import DXFOperations
from .automation import Automation
from .ai_assistant import AIAssistant
from .autocad_com import AutoCADCOM
from .utils import (
    check_file_exists,
    ensure_dxf_extension,
    get_output_path,
    print_banner,
    print_error,
    print_success,
    print_info,
)


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="CAD Architecture AI Plugin - AutoCAD assistant for DXF operations",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Show inventory of a DXF file
  python -m cad_plugin --input drawing.dxf --action inventory

  # Auto-dimension walls
  python -m cad_plugin --input drawing.dxf --action auto-dimension --layer WALL --output result.dxf

  # Rename layers from mapping file
  python -m cad_plugin --input drawing.dxf --action rename-layers --map layers.json --output result.dxf

  # AI natural language command
  python -m cad_plugin ai 'add dimensions to all walls on layer WALL'

  # Interactive AI mode
  python -m cad_plugin ai --interactive
        """
    )

    # Main arguments
    parser.add_argument("--input", "-i", help="Input DXF file path")
    parser.add_argument("--output", "-o", help="Output DXF file path (optional)")
    parser.add_argument("--action", "-a", choices=[
        "inventory",
        "auto-dimension",
        "rename-layers",
        "set-properties",
        "change-color",
        "delete-layer"
    ], help="Action to perform")

    # Action-specific arguments
    parser.add_argument("--layer", "-l", help="Layer name for operations")
    parser.add_argument("--map", "-m", help="JSON file with layer mapping or properties")
    parser.add_argument("--color", "-c", type=int, help="Color index for color change")
    parser.add_argument("--dimension-layer", help="Layer for dimensions (default: DIMENSIONS)")

    # AI subcommand
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    ai_parser = subparsers.add_parser("ai", help="AI assistant mode")
    ai_parser.add_argument("prompt", nargs="?", help="Natural language prompt")
    ai_parser.add_argument("--interactive", "-i", action="store_true", help="Interactive mode")
    ai_parser.add_argument("--format", "-f", choices=["ezdxf", "autolisp"], default="ezdxf",
                          help="Output format (default: ezdxf)")
    ai_parser.add_argument("--input", help="Input DXF for context")

    # COM subcommand
    com_parser = subparsers.add_parser("com", help="AutoCAD COM automation (Windows only)")
    com_parser.add_argument("action", choices=["layers", "zoom-extents", "execute"],
                           help="COM action")
    com_parser.add_argument("--command", help="AutoCAD command to execute")

    args = parser.parse_args()

    # Handle AI command
    if args.command == "ai":
        handle_ai_command(args)
        return

    # Handle COM command
    if args.command == "com":
        handle_com_command(args)
        return

    # Validate input file for regular actions
    if not args.input:
        parser.error("--input is required for DXF operations")

    if not check_file_exists(args.input):
        print_error(f"Input file not found: {args.input}")
        sys.exit(1)

    # Perform action
    try:
        if args.action == "inventory":
            handle_inventory(args)
        elif args.action == "auto-dimension":
            handle_auto_dimension(args)
        elif args.action == "rename-layers":
            handle_rename_layers(args)
        elif args.action == "set-properties":
            handle_set_properties(args)
        elif args.action == "change-color":
            handle_change_color(args)
        elif args.action == "delete-layer":
            handle_delete_layer(args)
        else:
            parser.print_help()

    except Exception as e:
        print_error(f"Operation failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def handle_inventory(args):
    """Handle inventory action"""
    print_banner(f"DXF INVENTORY: {args.input}")
    dxf_ops = DXFOperations(args.input)
    dxf_ops.print_inventory()


def handle_auto_dimension(args):
    """Handle auto-dimension action"""
    if not args.layer:
        print_error("--layer is required for auto-dimension")
        sys.exit(1)

    print_banner(f"AUTO-DIMENSION: {args.input}")

    dxf_ops = DXFOperations(args.input)
    automation = Automation(dxf_ops)

    dimension_layer = args.dimension_layer or "DIMENSIONS"
    count = automation.auto_dimension_walls(args.layer, dimension_layer)

    output_path = get_output_path(args.input, args.output, "_dimensioned")
    dxf_ops.save(output_path)

    print_success(f"Created {count} dimensions")
    print_success(f"Saved to: {output_path}")


def handle_rename_layers(args):
    """Handle rename-layers action"""
    if not args.map:
        print_error("--map is required for rename-layers")
        sys.exit(1)

    if not check_file_exists(args.map):
        print_error(f"Mapping file not found: {args.map}")
        sys.exit(1)

    print_banner(f"RENAME LAYERS: {args.input}")

    dxf_ops = DXFOperations(args.input)
    automation = Automation(dxf_ops)

    count = automation.rename_layers_from_file(args.map)

    output_path = get_output_path(args.input, args.output, "_renamed")
    dxf_ops.save(output_path)

    print_success(f"Updated {count} entities")
    print_success(f"Saved to: {output_path}")


def handle_set_properties(args):
    """Handle set-properties action"""
    if not args.map:
        print_error("--map is required for set-properties")
        sys.exit(1)

    if not check_file_exists(args.map):
        print_error(f"Properties file not found: {args.map}")
        sys.exit(1)

    print_banner(f"SET LAYER PROPERTIES: {args.input}")

    import json
    with open(args.map, 'r') as f:
        properties = json.load(f)

    dxf_ops = DXFOperations(args.input)
    automation = Automation(dxf_ops)

    count = automation.batch_set_properties(properties)

    output_path = get_output_path(args.input, args.output, "_modified")
    dxf_ops.save(output_path)

    print_success(f"Updated {count} layers")
    print_success(f"Saved to: {output_path}")


def handle_change_color(args):
    """Handle change-color action"""
    if not args.layer:
        print_error("--layer is required for change-color")
        sys.exit(1)

    if args.color is None:
        print_error("--color is required for change-color")
        sys.exit(1)

    print_banner(f"CHANGE COLOR: {args.input}")

    dxf_ops = DXFOperations(args.input)
    automation = Automation(dxf_ops)

    count = automation.batch_change_color(args.layer, args.color)

    output_path = get_output_path(args.input, args.output, "_colored")
    dxf_ops.save(output_path)

    print_success(f"Changed {count} entities")
    print_success(f"Saved to: {output_path}")


def handle_delete_layer(args):
    """Handle delete-layer action"""
    if not args.layer:
        print_error("--layer is required for delete-layer")
        sys.exit(1)

    print_banner(f"DELETE LAYER: {args.input}")

    dxf_ops = DXFOperations(args.input)
    automation = Automation(dxf_ops)

    count = automation.delete_layer_contents(args.layer)

    output_path = get_output_path(args.input, args.output, "_cleaned")
    dxf_ops.save(output_path)

    print_success(f"Deleted {count} entities")
    print_success(f"Saved to: {output_path}")


def handle_ai_command(args):
    """Handle AI assistant command"""
    print_banner("CAD AI ASSISTANT")

    ai = AIAssistant()

    if not ai.is_available():
        print_error("AI assistant not available")
        print_info("Set OPENAI_API_KEY environment variable and install: pip install openai")
        sys.exit(1)

    if args.interactive:
        ai.interactive_mode()
        return

    if not args.prompt:
        print_error("Provide a prompt or use --interactive")
        sys.exit(1)

    # Get context if input file provided
    context = None
    if hasattr(args, 'input') and args.input and check_file_exists(args.input):
        dxf_ops = DXFOperations(args.input)
        context = dxf_ops.inventory()

    # Generate code
    print(f"🤖 Generating {args.format} code for: {args.prompt}\n")

    if args.format == "ezdxf":
        code = ai.generate_ezdxf_code(args.prompt, context)
    else:
        code = ai.generate_autolisp_code(args.prompt, context)

    print(code)
    print()


def handle_com_command(args):
    """Handle AutoCAD COM command"""
    print_banner("AutoCAD COM Automation")

    com = AutoCADCOM()

    if not com.is_available():
        print_error("AutoCAD COM not available")
        print_info("Make sure AutoCAD is running on Windows and comtypes is installed")
        sys.exit(1)

    if args.action == "layers":
        layers = com.get_layers()
        print("Layers in active AutoCAD document:")
        for layer in layers:
            print(f"  - {layer}")

    elif args.action == "zoom-extents":
        com.zoom_extents()

    elif args.action == "execute":
        if not args.command:
            print_error("--command is required for execute action")
            sys.exit(1)
        com.execute_command(args.command)


if __name__ == "__main__":
    main()
