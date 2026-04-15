#!/usr/bin/env python3
"""
Project Root Cleanup Script
Consolidates root directory files into proper subdirectories
"""

import os
import shutil
from pathlib import Path
from datetime import datetime


class ProjectCleaner:
    """Clean and organize project structure"""

    def __init__(self, project_root: Path):
        self.root = project_root
        self.archive_dir = self.root / "archive" / "legacy_docs"
        self.docs_dir = self.root / "docs"
        self.backup_dir = self.root / "archive" / \
            f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        # Files to keep in root
        self.essential_root_files = {
            'README.md',              # Main documentation
            'LICENSE',                # License file
            'VERSION',                # Version info
            'requirements.txt',       # Python dependencies
            'setup.py',               # Installation script
            'pyproject.toml',         # Modern Python config
            '.gitignore',             # Git config
            'multimedia-ppa-manager',  # Main executable
        }

        # Files to archive (legacy/redundant)
        self.files_to_archive = [
            'COMPLETION_SUMMARY.md',
            'DEPLOYMENT_CHECKLIST.md',
            'DEPLOYMENT_COMPLETE.md',
            'EXECUTIVE_SUMMARY.md',
            'PHASE_4_DELIVERABLES.md',
            'PHASE_4_VALIDATION_COMPLETE.md',
            'FINAL_COMPLETION_REPORT.md',
            'PRODUCTION_VALIDATION_REPORT.md',
            'WSL_DEPLOYMENT_DOCUMENTATION_INDEX.md',
            'WSL_PRODUCTION_DEPLOYMENT_REPORT.md',
            'DOCUMENTATION_INDEX.md',
            'elevated_system_deployment.sh',
            'elevated_system_deployment_phase2.sh',
            'apt-packages.txt',  # Duplicate of config/apt_packages.txt
        ]

        # Files to move to docs/
        self.files_to_docs = [
            'PRODUCTION_READINESS_PLAN.md',
            'PRODUCTION_READY_FINAL_SUMMARY.md',
            'EXECUTIVE_SUMMARY_PRODUCTION_READINESS.md',
            'QUICK_REFERENCE_PRODUCTION_READINESS.md',
            'WSL_QUICK_START.md',
        ]

        # Keep PROJECT_SPEC_PROMPT.md in root as it's a template

    def create_directories(self):
        """Create necessary directories"""
        print("Creating directory structure...")
        self.archive_dir.mkdir(parents=True, exist_ok=True)
        self.docs_dir.mkdir(parents=True, exist_ok=True)
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        print(f"  [OK] Directories created")

    def backup_file(self, file_path: Path):
        """Backup file before moving"""
        if file_path.exists():
            backup_path = self.backup_dir / file_path.name
            shutil.copy2(file_path, backup_path)

    def archive_files(self):
        """Archive legacy files"""
        print("\nArchiving legacy files...")
        archived = 0
        for filename in self.files_to_archive:
            file_path = self.root / filename
            if file_path.exists():
                self.backup_file(file_path)
                dest = self.archive_dir / filename
                shutil.move(str(file_path), str(dest))
                print(f"  [OK] Archived: {filename}")
                archived += 1
        print(f"  [STATS] {archived} files archived")
        return archived

    def move_to_docs(self):
        """Move production docs to docs/"""
        print("\nMoving production docs to docs/...")
        moved = 0
        for filename in self.files_to_docs:
            file_path = self.root / filename
            if file_path.exists():
                self.backup_file(file_path)
                dest = self.docs_dir / filename
                shutil.move(str(file_path), str(dest))
                print(f"  [OK] Moved to docs/: {filename}")
                moved += 1
        print(f"  [STATS] {moved} files moved to docs/")
        return moved

    def list_root_files(self):
        """List remaining root files"""
        print("\nRemaining root files:")
        root_files = [f for f in self.root.iterdir()
                      if f.is_file() and not f.name.startswith('.')]
        for f in sorted(root_files):
            if f.name in self.essential_root_files:
                print(f"  [KEEP] {f.name}")
            else:
                print(f"  [REVIEW] {f.name}")
        return len(root_files)

    def create_archive_index(self):
        """Create index of archived files"""
        print("\nCreating archive index...")
        index_path = self.archive_dir / "ARCHIVE_INDEX.md"

        content = f"""# Archive Index

**Archive Date**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Reason**: Project cleanup and consolidation

## Archived Files

These files were moved from the project root to archive as they represent
legacy documentation from previous development phases.

### Legacy Documentation
"""

        for filename in sorted(self.files_to_archive):
            file_path = self.archive_dir / filename
            if file_path.exists():
                size = file_path.stat().st_size
                content += f"- `{filename}` ({size:,} bytes)\n"

        content += """
## Location

All archived files are stored in: `archive/legacy_docs/`

## Backup

A backup of all moved files is stored in: `archive/backup_[timestamp]/`

## Notes

These files document the development history and various project phases.
They are preserved for reference but are no longer actively maintained.

For current documentation, see:
- `README.md` - Main documentation
- `docs/` - Active documentation directory
- `PROJECT_SPEC_PROMPT.md` - Project specification template
"""

        index_path.write_text(content, encoding='utf-8')
        print(f"  [OK] Created: {index_path}")

    def update_readme(self):
        """Update README with new structure"""
        print("\nUpdating README.md...")
        readme_path = self.root / "README.md"

        if readme_path.exists():
            content = readme_path.read_text(encoding='utf-8')

            # Check if structure section exists
            if "## Project Structure" not in content:
                structure_section = """

## Project Structure

```
multimedia-ppa-manager/
├── README.md                    # This file
├── LICENSE                      # MIT License
├── VERSION                      # Version information
├── PROJECT_SPEC_PROMPT.md       # Project specification template
├── requirements.txt             # Python dependencies
├── setup.py                     # Installation script
├── pyproject.toml              # Modern Python configuration
├── multimedia-ppa-manager      # Main executable
│
├── src/                        # Source code
│   ├── cli/                   # Command-line interface
│   ├── core/                  # Core business logic
│   ├── integrations/          # GUI integrations
│   └── utils/                 # Utility functions
│
├── tests/                      # Test suite
│   └── test_*.py              # Unit tests
│
├── config/                     # Configuration files
│   └── *.yaml                 # YAML configurations
│
├── docs/                       # Documentation
│   ├── MANUAL_TESTING_GUIDE.md
│   ├── FULL_INSTALLATION_GUIDE.md
│   └── *.md                   # Other guides
│
├── scripts/                    # Utility scripts
│   ├── full_install.py        # Cross-platform installer
│   └── *.py                   # Other utilities
│
└── archive/                    # Legacy files
    ├── legacy_docs/           # Archived documentation
    └── backup_*/              # Backup snapshots
```

## Documentation

- **[README.md](README.md)** - Start here
- **[docs/MANUAL_TESTING_GUIDE.md](docs/MANUAL_TESTING_GUIDE.md)** - Testing procedures
- **[docs/FULL_INSTALLATION_GUIDE.md](docs/FULL_INSTALLATION_GUIDE.md)** - Installation guide
- **[PROJECT_SPEC_PROMPT.md](PROJECT_SPEC_PROMPT.md)** - Project specification
"""
                # Append to end of README
                content += structure_section
                readme_path.write_text(content, encoding='utf-8')
                print(f"  [OK] Updated README.md with project structure")
        else:
            print(f"  [WARN] README.md not found")

    def cleanup(self):
        """Main cleanup process"""
        print("=" * 70)
        print("Project Root Cleanup - Starting")
        print("=" * 70)

        # Create directories
        self.create_directories()

        # Archive legacy files
        archived = self.archive_files()

        # Move production docs
        moved = self.move_to_docs()

        # Create archive index
        self.create_archive_index()

        # Update README
        self.update_readme()

        # List remaining files
        remaining = self.list_root_files()

        # Summary
        print("\n" + "=" * 70)
        print("Cleanup Summary")
        print("=" * 70)
        print(f"Files archived: {archived}")
        print(f"Files moved to docs/: {moved}")
        print(f"Remaining root files: {remaining}")
        print(f"Backup location: {self.backup_dir}")
        print(f"Archive location: {self.archive_dir}")
        print("=" * 70)
        print("[SUCCESS] Project cleanup complete!")
        print("=" * 70)


def main():
    """Main entry point"""
    project_root = Path(__file__).parent.parent
    cleaner = ProjectCleaner(project_root)
    cleaner.cleanup()


if __name__ == '__main__':
    main()
