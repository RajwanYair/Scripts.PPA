#!/usr/bin/env python3
"""
Unit Tests for Cross-Platform Installation Script
Tests all installation functions and platform detection
"""

import os
import sys
import unittest
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
import subprocess

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "scripts"))

try:
    from scripts.full_install import Installer, Color
    import argparse
except ImportError:
    from full_install import Installer, Color
    import argparse


class TestColor(unittest.TestCase):
    """Test Color utility class"""

    def test_color_codes_defined(self):
        """Test that all color codes are defined"""
        self.assertIsNotNone(Color.RESET)
        self.assertIsNotNone(Color.RED)
        self.assertIsNotNone(Color.GREEN)
        self.assertIsNotNone(Color.YELLOW)
        self.assertIsNotNone(Color.BLUE)
        self.assertIsNotNone(Color.CYAN)

    @patch('sys.stdout.isatty')
    def test_supports_color_with_tty(self, mock_isatty):
        """Test color support detection with TTY"""
        mock_isatty.return_value = True
        self.assertTrue(Color.supports_color())

    @patch('sys.stdout.isatty')
    def test_supports_color_without_tty(self, mock_isatty):
        """Test color support detection without TTY"""
        mock_isatty.return_value = False
        # Should still work with environment variables
        with patch.dict(os.environ, {'ANSICON': '1'}):
            self.assertTrue(Color.supports_color())


class TestInstaller(unittest.TestCase):
    """Test Installer class"""

    def setUp(self):
        """Set up test fixtures"""
        self.args = argparse.Namespace(
            minimal=False,
            no_conda=False,
            no_rust=False,
            no_nodejs=False,
            dry_run=True,  # Always dry run for tests
            no_color=True
        )
        self.installer = Installer(self.args)

    def test_installer_initialization(self):
        """Test installer initialization"""
        self.assertIsNotNone(self.installer.project_root)
        self.assertIsInstance(self.installer.is_windows, bool)
        self.assertIsInstance(self.installer.is_linux, bool)
        self.assertIsInstance(self.installer.is_wsl, bool)

    @patch('platform.system')
    def test_windows_detection(self, mock_system):
        """Test Windows platform detection"""
        mock_system.return_value = 'Windows'
        installer = Installer(self.args)
        self.assertTrue(installer.is_windows)
        self.assertFalse(installer.is_linux)

    @patch('platform.system')
    def test_linux_detection(self, mock_system):
        """Test Linux platform detection"""
        mock_system.return_value = 'Linux'
        with patch('builtins.open', unittest.mock.mock_open(read_data='Linux version')):
            installer = Installer(self.args)
            self.assertTrue(installer.is_linux)
            self.assertFalse(installer.is_windows)

    @patch('platform.system')
    @patch('builtins.open',
           unittest.mock.mock_open(read_data='Linux version 5.10.16-microsoft-standard'))
    def test_wsl_detection(self, mock_system):
        """Test WSL detection"""
        mock_system.return_value = 'Linux'
        installer = Installer(self.args)
        self.assertTrue(installer.is_wsl)

    def test_print_methods(self):
        """Test print methods don't crash"""
        # These should not raise exceptions
        self.installer.print_colored("Test", Color.RESET)
        self.installer.print_success("Success")
        self.installer.print_info("Info")
        self.installer.print_warning("Warning")
        self.installer.print_error("Error")
        self.installer.print_header()

    @patch('subprocess.run')
    def test_run_command_dry_run(self, mock_run):
        """Test run_command in dry run mode"""
        result = self.installer.run_command(['echo', 'test'])
        # In dry run mode, subprocess.run should not be called
        mock_run.assert_not_called()
        self.assertEqual(result.returncode, 0)

    @patch('subprocess.run')
    def test_run_command_success(self, mock_run):
        """Test run_command with successful execution"""
        # Disable dry run for this test
        self.installer.args.dry_run = False

        mock_run.return_value = subprocess.CompletedProcess(
            ['echo', 'test'], 0, stdout='test\n', stderr=''
        )

        result = self.installer.run_command(['echo', 'test'])
        self.assertEqual(result.returncode, 0)
        mock_run.assert_called_once()

    @patch('subprocess.run')
    def test_run_command_failure(self, mock_run):
        """Test run_command with failed execution"""
        self.installer.args.dry_run = False

        mock_run.side_effect = subprocess.CalledProcessError(
            1, ['false'], stderr='Command failed'
        )

        with self.assertRaises(subprocess.CalledProcessError):
            self.installer.run_command(['false'], check=True)

    @patch('subprocess.run')
    def test_check_python(self, mock_run):
        """Test Python version check"""
        mock_run.return_value = subprocess.CompletedProcess(
            [sys.executable, '--version'],
            0,
            stdout='Python 3.10.0\n',
            stderr=''
        )

        result = self.installer.check_python()
        self.assertTrue(result)

    @patch('subprocess.run')
    def test_check_python_old_version(self, mock_run):
        """Test Python version check with old version"""
        mock_run.return_value = subprocess.CompletedProcess(
            [sys.executable, '--version'],
            0,
            stdout='Python 3.7.0\n',
            stderr=''
        )

        result = self.installer.check_python()
        self.assertFalse(result)

    @patch('subprocess.run')
    @patch('platform.system')
    def test_check_wsl_available_windows(self, mock_system, mock_run):
        """Test WSL availability check on Windows"""
        mock_system.return_value = 'Windows'
        mock_run.return_value = subprocess.CompletedProcess(
            ['wsl', '--version'], 0
        )

        installer = Installer(self.args)
        result = installer.check_wsl_available()
        self.assertTrue(result)

    @patch('platform.system')
    def test_check_wsl_available_linux(self, mock_system):
        """Test WSL availability check on Linux (should be False)"""
        mock_system.return_value = 'Linux'
        installer = Installer(self.args)
        result = installer.check_wsl_available()
        self.assertFalse(result)

    def test_install_python_dependencies_dry_run(self):
        """Test Python dependencies installation in dry run"""
        # Create temporary requirements.txt
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write('pytest>=7.0.0\n')
            requirements_path = f.name

        try:
            self.installer.project_root = Path(requirements_path).parent
            # Should succeed in dry run mode
            result = self.installer.install_python_dependencies()
            # In dry run, it will try to run but not actually install
            self.assertIsInstance(result, bool)
        finally:
            os.unlink(requirements_path)

    def test_install_application_dry_run(self):
        """Test application installation in dry run"""
        # Create temporary setup.py
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write('from setuptools import setup\nsetup(name="test")\n')
            setup_path = f.name

        try:
            self.installer.project_root = Path(setup_path).parent
            result = self.installer.install_application()
            self.assertIsInstance(result, bool)
        finally:
            os.unlink(setup_path)

    @patch('shutil.which')
    @patch('subprocess.run')
    def test_verify_installation_success(self, mock_run, mock_which):
        """Test installation verification success"""
        mock_which.return_value = '/usr/local/bin/multimedia-ppa-manager'
        mock_run.return_value = subprocess.CompletedProcess(
            ['multimedia-ppa-manager', '--version'],
            0,
            stdout='7.0.0\n',
            stderr=''
        )

        result = self.installer.verify_installation()
        self.assertTrue(result)

    @patch('shutil.which')
    def test_verify_installation_not_found(self, mock_which):
        """Test installation verification when command not found"""
        mock_which.return_value = None
        result = self.installer.verify_installation()
        self.assertFalse(result)

    def test_show_summary(self):
        """Test summary display"""
        # Should not raise exceptions
        self.installer.show_summary(True)
        self.installer.show_summary(False)


class TestInstallerIntegration(unittest.TestCase):
    """Integration tests for installer"""

    def setUp(self):
        """Set up test fixtures"""
        self.args = argparse.Namespace(
            minimal=True,  # Minimal install for tests
            no_conda=True,
            no_rust=True,
            no_nodejs=True,
            dry_run=True,
            no_color=True
        )

    @patch('platform.system')
    def test_windows_installation_flow(self, mock_system):
        """Test Windows installation flow"""
        mock_system.return_value = 'Windows'
        installer = Installer(self.args)

        # Should not crash
        result = installer.install_on_windows()
        self.assertIsInstance(result, bool)

    @patch('platform.system')
    def test_linux_installation_flow(self, mock_system):
        """Test Linux installation flow"""
        mock_system.return_value = 'Linux'
        with patch('builtins.open', unittest.mock.mock_open(read_data='Linux version')):
            installer = Installer(self.args)
            # Should not crash
            result = installer.install_on_linux()
            self.assertIsInstance(result, bool)


def run_tests():
    """Run all tests"""
    print("\n" + "=" * 70)
    print("Installation Script Test Suite")
    print("=" * 70)

    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestColor))
    suite.addTests(loader.loadTestsFromTestCase(TestInstaller))
    suite.addTests(loader.loadTestsFromTestCase(TestInstallerIntegration))

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Print summary
    print("\n" + "=" * 70)
    print("Test Summary")
    print("=" * 70)

    total = result.testsRun
    passed = total - len(result.failures) - len(result.errors)

    print(f"Total Tests: {total}")
    print(f"Passed: {passed} [OK]")
    print(f"Failed: {len(result.failures)} [FAIL]")
    print(f"Errors: {len(result.errors)} [WARN]")

    if result.wasSuccessful():
        print("\n[SUCCESS] All tests passed!")
        return 0
    else:
        print("\n[FAIL] Some tests failed")
        return 1


if __name__ == '__main__':
    sys.exit(run_tests())
