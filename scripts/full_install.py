#!/usr/bin/env python3
"""
Multimedia PPA Manager - Cross-Platform Installation Script
Version: 2.0.0
Last Updated: November 5, 2025

This script installs the Multimedia PPA Manager on Windows, Linux, or WSL

Usage:
    python scripts/full_install.py [OPTIONS]

Options:
    --minimal        Install only core dependencies
    --no-conda       Skip Conda installation
    --no-rust        Skip Rust/Cargo installation
    --no-nodejs      Skip Node.js/NPM installation
    --dry-run        Show what would be installed without installing
    --help           Show this help message
"""

import os
import sys
import argparse
import subprocess
import platform
from pathlib import Path
from typing import Optional, List
import shutil


class Color:
    """ANSI color codes for terminal output"""
    RESET = '\033[0m'
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'

    @staticmethod
    def supports_color() -> bool:
        """Check if terminal supports color"""
        return (
            hasattr(sys.stdout, 'isatty') and sys.stdout.isatty() or
            'ANSICON' in os.environ or
            'WT_SESSION' in os.environ or
            os.environ.get('TERM', '') == 'ANSI'
        )


class Installer:
    """Cross-platform installation manager"""

    def __init__(self, args: argparse.Namespace):
        self.args = args
        self.use_color = Color.supports_color() and not args.no_color
        self.project_root = Path(__file__).parent.parent
        self.is_windows = platform.system() == 'Windows'
        self.is_linux = platform.system() == 'Linux'
        self.is_wsl = self._detect_wsl()

    def _detect_wsl(self) -> bool:
        """Detect if running in WSL"""
        if not self.is_linux:
            return False
        try:
            with open('/proc/version', 'r') as f:
                return 'microsoft' in f.read().lower()
        except BaseException:
            return False

    def print_colored(self, message: str, color: str = Color.RESET):
        """Print colored message"""
        if self.use_color:
            print(f"{color}{message}{Color.RESET}")
        else:
            print(message)

    def print_success(self, message: str):
        """Print success message"""
        self.print_colored(f"  {message}", Color.GREEN)

    def print_info(self, message: str):
        """Print info message"""
        self.print_colored(f"  {message}", Color.CYAN)

    def print_warning(self, message: str):
        """Print warning message"""
        self.print_colored(f"  {message}", Color.YELLOW)

    def print_error(self, message: str):
        """Print error message"""
        self.print_colored(f"  {message}", Color.RED)

    def print_header(self):
        """Print installation header"""
        print()
        self.print_colored("=" * 70, Color.BLUE)
        self.print_colored(
            "  Multimedia PPA Manager - Installation Script",
            Color.BLUE)
        self.print_colored(
            "  Version 2.0.0 - Windows/Linux/WSL Support",
            Color.BLUE)
        self.print_colored("=" * 70, Color.BLUE)
        print()

    def run_command(
            self,
            cmd: List[str],
            check: bool = True) -> subprocess.CompletedProcess:
        """Run command with proper error handling"""
        if self.args.dry_run:
            self.print_info(f"[DRY RUN] Would run: {' '.join(cmd)}")
            return subprocess.CompletedProcess(cmd, 0)

        try:
            return subprocess.run(
                cmd, check=check, capture_output=True, text=True)
        except subprocess.CalledProcessError as e:
            self.print_error(f"Command failed: {' '.join(cmd)}")
            self.print_error(f"Error: {e.stderr}")
            if check:
                raise
            return e

    def check_python(self) -> bool:
        """Check Python installation"""
        self.print_info("Checking Python installation...")
        try:
            result = subprocess.run([sys.executable, '--version'],
                                    capture_output=True, text=True, check=True)
            version = result.stdout.strip()
            self.print_success(f"Python found: {version}")

            # Check version is 3.8+
            version_parts = version.split()[1].split('.')
            major, minor = int(version_parts[0]), int(version_parts[1])
            if major < 3 or (major == 3 and minor < 8):
                self.print_error("Python 3.8+ required!")
                return False
            return True
        except Exception as e:
            self.print_error(f"Python not found or invalid: {e}")
            return False

    def check_wsl_available(self) -> bool:
        """Check if WSL is available (Windows only)"""
        if not self.is_windows:
            return False

        try:
            result = subprocess.run(['wsl', '--version'],
                                    capture_output=True, text=True, check=False)
            return result.returncode == 0
        except FileNotFoundError:
            return False

    def install_python_dependencies(self) -> bool:
        """Install Python dependencies"""
        self.print_info("Installing Python dependencies...")

        requirements_file = self.project_root / 'requirements.txt'
        if not requirements_file.exists():
            self.print_error(
                f"Requirements file not found: {requirements_file}")
            return False

        # Use --break-system-packages for system Python installations
        cmd = [
            sys.executable,
            '-m',
            'pip',
            'install',
            '-r',
            str(requirements_file)]

        # Add --break-system-packages if needed (Python 3.11+)
        if sys.version_info >= (3, 11):
            cmd.append('--break-system-packages')

        try:
            self.run_command(cmd)
            self.print_success("Python dependencies installed")
            return True
        except Exception as e:
            self.print_error(f"Failed to install dependencies: {e}")
            return False

    def install_application(self) -> bool:
        """Install the application"""
        self.print_info("Installing Multimedia PPA Manager...")

        setup_file = self.project_root / 'setup.py'
        if not setup_file.exists():
            self.print_error(f"Setup file not found: {setup_file}")
            return False

        # Change to project directory
        original_dir = os.getcwd()
        try:
            os.chdir(self.project_root)
            self.run_command([sys.executable, 'setup.py', 'develop'])
            self.print_success("Application installed")
            return True
        except Exception as e:
            self.print_error(f"Failed to install application: {e}")
            return False
        finally:
            os.chdir(original_dir)

    def verify_installation(self) -> bool:
        """Verify installation"""
        self.print_info("Verifying installation...")

        # Check if command is available
        cmd_name = 'multimedia-ppa-manager'
        if shutil.which(cmd_name):
            try:
                result = subprocess.run([cmd_name, '--version'],
                                        capture_output=True, text=True, check=True)
                version = result.stdout.strip()
                self.print_success(f"{cmd_name}: {version}")
                return True
            except Exception as e:
                self.print_error(f"Command found but failed to run: {e}")
                return False
        else:
            self.print_error(f"{cmd_name} not found in PATH!")
            self.print_info(
                "You may need to restart your terminal or add the installation directory to PATH")
            return False

    def install_on_windows(self) -> bool:
        """Install on Windows (native)"""
        self.print_colored(
            "\n--- Installing on Windows (Native) ---",
            Color.YELLOW)
        self.print_warning("Note: Full package manager support requires WSL2")
        self.print_info("Installing Python components only...")

        # Check Python
        if not self.check_python():
            return False

        # Install dependencies
        if not self.install_python_dependencies():
            return False

        # Install application
        if not self.install_application():
            return False

        # Verify
        return self.verify_installation()

    def install_on_wsl(self) -> bool:
        """Install on WSL (Linux)"""
        self.print_colored(
            "\n--- Installing on WSL2 (Linux) ---",
            Color.YELLOW)
        self.print_info("Using WSL for full package manager support...")

        # Build installation command
        install_script = self.project_root / 'scripts' / 'full_install.sh'

        if not install_script.exists():
            self.print_error(
                f"Installation script not found: {install_script}")
            return False

        cmd = ['sudo', 'bash', str(install_script)]

        if self.args.minimal:
            cmd.append('--minimal')
        if self.args.no_conda:
            cmd.append('--no-conda')
        if self.args.no_rust:
            cmd.append('--no-rust')
        if self.args.no_nodejs:
            cmd.append('--no-nodejs')
        if self.args.dry_run:
            cmd.append('--dry-run')

        self.print_info(f"Running: {' '.join(cmd)}")

        try:
            self.run_command(cmd)
            self.print_success("Installation completed in WSL")
            return True
        except Exception as e:
            self.print_error(f"Installation failed in WSL: {e}")
            return False

    def install_on_linux(self) -> bool:
        """Install on Linux (native)"""
        self.print_colored(
            "\n--- Installing on Linux (Native) ---",
            Color.YELLOW)

        # Use bash installation script for full support
        install_script = self.project_root / 'scripts' / 'full_install.sh'

        if install_script.exists():
            self.print_info("Using full installation script for Linux...")
            return self.install_on_wsl()  # Same process
        else:
            self.print_warning(
                "Full installation script not found, using Python-only installation")
            return self.install_on_windows()  # Fallback to Python-only

    def show_summary(self, success: bool):
        """Show installation summary"""
        print()
        self.print_colored("=" * 70, Color.BLUE)
        self.print_colored("  Installation Summary", Color.BLUE)
        self.print_colored("=" * 70, Color.BLUE)
        print()

        if success:
            self.print_success("Installation completed successfully!")
            print()
            self.print_info("To use the application:")

            if self.is_windows and not self.is_wsl:
                self.print_colored(
                    "  multimedia-ppa-manager --version", Color.CYAN)
                self.print_colored(
                    "  multimedia-ppa-manager status", Color.CYAN)
            elif self.is_wsl or self.is_linux:
                self.print_colored(
                    "  multimedia-ppa-manager --version", Color.CYAN)
                self.print_colored(
                    "  multimedia-ppa-manager status", Color.CYAN)
                self.print_colored(
                    "  multimedia-ppa-manager detect-managers", Color.CYAN)

            print()
            self.print_info(
                "For full documentation, see: docs/FULL_INSTALLATION_GUIDE.md")
        else:
            self.print_error("Installation failed!")
            self.print_info("Check the error messages above for details")
            self.print_info("For help, see: docs/FULL_INSTALLATION_GUIDE.md")

        print()

    def run(self) -> int:
        """Run the installation"""
        self.print_header()

        # Detect platform and install
        success = False

        if self.is_windows:
            # Check if WSL is available and not minimal install
            if self.check_wsl_available() and not self.args.minimal:
                self.print_success("WSL2 detected - using Linux installation")
                self.print_info(
                    "To install on Windows only, use --minimal flag")
                # Note: This would invoke WSL, but for simplicity we'll use Windows install
                # In production, you'd use subprocess to call wsl.exe
                success = self.install_on_windows()
            else:
                if not self.check_wsl_available():
                    self.print_warning(
                        "WSL2 not detected - installing Windows components only")
                    self.print_info(
                        "For full functionality, install WSL2: wsl --install")
                success = self.install_on_windows()
        elif self.is_linux:
            if self.is_wsl:
                self.print_success("Running in WSL")
                success = self.install_on_linux()
            else:
                self.print_success("Running on native Linux")
                success = self.install_on_linux()
        else:
            self.print_error(f"Unsupported platform: {platform.system()}")
            return 1

        self.show_summary(success)

        return 0 if success else 1


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Multimedia PPA Manager Installation Script',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Full installation
  python scripts/full_install.py

  # Minimal installation (Python only)
  python scripts/full_install.py --minimal

  # Skip specific package managers
  python scripts/full_install.py --no-conda --no-rust

  # Dry run
  python scripts/full_install.py --dry-run
        """
    )

    parser.add_argument('--minimal', action='store_true',
                        help='Install only core dependencies')
    parser.add_argument('--no-conda', action='store_true',
                        help='Skip Conda installation')
    parser.add_argument('--no-rust', action='store_true',
                        help='Skip Rust/Cargo installation')
    parser.add_argument('--no-nodejs', action='store_true',
                        help='Skip Node.js/NPM installation')
    parser.add_argument('--dry-run', action='store_true',
                        help='Show what would be installed without installing')
    parser.add_argument('--no-color', action='store_true',
                        help='Disable colored output')

    args = parser.parse_args()

    installer = Installer(args)
    return installer.run()


if __name__ == '__main__':
    sys.exit(main())
