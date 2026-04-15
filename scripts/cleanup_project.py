#!/usr/bin/env python3
"""
Project Cleanup Utility

Removes all clutter from the project:
- __pycache__ directories
- .pytest_cache directories
- .coverage files
- *.pyc, *.pyo files
- *.log files
- Temporary files
- Build artifacts
- Old documentation iterations

Ensures a clean, professional project structure.
"""

import os
import shutil
import logging
from pathlib import Path
from typing import List, Set

logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)


class ProjectCleaner:
    """Remove all clutter from project."""

    # Patterns to remove
    DIRECTORY_PATTERNS = [
        '__pycache__',
        '.pytest_cache',
        '.mypy_cache',
        '.tox',
        '.eggs',
        '*.egg-info',
        'build',
        'dist',
        '.venv',
        'venv',
    ]

    FILE_PATTERNS = [
        '*.pyc',
        '*.pyo',
        '*.pyd',
        '.coverage',
        '.coverage.*',
        'coverage.xml',
        'coverage.json',
        '*.log',
        '*.tmp',
        '*.bak',
        '*.swp',
        '*.swo',
        '*~',
        '.DS_Store',
        'Thumbs.db',
    ]

    # Documentation files to remove (iterative AI-generated summaries)
    DOCS_TO_REMOVE = [
        'ACTION_PLAN_EXECUTION_COMPLETE.md',
        'ACTION_PLAN.md',
        'PROGRESS_REPORT.md',
        'NEXT_SESSION_CHECKLIST.md',
        'IMPLEMENTATION_PLAN.md',
        'SPEC_APPLICATION_COMPLETE.md',
        'SPEC_APPLICATION_REPORT.md',
        'PROJECT_COMPLIANCE_REPORT.md',
        'SUMMARY_EXECUTIVE.md',
    ]

    def __init__(self, project_root: Path):
        """Initialize cleaner."""
        self.project_root = project_root
        self.removed_dirs: Set[Path] = set()
        self.removed_files: Set[Path] = set()
        self.total_size_freed = 0

    def clean_all(self, dry_run: bool = False) -> None:
        """
        Clean all clutter from project.

        Args:
            dry_run: If True, only show what would be removed
        """
        logger.info(f"Cleaning project: {self.project_root}")
        if dry_run:
            logger.info("[DRY RUN] No files will be deleted")

        # Clean directories
        self._clean_directories(dry_run)

        # Clean files
        self._clean_files(dry_run)

        # Clean documentation
        self._clean_documentation(dry_run)

        # Summary
        self._print_summary(dry_run)

    def _clean_directories(self, dry_run: bool) -> None:
        """Remove directory patterns."""
        logger.info("Cleaning directories...")

        for pattern in self.DIRECTORY_PATTERNS:
            for path in self.project_root.rglob(pattern):
                if path.is_dir():
                    size = self._get_dir_size(path)
                    self.total_size_freed += size

                    if dry_run:
                        logger.info(
                            f"[DRY RUN] Would remove: {path} ({
                                self._format_size(size)})")
                    else:
                        try:
                            shutil.rmtree(path)
                            self.removed_dirs.add(path)
                            logger.info(
                                f"[OK] Removed: {path} ({
                                    self._format_size(size)})")
                        except Exception as e:
                            logger.error(
                                f"[FAIL] Could not remove {path}: {e}")

    def _clean_files(self, dry_run: bool) -> None:
        """Remove file patterns."""
        logger.info("Cleaning files...")

        for pattern in self.FILE_PATTERNS:
            for path in self.project_root.rglob(pattern):
                if path.is_file():
                    size = path.stat().st_size
                    self.total_size_freed += size

                    if dry_run:
                        logger.info(
                            f"[DRY RUN] Would remove: {path} ({
                                self._format_size(size)})")
                    else:
                        try:
                            path.unlink()
                            self.removed_files.add(path)
                            logger.info(
                                f"[OK] Removed: {path} ({
                                    self._format_size(size)})")
                        except Exception as e:
                            logger.error(
                                f"[FAIL] Could not remove {path}: {e}")

    def _clean_documentation(self, dry_run: bool) -> None:
        """Remove redundant documentation."""
        logger.info("Cleaning documentation...")

        docs_dir = self.project_root / 'docs'
        if not docs_dir.exists():
            return

        for doc_file in self.DOCS_TO_REMOVE:
            path = docs_dir / doc_file
            if path.exists():
                size = path.stat().st_size
                self.total_size_freed += size

                if dry_run:
                    logger.info(
                        f"[DRY RUN] Would remove: {path} ({
                            self._format_size(size)})")
                else:
                    try:
                        # Move to archive instead of delete
                        archive_dir = self.project_root / 'archive' / 'legacy_docs'
                        archive_dir.mkdir(parents=True, exist_ok=True)

                        dest = archive_dir / doc_file
                        shutil.move(str(path), str(dest))
                        self.removed_files.add(path)
                        logger.info(f"[OK] Archived: {doc_file}")
                    except Exception as e:
                        logger.error(f"[FAIL] Could not archive {path}: {e}")

    def _get_dir_size(self, path: Path) -> int:
        """Calculate total size of directory."""
        total = 0
        try:
            for entry in path.rglob('*'):
                if entry.is_file():
                    total += entry.stat().st_size
        except Exception:
            pass
        return total

    def _format_size(self, size: int) -> str:
        """Format size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.2f} {unit}"
            size /= 1024.0
        return f"{size:.2f} TB"

    def _print_summary(self, dry_run: bool) -> None:
        """Print cleanup summary."""
        print("\n" + "=" * 60)
        print("CLEANUP SUMMARY")
        print("=" * 60)

        if dry_run:
            print("[DRY RUN MODE - No files were deleted]")

        print(f"Directories removed:  {len(self.removed_dirs)}")
        print(f"Files removed:        {len(self.removed_files)}")
        print(
            f"Total space freed:    {
                self._format_size(
                    self.total_size_freed)}")
        print("=" * 60)

        if not dry_run:
            print("\n[OK] Project cleanup complete!")


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description='Clean all clutter from the project',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Dry run (show what would be removed)
  python cleanup_project.py --dry-run

  # Actually remove clutter
  python cleanup_project.py

  # Specify project directory
  python cleanup_project.py --project-dir /path/to/project
        '''
    )

    parser.add_argument(
        '--project-dir',
        type=Path,
        default=Path(__file__).parent.parent,
        help='Project root directory (default: parent of script directory)'
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be removed without actually removing'
    )

    args = parser.parse_args()

    cleaner = ProjectCleaner(args.project_dir)
    cleaner.clean_all(dry_run=args.dry_run)


if __name__ == '__main__':
    main()
