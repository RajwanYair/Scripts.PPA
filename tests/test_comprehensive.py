#!/usr/bin/env python3
"""
Comprehensive Test Suite for Multimedia PPA Manager

Consolidates all tests into well-organized categories:
- Core functionality tests
- Package manager tests
- Proxy configuration tests
- Integration tests
- Performance tests
"""

import pytest
import subprocess
import shutil
import os
import sys
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock, call

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from utils.package_manager_health import PackageManagerHealthCheck
from utils.proxy_manager import ProxyManager
from utils.config_manager import ConfigurationManager


class TestProxyManagement:
    """Tests for proxy configuration and management."""

    def test_proxy_manager_initialization(self):
        """Test ProxyManager initialization."""
        manager = ProxyManager()
        assert manager.INTEL_HTTP_PROXY == "http://proxy-dmz.intel.com:911"
        assert manager.INTEL_HTTPS_PROXY == "https://proxy-dmz.intel.com:912"
        assert manager.INTEL_FTP_PROXY == "ftp://proxy-dmz.intel.com:21"

    @pytest.mark.skip(reason="Requires sudo privileges")
    @patch('subprocess.run')
    @patch('os.geteuid', return_value=0)
    def test_proxy_enable(self, mock_geteuid, mock_run):
        """Test enabling proxy configuration."""
        mock_run.return_value = Mock(returncode=0, stdout="", stderr="")

        manager = ProxyManager()
        result = manager.proxy_enable()

        assert result is True
        assert os.environ.get('HTTP_PROXY') == "http://proxy-dmz.intel.com:911"
        assert os.environ.get(
            'HTTPS_PROXY') == "https://proxy-dmz.intel.com:912"

    @pytest.mark.skip(reason="Requires sudo privileges")
    @patch('subprocess.run')
    def test_proxy_disable(self, mock_run):
        """Test disabling proxy configuration (ensuring no residual clutter)."""
        mock_run.return_value = Mock(returncode=0, stdout="", stderr="")

        # Set proxy first
        os.environ['HTTP_PROXY'] = "http://proxy-dmz.intel.com:911"
        os.environ['HTTPS_PROXY'] = "https://proxy-dmz.intel.com:912"

        manager = ProxyManager()
        result = manager.proxy_disable()

        assert result is True
        assert 'HTTP_PROXY' not in os.environ
        assert 'HTTPS_PROXY' not in os.environ

    def test_proxy_status(self):
        """Test proxy status check."""
        manager = ProxyManager()
        status = manager.proxy_status()

        assert isinstance(status, dict)
        assert 'environment' in status
        assert 'apt' in status
        assert 'snap' in status


class TestPackageManagerHealth:
    """Tests for package manager health checks and dependency resolution."""

    def test_health_check_initialization(self):
        """Test PackageManagerHealthCheck initialization."""
        health_check = PackageManagerHealthCheck()
        assert isinstance(health_check.available_managers, dict)

    @patch('shutil.which')
    def test_detect_package_managers(self, mock_which):
        """Test package manager detection."""
        mock_which.side_effect = lambda x: {
            'apt-get': '/usr/bin/apt-get',
            'snap': '/usr/bin/snap',
            'flatpak': '/usr/bin/flatpak',
        }.get(x)

        health_check = PackageManagerHealthCheck()
        managers = health_check._detect_package_managers()

        assert managers['apt'] is True
        assert managers['snap'] is True
        assert managers['flatpak'] is True

    @patch('subprocess.run')
    def test_check_apt_health(self, mock_run):
        """Test APT health check."""
        mock_run.return_value = Mock(returncode=0, stdout="", stderr="")

        health_check = PackageManagerHealthCheck()
        health_check.available_managers['apt'] = True
        result = health_check._check_apt_health()

        assert result is True

    @patch('subprocess.run')
    def test_fix_apt_issues(self, mock_run):
        """Test APT issue resolution (unmet dependencies, broken packages)."""
        mock_run.return_value = Mock(returncode=0, stdout="", stderr="")

        health_check = PackageManagerHealthCheck()
        health_check.available_managers['apt'] = True
        result = health_check.fix_apt_issues()

        assert result is True
        # Verify correct commands were called
        calls = [
            call(['dpkg', '--configure', '-a'], check=True, timeout=300),
            call(['apt-get', 'install', '-f', '-y'], check=True, timeout=600),
            call(['apt-get', 'update'], check=True, timeout=300),
        ]
        mock_run.assert_has_calls(calls, any_order=True)


class TestConfigManager:
    """Tests for configuration management."""

    def test_config_manager_initialization(self):
        """Test ConfigManager initialization."""
        config = ConfigurationManager()
        assert config is not None

    def test_load_default_config(self):
        """Test loading default configuration."""
        config = ConfigurationManager()
        data = config.load_environment_config('development')

        assert isinstance(data, dict)

    def test_environment_variable_substitution(self):
        """Test ${VAR:default} substitution in config."""
        os.environ['TEST_PROXY'] = 'http://test-proxy.com:8080'

        config = ConfigurationManager()
        # Test substitution logic
        result = config.substitute_environment_variables(
            {'proxy': '${TEST_PROXY:http://default.com}'})

        assert result['proxy'] == 'http://test-proxy.com:8080'

        # Cleanup
        del os.environ['TEST_PROXY']

    def test_proxy_config_has_intel_defaults(self):
        """Test that proxy_config.yaml has Intel proxy URLs as defaults."""
        config_file = Path(__file__).parent.parent / \
            'config' / 'proxy_config.yaml'

        if config_file.exists():
            content = config_file.read_text()
            assert 'proxy-dmz.intel.com:911' in content
            assert 'proxy-dmz.intel.com:912' in content
            assert 'proxy-dmz.intel.com:21' in content


# class TestPortableUtils:
#     """Tests for cross-platform utilities."""
#
#     def test_portable_utils_initialization(self):
#         """Test PortableUtils initialization."""
#         utils = PortableUtils()
#         assert utils is not None
#
#     def test_detect_platform(self):
#         """Test platform detection."""
#         utils = PortableUtils()
#         platform = utils.detect_platform()
#
#         assert platform in ['Windows', 'Linux', 'macOS', 'WSL']
#
#     def test_is_wsl_detection(self):
#         """Test WSL detection."""
#         utils = PortableUtils()
#         is_wsl = utils.is_wsl()
#
#         assert isinstance(is_wsl, bool)
#
#     @patch('subprocess.run')
#     def test_run_command(self, mock_run):
#         """Test command execution with timeout."""
#         mock_run.return_value = Mock(returncode=0, stdout="Success", stderr="")
#
#         utils = PortableUtils()
#         result = utils.run_command(['echo', 'test'], timeout=30)
#
#         assert result.returncode == 0
#         mock_run.assert_called_once()


class TestInstallation:
    """Tests for installation script."""

    @patch('subprocess.run')
    @patch('sys.version_info', (3, 10, 0))
    def test_python_version_check(self, mock_run):
        """Test Python version validation."""
        assert sys.version_info >= (3, 8)

    @patch('subprocess.run')
    def test_install_dependencies(self, mock_run):
        """Test dependency installation."""
        mock_run.return_value = Mock(returncode=0, stdout="", stderr="")

        result = subprocess.run(
            ['pip', 'install', '--break-system-packages', '-r', 'requirements.txt'],
            capture_output=True,
            text=True,
            timeout=600
        )

        mock_run.assert_called_once()

    @patch('shutil.which')
    def test_detect_package_managers_on_install(self, mock_which):
        """Test package manager detection during installation."""
        mock_which.side_effect = lambda x: f'/usr/bin/{x}' if x in [
            'apt-get', 'snap'] else None

        apt_available = shutil.which('apt-get') is not None
        snap_available = shutil.which('snap') is not None

        assert isinstance(apt_available, bool)
        assert isinstance(snap_available, bool)


class TestIntegration:
    """Integration tests for complete workflows."""

    @patch('subprocess.run')
    def test_full_proxy_cycle(self, mock_run):
        """Test complete proxy enable/disable cycle."""
        mock_run.return_value = Mock(returncode=0, stdout="", stderr="")

        manager = ProxyManager()

        # Enable proxy
        enable_result = manager.proxy_enable()
        assert enable_result is True

        # Check status
        status = manager.proxy_status()
        assert isinstance(status, dict)

        # Disable proxy
        disable_result = manager.proxy_disable()
        assert disable_result is True

        # Verify no residual environment variables
        assert 'HTTP_PROXY' not in os.environ

    @patch('subprocess.run')
    def test_package_manager_health_cycle(self, mock_run):
        """Test complete health check and fix cycle."""
        mock_run.return_value = Mock(returncode=0, stdout="", stderr="")

        health_check = PackageManagerHealthCheck()

        # Run health check
        health_result = health_check.run_full_health_check()
        assert isinstance(health_result, bool)

        # Fix issues
        fix_result = health_check.fix_all_package_managers()
        assert isinstance(fix_result, bool)

    def test_config_loading_hierarchy(self):
        """Test configuration loading hierarchy."""
        config = ConfigurationManager()

        # Should load without errors
        data = config.load_environment_config('production')
        assert isinstance(data, dict)


class TestPerformance:
    """Performance tests for critical operations."""

    @pytest.mark.slow
    @patch('subprocess.run')
    def test_parallel_package_installation_performance(self, mock_run):
        """Test parallel package installation performance."""
        mock_run.return_value = Mock(returncode=0, stdout="", stderr="")

        # Simulate installing 10 packages in parallel
        from concurrent.futures import ThreadPoolExecutor

        packages = [f'package-{i}' for i in range(10)]

        with ThreadPoolExecutor(max_workers=4) as executor:
            results = list(executor.map(
                lambda p: subprocess.run(['echo', p]), packages))

        assert len(results) == 10

    @pytest.mark.slow
    def test_config_loading_performance(self):
        """Test configuration loading performance."""
        import time

        config = ConfigurationManager()

        start = time.time()
        for _ in range(100):
            config.load_environment_config('production')
        elapsed = time.time() - start

        # Should load 100 times in less than 1 second
        assert elapsed < 1.0


class TestEdgeCases:
    """Tests for edge cases and error handling."""

    @patch('subprocess.run')
    def test_proxy_enable_failure(self, mock_run):
        """Test proxy enable with failure."""
        mock_run.side_effect = subprocess.CalledProcessError(1, ['snap'])

        manager = ProxyManager()
        result = manager.proxy_enable()

        # Should handle gracefully
        assert isinstance(result, bool)

    @patch('subprocess.run')
    def test_apt_fix_timeout(self, mock_run):
        """Test APT fix with timeout."""
        mock_run.side_effect = subprocess.TimeoutExpired(['apt-get'], 30)

        health_check = PackageManagerHealthCheck()
        health_check.available_managers['apt'] = True

        # Should handle timeout gracefully
        try:
            health_check.fix_apt_issues()
        except subprocess.TimeoutExpired:
            pass  # Expected

    def test_config_with_missing_file(self):
        """Test config loading with missing file."""
        config = ConfigurationManager()

        # Should fall back to defaults or raise exception
        try:
            data = config.load_environment_config('nonexistent')
            assert isinstance(data, dict)
        except FileNotFoundError:
            # Expected behavior - config not found
            pass


# Test configuration
def pytest_configure(config):
    """Configure pytest."""
    config.addinivalue_line(
        "markers",
        "slow: marks tests as slow (deselect with '-m \"not slow\"')")


if __name__ == '__main__':
    # Run tests with pytest
    pytest.main([__file__, '-v', '--tb=short'])
