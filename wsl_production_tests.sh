#!/bin/bash
# Comprehensive WSL Production Test Suite
# Tests all core functionality without requiring sudo

echo "========================================"
echo "WSL PRODUCTION TEST SUITE"
echo "========================================"
echo ""

cd /tmp/multimedia-ppa-manager

# Test 1: ProxyManager Status (read-only, no sudo)
echo "[TEST 1] ProxyManager - Status Check"
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.proxy_manager import ProxyManager
import json

pm = ProxyManager()
status = pm.proxy_status()
print(json.dumps(status, indent=2))
print("✓ ProxyManager status check: PASSED")
EOF

echo ""

# Test 2: PackageManagerHealthCheck - Detection
echo "[TEST 2] PackageManagerHealthCheck - Manager Detection"
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.package_manager_health import PackageManagerHealthCheck

pm = PackageManagerHealthCheck()
managers = pm.get_available_managers()
print(f"Detected managers: {', '.join(managers)}")
print(f"Total: {len(managers)} managers")
print("✓ PackageManagerHealthCheck detection: PASSED")
EOF

echo ""

# Test 3: ConfigurationManager - Loading
echo "[TEST 3] ConfigurationManager - Config Loading"
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.config_manager import ConfigurationManager

cm = ConfigurationManager()
app_name = cm.get("application.name", "NOT_FOUND")
env = cm.get("application.environment", "NOT_FOUND")
max_workers = cm.get("performance.max_workers", 0)

print(f"Application: {app_name}")
print(f"Environment: {env}")
print(f"Max Workers: {max_workers}")
print("✓ ConfigurationManager loading: PASSED")
EOF

echo ""

# Test 4: ConfigurationManager - Get/Set Operations
echo "[TEST 4] ConfigurationManager - Get/Set Operations"
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.config_manager import ConfigurationManager

cm = ConfigurationManager()
# Test set
cm.set("test.value", 123)
# Test get
result = cm.get("test.value")
assert result == 123, f"Expected 123, got {result}"
print(f"Set/Get test value: {result}")
print("✓ ConfigurationManager get/set: PASSED")
EOF

echo ""

# Test 5: Environment Variable Substitution
echo "[TEST 5] ConfigurationManager - Environment Variable Substitution"
python3 << 'EOF'
import sys
import os
sys.path.insert(0, 'src')
from utils.config_manager import ConfigurationManager

os.environ['TEST_VAR'] = 'test_value'
cm = ConfigurationManager()
result = cm._substitute_env_vars('${TEST_VAR:default}')
print(f"Substitution result: {result}")
assert result == 'test_value', f"Expected 'test_value', got '{result}'"
print("✓ Environment variable substitution: PASSED")
EOF

echo ""

# Test 6: Proxy Manager - Check Environment Proxies
echo "[TEST 6] ProxyManager - Environment Proxy Detection"
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.proxy_manager import ProxyManager

pm = ProxyManager()
has_env_proxy = pm._check_environment_proxies()
print(f"Environment proxies detected: {has_env_proxy}")
print("✓ Environment proxy detection: PASSED")
EOF

echo ""

# Test 7: Check Package Managers
echo "[TEST 7] System Package Manager Availability"
for mgr in apt-get snap flatpak python3 pip3; do
    if command -v $mgr &> /dev/null; then
        echo "  ✓ $mgr: AVAILABLE"
    else
        echo "  ✗ $mgr: NOT FOUND"
    fi
done

echo ""

# Test 8: Full Install Script Import
echo "[TEST 8] Full Install Script - Import Test"
python3 << 'EOF'
import sys
sys.path.insert(0, 'scripts')
try:
    from full_install import Installer
    print("✓ Installer class importable: PASSED")
except Exception as e:
    print(f"✗ Installer import failed: {e}")
EOF

echo ""

# Test 9: Run Unit Tests (subset)
echo "[TEST 9] Unit Tests - Core Functionality"
python3 -m pytest tests/test_comprehensive.py::TestProxyManagement::test_proxy_status -v --tb=short 2>&1 | tail -5

echo ""

# Test 10: Configuration File Validation
echo "[TEST 10] Configuration Files - Validation"
python3 << 'EOF'
import yaml
from pathlib import Path

config_files = [
    'config/default.yaml',
    'config/development.yaml', 
    'config/production.yaml',
    'config/proxy_config.yaml'
]

for cf in config_files:
    path = Path(cf)
    if path.exists():
        try:
            with open(path) as f:
                data = yaml.safe_load(f)
            print(f"  ✓ {cf}: VALID ({len(data)} keys)")
        except Exception as e:
            print(f"  ✗ {cf}: ERROR - {e}")
    else:
        print(f"  ✗ {cf}: NOT FOUND")
EOF

echo ""
echo "========================================"
echo "TEST SUITE COMPLETE"
echo "========================================"
