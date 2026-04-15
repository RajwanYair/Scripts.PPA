#!/usr/bin/env python3
"""
Test configuration and shared utilities for the test suite
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path
from unittest.mock import Mock
import pytest

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


class TestFixtures:
    """Shared test fixtures and utilities"""

    @staticmethod
    def create_temp_config_dir():
        """Create temporary configuration directory with test configs"""
        temp_dir = Path(tempfile.mkdtemp())
        config_dir = temp_dir / "config"
        config_dir.mkdir()

        # Default configuration
        default_config = config_dir / "default.yaml"
        with open(default_config, 'w') as f:
            f.write("""
application:
    name: "Test Multimedia Manager"
    version: "1.0.0"
    environment: "testing"

logging:
    level: "ERROR"
    console_output: false
    file: "test.log"

performance:
    max_workers: 2
    timeout: 10
    cache_size: 100

security:
    user_space: true
    privilege_escalation: "selective"
    audit_enabled: false

network:
    timeout: 5
    max_retries: 2
    proxy:
        enabled: false

package_managers:
    apt:
        enabled: true
        priority: 1
    snap:
        enabled: false
        priority: 2
    flatpak:
        enabled: false
        priority: 3

features:
    hardware_filtering: false
    parallel_execution: false
    progress_tracking: true
    error_recovery: true

hardware:
    gpu_detection: true
    audio_detection: true
    webcam_detection: true

gui:
    tkinter:
        enabled: true
        size: "800x600"
    web:
        enabled: true
        host: "127.0.0.1"
        port: 8080
        debug: false
""")

        # Development configuration
        dev_config = config_dir / "development.yaml"
        with open(dev_config, 'w') as f:
            f.write("""
application:
    environment: "development"

logging:
    level: "DEBUG"
    console_output: true

performance:
    max_workers: 1

security:
    audit_enabled: false

gui:
    web:
        debug: true
""")

        # Production configuration
        prod_config = config_dir / "production.yaml"
        with open(prod_config, 'w') as f:
            f.write("""
application:
    environment: "production"

logging:
    level: "WARNING"
    console_output: false

performance:
    max_workers: 8
    cache_size: 5000

security:
    audit_enabled: true
    secure_mode: true

features:
    hardware_filtering: true
    parallel_execution: true
""")

        return temp_dir, config_dir

    @staticmethod
    def create_mock_system_info():
        """Create mock system information"""
        mock_info = Mock()
        mock_info.os_name = "TestOS"
        mock_info.os_version = "1.0"
        mock_info.kernel_version = "1.0.0"
        mock_info.architecture = "x86_64"
        mock_info.is_wsl = False
        mock_info.python_version = "3.8.0"
        mock_info.memory_gb = 8.0
        mock_info.cpu_count = 4
        mock_info.gpu_info = ["Test GPU 1", "Test GPU 2"]
        mock_info.network_interfaces = ["eth0", "wlan0"]
        return mock_info

    @staticmethod
    def create_mock_package_manager(
            name,
            available=True,
            install_success_rate=1.0):
        """Create mock package manager"""
        mock_manager = Mock()
        mock_manager.name = name
        mock_manager.available = available

        def mock_install_packages(packages):
            success_count = int(len(packages) * install_success_rate)
            return success_count, len(packages)

        mock_manager.install_packages = mock_install_packages
        mock_manager.update_package_list = Mock(return_value=True)

        return mock_manager

    @staticmethod
    def create_requirements_txt(temp_dir, packages):
        """Create a requirements.txt file for testing"""
        req_file = temp_dir / "requirements.txt"
        with open(req_file, 'w') as f:
            for package in packages:
                f.write(f"{package}\n")
        return req_file

    @staticmethod
    def cleanup_temp_dir(temp_dir):
        """Cleanup temporary directory"""
        if temp_dir and temp_dir.exists():
            shutil.rmtree(temp_dir, ignore_errors=True)


# Pytest fixtures
@pytest.fixture
def temp_config():
    """Pytest fixture for temporary configuration"""
    temp_dir, config_dir = TestFixtures.create_temp_config_dir()
    yield temp_dir, config_dir
    TestFixtures.cleanup_temp_dir(temp_dir)


@pytest.fixture
def mock_system_info():
    """Pytest fixture for mock system info"""
    return TestFixtures.create_mock_system_info()


@pytest.fixture
def mock_apt_manager():
    """Pytest fixture for mock APT manager"""
    return TestFixtures.create_mock_package_manager("apt", available=True)


@pytest.fixture
def mock_snap_manager():
    """Pytest fixture for mock Snap manager"""
    return TestFixtures.create_mock_package_manager("snap", available=False)


# Test data constants
TEST_PACKAGES = {
    "apt": ["vim", "curl", "git", "htop"],
    "snap": ["code", "discord"],
    "flatpak": ["org.mozilla.firefox"],
    "conda": ["numpy", "pandas"],
    "cargo": ["ripgrep", "bat"],
    "npm": ["typescript", "webpack"],
    "gem": ["bundler", "rails"]
}

TEST_REQUIREMENTS_PACKAGES = [
    "numpy>=1.20.0",
    "pandas>=1.3.0",
    "requests>=2.25.0",
    "pyyaml>=6.0",
    "tqdm>=4.60.0"
]

# Mock responses for network tests
MOCK_NETWORK_RESPONSES = {
    "http://archive.ubuntu.com": True,
    "https://packages.microsoft.com": True,
    "https://dl.google.com/linux/chrome/deb/": True,
    "http://invalid-url-test.invalid": False
}

# Expected configuration values for validation
EXPECTED_CONFIG_STRUCTURE = {
    "application": {
        "name": str,
        "version": str,
        "environment": str
    },
    "logging": {
        "level": str,
        "console_output": bool
    },
    "performance": {
        "max_workers": int,
        "timeout": int
    },
    "security": {
        "user_space": bool
    }
}


class MockResponses:
    """Mock HTTP responses for testing"""

    @staticmethod
    def mock_network_success():
        """Mock successful network response"""
        mock_response = Mock()
        mock_response.status = 200
        mock_response.read.return_value = b"OK"
        return mock_response

    @staticmethod
    def mock_network_failure():
        """Mock failed network response"""
        raise Exception("Network error")


class TestConstants:
    """Test constants and configuration"""

    # Timeouts for testing (shorter than production)
    NETWORK_TIMEOUT = 5
    COMMAND_TIMEOUT = 10
    TEST_TIMEOUT = 30

    # Test package lists (minimal for faster testing)
    MINIMAL_PACKAGES = {
        "apt": ["curl", "wget"],
        "snap": ["hello"],
        "flatpak": ["org.freedesktop.Platform"]
    }

    # Expected file structure for testing
    EXPECTED_FILES = [
        "multimedia-ppa-manager.py",
        "requirements.txt",
        "config/default.yaml",
        "src/utils/config_manager.py",
        "src/utils/portable.py",
        "src/core/multimedia_manager.py",
        "tests/test_comprehensive.py"
    ]

    # Performance benchmarks
    PERFORMANCE_BENCHMARKS = {
        "config_load_time_ms": 100,
        "system_status_time_ms": 500,
        "small_install_time_s": 30
    }


def skip_if_no_network():
    """Decorator to skip tests if no network available"""
    try:
        import urllib.request
        urllib.request.urlopen("http://httpbin.org/status/200", timeout=5)
        return lambda func: func
    except BaseException:
        return pytest.mark.skip(reason="No network connection available")


def skip_if_not_linux():
    """Decorator to skip tests if not on Linux"""
    return pytest.mark.skipif(
        not sys.platform.startswith('linux'),
        reason="Test requires Linux"
    )


def skip_if_not_windows():
    """Decorator to skip tests if not on Windows"""
    return pytest.mark.skipif(
        not sys.platform.startswith('win'),
        reason="Test requires Windows"
    )


def requires_sudo():
    """Decorator to skip tests if sudo not available"""
    return pytest.mark.skipif(
        os.geteuid() != 0 if hasattr(os, 'geteuid') else False,
        reason="Test requires sudo privileges"
    )
