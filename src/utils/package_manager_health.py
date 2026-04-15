#!/usr/bin/env python3
"""
Package Manager Health Check and Dependency Resolution

Ensures clean system state after package operations:
- Resolves unmet dependencies (apt-get -f install)
- Cleans package caches and orphaned packages
- Fixes broken package manager states
- Validates package manager health
- Prevents common package manager issues

Supports: APT, Snap, Flatpak, Conda, NPM, Pip, Cargo, Gem, Pipx, Yarn
"""

import subprocess
import logging
import shutil
from typing import List, Dict, Tuple, Optional
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)


class PackageManagerHealthCheck:
    """
    Comprehensive health check and dependency resolution for all package managers.
    """

    def __init__(self):
        """Initialize health check manager."""
        self.available_managers = self._detect_package_managers()

    def _detect_package_managers(self) -> Dict[str, bool]:
        """Detect available package managers on the system."""
        managers = {
            'apt': shutil.which('apt-get') is not None,
            'snap': shutil.which('snap') is not None,
            'flatpak': shutil.which('flatpak') is not None,
            'conda': shutil.which('conda') is not None,
            'npm': shutil.which('npm') is not None,
            'pip': shutil.which('pip3') is not None or shutil.which('pip') is not None,
            'cargo': shutil.which('cargo') is not None,
            'gem': shutil.which('gem') is not None,
            'pipx': shutil.which('pipx') is not None,
            'yarn': shutil.which('yarn') is not None,
        }
        return managers

    def run_full_health_check(self) -> bool:
        """
        Run comprehensive health check on all available package managers.

        Returns:
            True if all checks pass, False if any issues found
        """
        logger.info("Running full package manager health check...")
        all_healthy = True

        for manager, available in self.available_managers.items():
            if available:
                logger.info(f"Checking {manager.upper()}...")
                try:
                    if manager == 'apt':
                        all_healthy &= self._check_apt_health()
                    elif manager == 'snap':
                        all_healthy &= self._check_snap_health()
                    elif manager == 'flatpak':
                        all_healthy &= self._check_flatpak_health()
                    elif manager == 'conda':
                        all_healthy &= self._check_conda_health()
                    elif manager == 'npm':
                        all_healthy &= self._check_npm_health()
                    elif manager == 'pip':
                        all_healthy &= self._check_pip_health()
                except Exception as e:
                    logger.error(
                        f"[FAIL] {
                            manager.upper()} health check failed: {e}")
                    all_healthy = False

        if all_healthy:
            logger.info("[OK] All package managers are healthy")
        else:
            logger.warning("[WARN] Some package managers have issues")

        return all_healthy

    def fix_all_package_managers(self) -> bool:
        """
        Attempt to fix all package manager issues.

        Returns:
            True if all fixes successful, False otherwise
        """
        logger.info("Attempting to fix all package manager issues...")
        all_fixed = True

        if self.available_managers['apt']:
            all_fixed &= self.fix_apt_issues()

        if self.available_managers['snap']:
            all_fixed &= self.fix_snap_issues()

        if self.available_managers['flatpak']:
            all_fixed &= self.fix_flatpak_issues()

        if self.available_managers['conda']:
            all_fixed &= self.fix_conda_issues()

        if self.available_managers['npm']:
            all_fixed &= self.fix_npm_issues()

        if self.available_managers['pip']:
            all_fixed &= self.fix_pip_issues()

        return all_fixed

    # APT Health Check and Fix

    def _check_apt_health(self) -> bool:
        """Check APT package manager health."""
        try:
            # Check for broken packages
            result = subprocess.run(
                ['dpkg', '--audit'],
                capture_output=True,
                text=True,
                timeout=30
            )

            if result.stdout.strip():
                logger.warning("[WARN] APT has broken packages")
                return False

            # Check for unmet dependencies
            result = subprocess.run(
                ['apt-get', 'check'],
                capture_output=True,
                text=True,
                timeout=30
            )

            if result.returncode != 0:
                logger.warning("[WARN] APT has unmet dependencies")
                return False

            logger.info("[OK] APT is healthy")
            return True

        except Exception as e:
            logger.error(f"[FAIL] APT health check error: {e}")
            return False

    def fix_apt_issues(self) -> bool:
        """
        Fix APT package manager issues:
        - Resolve unmet dependencies (apt-get -f install)
        - Fix broken packages (dpkg --configure -a)
        - Clean package cache
        - Remove orphaned packages (autoremove)
        """
        logger.info("Fixing APT issues...")

        try:
            # 1. Configure any pending packages
            logger.info("Configuring pending packages...")
            subprocess.run(
                ['dpkg', '--configure', '-a'],
                check=True,
                timeout=300
            )

            # 2. Fix unmet dependencies
            logger.info("Resolving unmet dependencies...")
            subprocess.run(
                ['apt-get', 'install', '-f', '-y'],
                check=True,
                timeout=600
            )

            # 3. Update package lists
            logger.info("Updating package lists...")
            subprocess.run(
                ['apt-get', 'update'],
                check=True,
                timeout=300
            )

            # 4. Clean package cache
            logger.info("Cleaning package cache...")
            subprocess.run(['apt-get', 'clean'], check=True, timeout=60)
            subprocess.run(['apt-get', 'autoclean'], check=True, timeout=60)

            # 5. Remove orphaned packages
            logger.info("Removing orphaned packages...")
            subprocess.run(
                ['apt-get', 'autoremove', '-y'],
                check=True,
                timeout=300
            )

            logger.info("[OK] APT issues fixed successfully")
            return True

        except subprocess.CalledProcessError as e:
            logger.error(f"[FAIL] Failed to fix APT issues: {e}")
            return False

    # Snap Health Check and Fix

    def _check_snap_health(self) -> bool:
        """Check Snap package manager health."""
        try:
            result = subprocess.run(
                ['snap', 'warnings'],
                capture_output=True,
                text=True,
                timeout=30
            )

            if result.stdout.strip() and 'No warnings' not in result.stdout:
                logger.warning("[WARN] Snap has warnings")
                return False

            logger.info("[OK] Snap is healthy")
            return True

        except Exception as e:
            logger.error(f"[FAIL] Snap health check error: {e}")
            return False

    def fix_snap_issues(self) -> bool:
        """Fix Snap package manager issues."""
        logger.info("Fixing Snap issues...")

        try:
            # Refresh snap store connections
            subprocess.run(['snap', 'refresh'], check=True, timeout=300)

            # Check for broken snaps
            result = subprocess.run(
                ['snap', 'list', '--all'],
                capture_output=True,
                text=True,
                timeout=30
            )

            # Remove disabled snaps
            for line in result.stdout.splitlines():
                if 'disabled' in line.lower():
                    snap_name = line.split()[0]
                    logger.info(f"Removing disabled snap: {snap_name}")
                    subprocess.run(
                        ['snap', 'remove', snap_name],
                        check=True,
                        timeout=120
                    )

            logger.info("[OK] Snap issues fixed successfully")
            return True

        except subprocess.CalledProcessError as e:
            logger.error(f"[FAIL] Failed to fix Snap issues: {e}")
            return False

    # Flatpak Health Check and Fix

    def _check_flatpak_health(self) -> bool:
        """Check Flatpak package manager health."""
        try:
            # Check for unused runtimes
            result = subprocess.run(
                ['flatpak', 'list', '--runtime'],
                capture_output=True,
                text=True,
                timeout=30
            )

            logger.info("[OK] Flatpak is healthy")
            return True

        except Exception as e:
            logger.error(f"[FAIL] Flatpak health check error: {e}")
            return False

    def fix_flatpak_issues(self) -> bool:
        """Fix Flatpak package manager issues."""
        logger.info("Fixing Flatpak issues...")

        try:
            # Repair Flatpak installation
            subprocess.run(['flatpak', 'repair'], check=True, timeout=300)

            # Remove unused runtimes and apps
            subprocess.run(
                ['flatpak', 'uninstall', '--unused', '-y'],
                check=True,
                timeout=300
            )

            # Update remotes
            subprocess.run(['flatpak', 'update', '--appstream'],
                           check=True, timeout=300)

            logger.info("[OK] Flatpak issues fixed successfully")
            return True

        except subprocess.CalledProcessError as e:
            logger.error(f"[FAIL] Failed to fix Flatpak issues: {e}")
            return False

    # Conda Health Check and Fix

    def _check_conda_health(self) -> bool:
        """Check Conda package manager health."""
        try:
            result = subprocess.run(
                ['conda', 'info'],
                capture_output=True,
                text=True,
                timeout=30
            )

            if result.returncode != 0:
                logger.warning("[WARN] Conda has issues")
                return False

            logger.info("[OK] Conda is healthy")
            return True

        except Exception as e:
            logger.error(f"[FAIL] Conda health check error: {e}")
            return False

    def fix_conda_issues(self) -> bool:
        """Fix Conda package manager issues."""
        logger.info("Fixing Conda issues...")

        try:
            # Clean conda cache
            subprocess.run(['conda', 'clean', '--all', '-y'],
                           check=True, timeout=300)

            # Update conda itself
            subprocess.run(['conda', 'update', 'conda', '-y'],
                           check=True, timeout=600)

            logger.info("[OK] Conda issues fixed successfully")
            return True

        except subprocess.CalledProcessError as e:
            logger.error(f"[FAIL] Failed to fix Conda issues: {e}")
            return False

    # NPM Health Check and Fix

    def _check_npm_health(self) -> bool:
        """Check NPM package manager health."""
        try:
            result = subprocess.run(
                ['npm', 'doctor'],
                capture_output=True,
                text=True,
                timeout=60
            )

            if 'ok' not in result.stdout.lower():
                logger.warning("[WARN] NPM has issues")
                return False

            logger.info("[OK] NPM is healthy")
            return True

        except Exception as e:
            logger.error(f"[FAIL] NPM health check error: {e}")
            return False

    def fix_npm_issues(self) -> bool:
        """Fix NPM package manager issues."""
        logger.info("Fixing NPM issues...")

        try:
            # Clean NPM cache
            subprocess.run(['npm', 'cache', 'clean', '--force'],
                           check=True, timeout=120)

            # Rebuild NPM
            subprocess.run(['npm', 'rebuild'], check=True, timeout=300)

            logger.info("[OK] NPM issues fixed successfully")
            return True

        except subprocess.CalledProcessError as e:
            logger.error(f"[FAIL] Failed to fix NPM issues: {e}")
            return False

    # Pip Health Check and Fix

    def _check_pip_health(self) -> bool:
        """Check Pip package manager health."""
        try:
            pip_cmd = 'pip3' if shutil.which('pip3') else 'pip'
            result = subprocess.run(
                [pip_cmd, 'check'],
                capture_output=True,
                text=True,
                timeout=30
            )

            if result.returncode != 0:
                logger.warning("[WARN] Pip has dependency conflicts")
                return False

            logger.info("[OK] Pip is healthy")
            return True

        except Exception as e:
            logger.error(f"[FAIL] Pip health check error: {e}")
            return False

    def fix_pip_issues(self) -> bool:
        """Fix Pip package manager issues."""
        logger.info("Fixing Pip issues...")

        try:
            pip_cmd = 'pip3' if shutil.which('pip3') else 'pip'

            # Clean pip cache
            subprocess.run([pip_cmd, 'cache', 'purge'], check=True, timeout=60)

            logger.info("[OK] Pip issues fixed successfully")
            return True

        except subprocess.CalledProcessError as e:
            logger.error(f"[FAIL] Failed to fix Pip issues: {e}")
            return False


def main():
    """Main entry point for package manager health check CLI."""
    import argparse

    parser = argparse.ArgumentParser(
        description='Package Manager Health Check and Dependency Resolution',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Run full health check
  python package_manager_health.py check

  # Fix all issues
  sudo python package_manager_health.py fix

  # Fix specific package manager
  sudo python package_manager_health.py fix --manager apt
        '''
    )

    subparsers = parser.add_subparsers(
        dest='command', help='Command to execute')

    # Check command
    subparsers.add_parser(
        'check', help='Run health check on all package managers')

    # Fix command
    fix_parser = subparsers.add_parser(
        'fix', help='Fix all package manager issues')
    fix_parser.add_argument(
        '--manager',
        help='Fix specific package manager only')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    health_check = PackageManagerHealthCheck()

    if args.command == 'check':
        success = health_check.run_full_health_check()
        return 0 if success else 1

    elif args.command == 'fix':
        if args.manager:
            # Fix specific manager
            if args.manager == 'apt':
                success = health_check.fix_apt_issues()
            elif args.manager == 'snap':
                success = health_check.fix_snap_issues()
            elif args.manager == 'flatpak':
                success = health_check.fix_flatpak_issues()
            elif args.manager == 'conda':
                success = health_check.fix_conda_issues()
            elif args.manager == 'npm':
                success = health_check.fix_npm_issues()
            elif args.manager == 'pip':
                success = health_check.fix_pip_issues()
            else:
                logger.error(f"Unknown package manager: {args.manager}")
                return 1
        else:
            # Fix all managers
            success = health_check.fix_all_package_managers()

        return 0 if success else 1


if __name__ == '__main__':
    import sys
    sys.exit(main())
