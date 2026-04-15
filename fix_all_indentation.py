#!/usr/bin/env python3
"""
Fix ALL indentation errors in Python files by normalizing to 4-space indents
"""

import sys
from pathlib import Path
import re


def fix_file_indentation(file_path: Path) -> bool:
    """Fix indentation in a single Python file"""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        lines = content.split('\n')
        fixed_lines = []
        
        for i, line in enumerate(lines, 1):
            # Empty lines stay empty
            if not line.strip():
                fixed_lines.append('')
                continue
            
            # Get indentation
            stripped = line.lstrip()
            indent_chars = line[:len(line) - len(stripped)]
            
            # Convert tabs to spaces
            indent_chars = indent_chars.replace('\t', '    ')
            
            # Count spaces
            space_count = len(indent_chars)
            
            # If odd indentation, round to nearest multiple of 4
            if space_count > 0 and space_count % 4 != 0:
                # Round to nearest 4
                space_count = round(space_count / 4) * 4
            
            # Reconstruct line
            fixed_lines.append(' ' * space_count + stripped)
        
        # Write back
        new_content = '\n'.join(fixed_lines)
        
        # Only write if changed
        if new_content != content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            return True
        return False
        
    except Exception as e:
        print(f"[ERROR] {file_path.name}: {e}")
        return False


def main():
    """Fix all Python files"""
    base = Path(__file__).parent
    
    # Files with known indentation errors
    broken_files = [
        "scripts/enforce_proxy.py",
        "scripts/final_ascii_cleanup.py",
        "scripts/multimedia_ppa_manager.py",
        "scripts/remove_all_proxies.py",
        "scripts/remove_non_ascii.py",
        "src/cli/main_cli.py",
        "src/core/apt_manager_enhanced.py",
        "src/core/enhanced_repository_manager.py",
        "src/core/multi_package_manager.py",
        "src/core/multimedia_manager.py",
        "src/core/package_manager_bootstrap.py",
        "src/core/ppa_installer.py",
        "src/core/ppa_repository_catalog.py",
        "src/integrations/gui_tkinter.py",
        "src/integrations/web_interface.py",
        "src/utils/config_manager.py",
        "src/utils/portable.py",
        "tests/test_runner.py"
    ]
    
    fixed_count = 0
    for file_rel in broken_files:
        file_path = base / file_rel
        if file_path.exists():
            if fix_file_indentation(file_path):
                print(f"[FIXED] {file_rel}")
                fixed_count += 1
            else:
                print(f"[SKIP] {file_rel} (no changes)")
        else:
            print(f"[MISSING] {file_rel}")
    
    print(f"\n[SUMMARY] Fixed {fixed_count} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
