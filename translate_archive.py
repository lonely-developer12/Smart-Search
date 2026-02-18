"""
Archive Translation Utility
Automatically translates all JSON topic files in the data/ directory
to a target language (default: Croatian - 'hr')
Useful for supporting multiple languages in the knowledge base
"""

import os
import json
from core.translation.translator import Translator


def translate_archive():
    """
    Scan the 'data/' directory and translate all JSON files to the target language.
    Skips files that have already been translated.
    Preserves formulas and metadata while translating descriptions, summaries, etc.
    """
    data_dir = "data"
    # Initialize translator with target language (Croatian by default)
    translator = Translator(target_lang="hr")

    if not os.path.exists(data_dir):
        print("📁 Data directory not found.")
        return

    print("🔍 Scanning archive for content to translate...")

    # Walk through all directories and files in data/
    for root, _, files in os.walk(data_dir):
        for f in files:
            if f.endswith(".json"):
                path = os.path.join(root, f)
                try:
                    # Load JSON file
                    with open(path, "r", encoding="utf-8") as file:
                        package = json.load(file)

                    # Check if already translated by looking at language metadata
                    lang = package.get("metadata", {}).get("language") or package.get(
                        "source", {}
                    ).get("language")

                    # Skip if already in target language
                    if lang == "hr":
                        print(f"✅ Skipping {f} (already in Croatian)")
                        continue

                    # Translate the package content
                    print(f"🌍 Translating {f}...")
                    translated_package = translator.translate_package(package)

                    # Save translated version back to file
                    with open(path, "w", encoding="utf-8") as file:
                        json.dump(
                            translated_package, file, indent=2, ensure_ascii=False
                        )

                    print(f"✨ Successfully translated {f}")

                except Exception as e:
                    print(f"❌ Error translating {f}: {e}")


if __name__ == "__main__":
    translate_archive()
