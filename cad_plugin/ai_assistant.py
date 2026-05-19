"""
AI Assistant for natural language CAD commands
Uses OpenAI API to translate natural language to ezdxf/AutoLISP commands
"""

import os
from typing import Optional, Dict, Any
import json


class AIAssistant:
    """AI-powered assistant for CAD operations"""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize AI assistant

        Args:
            api_key: OpenAI API key (or reads from OPENAI_API_KEY env var)
        """
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.client = None

        if self.api_key:
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=self.api_key)
                print("✓ OpenAI client initialized")
            except ImportError:
                print("⚠ openai package not installed. Install with: pip install openai")
                self.client = None
        else:
            print("⚠ OPENAI_API_KEY not set. AI features will not be available.")

    def is_available(self) -> bool:
        """Check if AI assistant is available"""
        return self.client is not None

    def generate_ezdxf_code(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> str:
        """
        Generate ezdxf Python code from natural language prompt

        Args:
            prompt: Natural language description of desired operation
            context: Optional context about the DXF file (layers, entities, etc.)

        Returns:
            Generated Python code using ezdxf
        """
        if not self.is_available():
            return "# Error: AI assistant not available (missing API key or openai package)"

        context_str = ""
        if context:
            context_str = f"\n\nContext about the DXF file:\n{json.dumps(context, indent=2)}"

        system_prompt = """You are an expert in AutoCAD, DXF files, and the ezdxf Python library.
Generate clean, working Python code using ezdxf to accomplish the user's request.
The code should be complete and executable. Use best practices and include error handling.
Assume the DXF document is already loaded as 'doc' and modelspace as 'msp = doc.modelspace()'.
Only output Python code, no explanations."""

        user_prompt = f"""Generate ezdxf Python code for this task:
{prompt}{context_str}

Code:"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.2,
                max_tokens=1500
            )

            code = response.choices[0].message.content.strip()

            # Remove markdown code blocks if present
            if code.startswith("```python"):
                code = code[9:]
            if code.startswith("```"):
                code = code[3:]
            if code.endswith("```"):
                code = code[:-3]

            return code.strip()

        except Exception as e:
            return f"# Error generating code: {str(e)}"

    def generate_autolisp_code(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> str:
        """
        Generate AutoLISP code from natural language prompt

        Args:
            prompt: Natural language description of desired operation
            context: Optional context about the drawing

        Returns:
            Generated AutoLISP code
        """
        if not self.is_available():
            return "; Error: AI assistant not available (missing API key or openai package)"

        context_str = ""
        if context:
            context_str = f"\n\nContext:\n{json.dumps(context, indent=2)}"

        system_prompt = """You are an expert in AutoCAD and AutoLISP programming.
Generate clean, working AutoLISP code to accomplish the user's request.
The code should be complete and follow AutoLISP best practices.
Only output AutoLISP code, no explanations."""

        user_prompt = f"""Generate AutoLISP code for this task:
{prompt}{context_str}

Code:"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.2,
                max_tokens=1500
            )

            code = response.choices[0].message.content.strip()

            # Remove markdown code blocks if present
            if code.startswith("```lisp") or code.startswith("```autolisp"):
                code = '\n'.join(code.split('\n')[1:])
            if code.startswith("```"):
                code = code[3:]
            if code.endswith("```"):
                code = code[:-3]

            return code.strip()

        except Exception as e:
            return f"; Error generating code: {str(e)}"

    def explain_command(self, prompt: str, output_format: str = "ezdxf") -> Dict[str, Any]:
        """
        Explain what the command will do and suggest code

        Args:
            prompt: Natural language command
            output_format: Either "ezdxf" or "autolisp"

        Returns:
            Dict with explanation and code
        """
        if not self.is_available():
            return {
                "explanation": "AI assistant not available",
                "code": "",
                "warnings": ["OPENAI_API_KEY not set or openai package not installed"]
            }

        system_prompt = """You are an expert CAD assistant. Analyze the user's request and provide:
1. A clear explanation of what will be done
2. Any warnings or considerations
3. The appropriate code (ezdxf Python or AutoLISP based on request)

Respond in JSON format with keys: explanation, warnings (array), code"""

        user_prompt = f"""Task: {prompt}
Output format: {output_format}

Analyze this request and provide explanation, warnings, and code."""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,
                max_tokens=2000
            )

            content = response.choices[0].message.content.strip()

            # Try to parse as JSON
            try:
                result = json.loads(content)
            except json.JSONDecodeError:
                # Fallback if not valid JSON
                result = {
                    "explanation": content,
                    "warnings": [],
                    "code": ""
                }

            return result

        except Exception as e:
            return {
                "explanation": "Error communicating with AI",
                "code": "",
                "warnings": [str(e)]
            }

    def interactive_mode(self):
        """Start an interactive AI assistant session"""
        if not self.is_available():
            print("✗ AI assistant not available. Please set OPENAI_API_KEY environment variable.")
            return

        print("\n" + "=" * 60)
        print("CAD AI ASSISTANT - Interactive Mode")
        print("=" * 60)
        print("Type your requests in natural language.")
        print("Commands: 'exit' to quit, 'ezdxf' or 'autolisp' to set output format")
        print("=" * 60 + "\n")

        output_format = "ezdxf"

        while True:
            try:
                user_input = input(f"[{output_format}] > ").strip()

                if not user_input:
                    continue

                if user_input.lower() in ['exit', 'quit', 'q']:
                    print("Goodbye!")
                    break

                if user_input.lower() == 'ezdxf':
                    output_format = 'ezdxf'
                    print("✓ Output format set to: ezdxf (Python)")
                    continue

                if user_input.lower() == 'autolisp':
                    output_format = 'autolisp'
                    print("✓ Output format set to: AutoLISP")
                    continue

                # Generate code
                print("\n🤖 Generating code...\n")

                if output_format == 'ezdxf':
                    code = self.generate_ezdxf_code(user_input)
                else:
                    code = self.generate_autolisp_code(user_input)

                print(code)
                print()

            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                print(f"✗ Error: {e}\n")
