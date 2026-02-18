#!/usr/bin/env python3
"""
Formula Viewer - Simple CLI Tool for Browsing Local Knowledge Base
Reads JSON files from data/ directory and displays formulas, variables, and explanations
Useful for testing and exploring cached topic data during development
"""

import json
import os
from pathlib import Path


def find_json_files():
    """
    Recursively scan the 'data/' directory for all JSON files.
    Returns: List of Path objects pointing to JSON files found
    """
    data_dir = Path("data")
    if not data_dir.exists():
        print("❌ 'data' folder not found!")
        return []

    json_files = list(data_dir.rglob("*.json"))
    return json_files


def display_formula(formula, index):
    """
    Display a single formula with all its metadata in formatted output.
    Shows LaTeX, readable form, variables, explanation, and example.

    Args:
        formula: Dictionary containing formula data (latex, variables, etc.)
        index: Formula sequence number for display
    """
    print(f"\n{'='*60}")
    print(f"  FORMULA {index}")
    print("=" * 60)

    # Display the LaTeX formula
    latex = formula.get("latex", "N/A")
    print(f"\n📐 LaTeX:")
    print(f"   {latex}")

    # Convert LaTeX to human-readable form by replacing common symbols
    readable = latex
    readable = readable.replace("\\times", "×")  # Multiplication sign
    readable = readable.replace("\\cdot", "·")  # Dot product
    readable = readable.replace("\\frac", "Bruch")  # Fraction (German word)
    readable = readable.replace("\\sqrt", "√")  # Square root
    readable = readable.replace("^2", "²")  # Superscript 2
    readable = readable.replace("^3", "³")  # Superscript 3
    readable = readable.replace("\\pi", "π")  # Pi symbol

    print(f"\n📝 Readable:")
    print(f"   {readable}")

    # Display formula ID if available
    formula_id = formula.get("id", "")
    if formula_id:
        print(f"\n🆔 ID: {formula_id}")

    # Display formuladescription (remove comment markers)
    description = formula.get("description", "")
    if description and description != "// Mathematical Identity":
        # Remove // comment markers
        description = description.replace("//", "").strip()
        if description and description != "Mathematical Identity":
            print(f"\n📋 Description:")
            print(f"   {description}")

    # Display confidence metric
    confidence = formula.get("confidence", 0)
    if confidence > 0:
        stars = "⭐" * int(confidence * 5)
        print(f"\n✨ Confidence: {stars} ({confidence:.1%})")

    # Display variables and their meanings
    variables = formula.get("variables", {})
    if variables:
        print(f"\n📊 Variables:")
        for var, desc in variables.items():
            print(f"   {var} = {desc}")

    # Display detailed explanation
    explanation = formula.get("explanation", "")
    if explanation:
        print(f"\n💡 Explanation:")
        # Wrap long text to fit terminal width
        words = explanation.split()
        line = "   "
        for word in words:
            if len(line + word) > 70:
                print(line)
                line = "   " + word + " "
            else:
                line += word + " "
        if line.strip():
            print(line)

    # Display practical example if available
    example = formula.get("example")
    if example:
        print(f"\n🎯 Example:")
        print(f"   {example.get('description', '')}")

        given = example.get("given", {})
        if given:
            print(f"\n   Given:")
            for key, value in given.items():
                print(f"     {key} = {value}")

        solution = example.get("solution", "")
        if solution:
            print(f"\n   Solution:")
            print(f"     {solution}")


def view_json_file(filepath):
    """
    Load and display the complete contents of a JSON topic file.
    Shows topic metadata, summary, all formulas, and available images.

    Args:
        filepath: Path to the JSON file to display
    """
    try:
        # Load JSON file
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Display header with topic and subject
        print("\n" + "█" * 60)
        print(f"  📚 {data.get('topic', 'Unknown Topic')}")
        print(f"  🎓 {data.get('subject', 'Unknown Subject')}")
        print("█" * 60)

        # Display summary if available
        summary = data.get("summary", "")
        if summary:
            print(f"\n📝 Summary:")
            print(f"   {summary[:200]}...")

        # Display all formulas
        formulas = data.get("formulas", [])

        if not formulas:
            print("\n⚠️  No formulas found in this file.")
            return

        print(f"\n🔢 Number of Formulas: {len(formulas)}")

        # Show each formula with index
        for i, formula in enumerate(formulas, 1):
            display_formula(formula, i)

        # Display images if available
        images = data.get("images", [])
        if images:
            print(f"\n{'='*60}")
            print(f"🖼️  Images: {len(images)}")
            print("=" * 60)

            # Show first 5 images with availability check
            for i, img in enumerate(images[:5], 1):
                if "local_path" in img:
                    exists = "✓" if Path(img["local_path"]).exists() else "✗"
                    print(f"   {exists} {img['local_path']}")
                elif "url" in img:
                    print(f"   🌐 {img['url'][:60]}...")

        print(f"\n{'='*60}\n")

    except Exception as e:
        print(f"❌ Error reading file: {e}")


def main():
    """
    Main CLI interface: present available JSON files and let user browse them.
    Interactive menu-driven interface for exploring the knowledge base.
    """
    print("\n" + "█" * 60)
    print("  📐 FORMULA VIEWER - Browse Local Knowledge Base")
    print("█" * 60)

    # Find all JSON files in data/ directory
    json_files = find_json_files()

    if not json_files:
        print("\n❌ No JSON files found!")
        print("   Run 'python main.py' first to create data files.")
        return

    print(f"\n✓ Found {len(json_files)} files\n")

    # Display numbered list of available files
    for i, file in enumerate(json_files, 1):
        print(f"  {i}. {file.name} ({file.parent.name}/)")

    # Display menu options
    print(f"\n  0. Show all files")
    print()

    try:
        # Prompt user for selection
        choice = input("Choose a file (0-{}): ".format(len(json_files)))

        if not choice:
            choice = "1"

        choice = int(choice)

        if choice == 0:
            # Show all files sequentially
            for file in json_files:
                view_json_file(file)
                input("\nPress Enter for next file...")
        elif 1 <= choice <= len(json_files):
            # Show selected file
            view_json_file(json_files[choice - 1])
        else:
            print("❌ Invalid selection")

    except (ValueError, KeyboardInterrupt):
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    main()
