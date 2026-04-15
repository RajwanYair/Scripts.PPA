#!/usr/bin/env python3
"""Deployment test script for multimedia PPA manager"""

import subprocess
import sys
import json
from pathlib import Path


def test_system_requirements():
    """Test system requirements"""
    print("Testing system requirements...")

    # Test Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        return False
    print("✅ Python version OK")

    # Test sudo access
    try:
        result = subprocess.run(['sudo', '-n', 'true'], capture_output=True)
        if result.returncode == 0:
            print("✅ Sudo access OK")
        else:
            print("❌ Sudo access required")
            return False
    except BaseException:
        print("❌ Sudo test failed")
        return False

    return True


def test_network_connectivity():
    """Test network connectivity"""
    print("Testing network connectivity...")

    test_urls = [
        'http://archive.ubuntu.com',
        'https://packages.microsoft.com'
    ]

    for url in test_urls:
        try:
            import urllib.request
            with urllib.request.urlopen(url, timeout=10) as response:
                if response.status == 200:
                    print(f"✅ {url} accessible")
                else:
                    print(f"❌ {url} not accessible")
                    return False
        except BaseException:
            print(f"❌ {url} connection failed")
            return False

    return True


def main():
    """Run deployment tests"""
    print("Multimedia PPA Manager - Deployment Tests")
    print("=" * 50)

    tests = [
        test_system_requirements,
        test_network_connectivity
    ]

    results = []
    for test in tests:
        results.append(test())
        print()

    if all(results):
        print("🎉 All tests passed! Ready for deployment.")
        return 0
    else:
        print("❌ Some tests failed. Review requirements.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
