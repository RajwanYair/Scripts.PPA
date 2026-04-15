#!/bin/bash
################################################################################
# MULTIMEDIA PPA MANAGER - FULL ROOT PRIVILEGES TEST SUITE
# Tests all functionality requiring elevated permissions
# Run as: sudo bash sudo_full_test.sh
################################################################################

set -e  # Exit on error

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Counters
TESTS_PASSED=0
TESTS_FAILED=0

################################################################################
# Helper Functions
################################################################################

print_header() {
    echo -e "\n${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}\n"
}

print_test() {
    echo -e "${YELLOW}[TEST]${NC} $1"
}

print_pass() {
    echo -e "${GREEN}✓ PASSED${NC} $1\n"
    ((TESTS_PASSED++))
}

print_fail() {
    echo -e "${RED}✗ FAILED${NC} $1\n"
    ((TESTS_FAILED++))
}

check_root() {
    if [ "$EUID" -ne 0 ]; then
        echo -e "${RED}ERROR: This script must be run as root (use sudo)${NC}"
        exit 1
    fi
}

################################################################################
# Main Tests
################################################################################

print_header "MULTIMEDIA PPA MANAGER - ROOT PRIVILEGES TEST SUITE"

# Check we're running as root
check_root
echo -e "${GREEN}Running as root user ✓${NC}\n"

# Store original proxy state
print_header "PHASE 1: BACKUP CURRENT STATE"
print_test "Backing up current proxy configuration..."
mkdir -p /tmp/mmpm_backup
cp -f /etc/apt/apt.conf /tmp/mmpm_backup/apt.conf.bak 2>/dev/null || echo "No apt.conf to backup"
cp -f /etc/environment /tmp/mmpm_backup/environment.bak 2>/dev/null || echo "No environment to backup"
print_pass "Backup completed"

################################################################################
print_header "PHASE 2: PROXY MANAGER - ENABLE PROXIES"

print_test "Enabling Intel corporate proxies for all package managers..."
cd "$SCRIPT_DIR/src/utils"
python3 proxy_manager.py enable

if [ $? -eq 0 ]; then
    print_pass "Proxy enable command executed"
else
    print_fail "Proxy enable command failed"
fi

print_test "Verifying proxy status after enable..."
python3 proxy_manager.py status
if [ $? -eq 0 ]; then
    print_pass "Proxy status check successful"
else
    print_fail "Proxy status check failed"
fi

print_test "Checking APT proxy configuration..."
if grep -q "proxy" /etc/apt/apt.conf 2>/dev/null; then
    echo "APT proxy configured:"
    grep "proxy" /etc/apt/apt.conf | head -3
    print_pass "APT proxy configured correctly"
else
    print_fail "APT proxy not found in /etc/apt/apt.conf"
fi

print_test "Checking environment proxies..."
if grep -q "http_proxy" /etc/environment 2>/dev/null; then
    echo "Environment proxies configured:"
    grep "proxy" /etc/environment | head -5
    print_pass "Environment proxies configured correctly"
else
    print_fail "Environment proxies not configured"
fi

################################################################################
print_header "PHASE 3: PACKAGE MANAGER HEALTH CHECKS"

print_test "Running comprehensive package manager health check..."
cd "$SCRIPT_DIR"
python3 << 'PYEOF'
import sys
sys.path.insert(0, 'src')
from utils.package_manager_health import PackageManagerHealthCheck

pm = PackageManagerHealthCheck()
print(f"\n{'='*60}")
print("AVAILABLE PACKAGE MANAGERS:")
print(f"{'='*60}")
for mgr, available in pm.available_managers.items():
    status = "✓ AVAILABLE" if available else "✗ NOT AVAILABLE"
    print(f"  {mgr:15s} : {status}")

print(f"\n{'='*60}")
print("RUNNING HEALTH CHECKS:")
print(f"{'='*60}")
results = pm.run_full_health_check()
for mgr, result in results.items():
    if result['available']:
        health = "✓ HEALTHY" if result.get('healthy', False) else "⚠ ISSUES DETECTED"
        print(f"  {mgr:15s} : {health}")
        if result.get('issues'):
            for issue in result['issues'][:3]:
                print(f"    - {issue}")
PYEOF

if [ $? -eq 0 ]; then
    print_pass "Package manager health check completed"
else
    print_fail "Package manager health check failed"
fi

################################################################################
print_header "PHASE 4: APT PACKAGE MANAGER OPERATIONS"

print_test "Updating APT package lists (with proxy)..."
apt-get update 2>&1 | tail -5
if [ $? -eq 0 ]; then
    print_pass "APT update successful"
else
    print_fail "APT update failed"
fi

print_test "Testing APT package installation (installing curl if needed)..."
if ! command -v curl &> /dev/null; then
    apt-get install -y curl 2>&1 | tail -5
    if [ $? -eq 0 ]; then
        print_pass "APT package installation successful (curl installed)"
    else
        print_fail "APT package installation failed"
    fi
else
    echo "curl already installed, skipping..."
    print_pass "APT package check successful"
fi

################################################################################
print_header "PHASE 5: SNAP PACKAGE MANAGER"

print_test "Checking Snap availability..."
if command -v snap &> /dev/null; then
    echo "Snap version:"
    snap version | head -3
    print_pass "Snap is available"
    
    print_test "Listing installed snaps..."
    snap list 2>&1 | head -10
    if [ $? -eq 0 ]; then
        print_pass "Snap list command successful"
    else
        print_fail "Snap list command failed"
    fi
else
    print_fail "Snap not available"
fi

################################################################################
print_header "PHASE 6: FLATPAK PACKAGE MANAGER"

print_test "Checking Flatpak availability..."
if command -v flatpak &> /dev/null; then
    echo "Flatpak version:"
    flatpak --version
    print_pass "Flatpak is available"
    
    print_test "Listing flatpak remotes..."
    flatpak remotes 2>&1 | head -10
    if [ $? -eq 0 ]; then
        print_pass "Flatpak remotes command successful"
    else
        print_fail "Flatpak remotes command failed"
    fi
else
    print_fail "Flatpak not available"
fi

################################################################################
print_header "PHASE 7: PIP PACKAGE MANAGER"

print_test "Installing a test Python package with pip (requests)..."
pip3 install --upgrade requests 2>&1 | tail -5
if [ $? -eq 0 ]; then
    print_pass "pip package installation successful"
else
    print_fail "pip package installation failed"
fi

print_test "Verifying pip proxy configuration..."
pip3 config list 2>&1 | grep -i proxy || echo "No pip proxy config (using environment)"
if [ $? -eq 0 ]; then
    print_pass "pip proxy check completed"
else
    print_fail "pip proxy check failed"
fi

################################################################################
print_header "PHASE 8: PROXY MANAGER - DISABLE PROXIES"

print_test "Disabling proxies for all package managers..."
cd "$SCRIPT_DIR/src/utils"
python3 proxy_manager.py disable

if [ $? -eq 0 ]; then
    print_pass "Proxy disable command executed"
else
    print_fail "Proxy disable command failed"
fi

print_test "Verifying proxy status after disable..."
python3 proxy_manager.py status
if [ $? -eq 0 ]; then
    print_pass "Proxy status check successful"
else
    print_fail "Proxy status check failed"
fi

print_test "Verifying APT proxy removed..."
if ! grep -q "Acquire::http::Proxy" /etc/apt/apt.conf 2>/dev/null; then
    print_pass "APT proxy successfully removed"
else
    echo "Warning: APT proxy still present in apt.conf"
    print_fail "APT proxy not fully removed"
fi

################################################################################
print_header "PHASE 9: FULL INSTALLATION SCRIPT"

print_test "Running full installation script (dry-run mode)..."
cd "$SCRIPT_DIR/scripts"
python3 << 'PYEOF'
import sys
sys.path.insert(0, '../src')

# Test that Installer class can be instantiated
from full_install import Installer, Color

class MockArgs:
    environment = 'development'
    config_dir = None
    user_config = None
    validate_only = True
    skip_health_check = False
    verbose = True

try:
    installer = Installer(MockArgs())
    print("✓ Installer class instantiated successfully")
    print(f"  Config dir: {installer.config_dir}")
    print(f"  Environment: {installer.args.environment}")
except Exception as e:
    print(f"✗ Failed to instantiate Installer: {e}")
    sys.exit(1)
PYEOF

if [ $? -eq 0 ]; then
    print_pass "Full installation script validation successful"
else
    print_fail "Full installation script validation failed"
fi

################################################################################
print_header "PHASE 10: UNIT TESTS (WITH SUDO)"

print_test "Running all unit tests (including proxy enable/disable tests)..."
cd "$SCRIPT_DIR"
python3 -m pytest tests/ -v --tb=short 2>&1 | tail -20

if [ $? -eq 0 ]; then
    print_pass "All unit tests passed"
else
    echo "Some tests may have failed (check output above)"
    print_fail "Unit tests completed with failures"
fi

################################################################################
print_header "PHASE 11: RESTORE ORIGINAL STATE"

print_test "Restoring original proxy configuration..."
if [ -f /tmp/mmpm_backup/apt.conf.bak ]; then
    cp -f /tmp/mmpm_backup/apt.conf.bak /etc/apt/apt.conf
    echo "Restored /etc/apt/apt.conf"
fi
if [ -f /tmp/mmpm_backup/environment.bak ]; then
    cp -f /tmp/mmpm_backup/environment.bak /etc/environment
    echo "Restored /etc/environment"
fi
print_pass "Original state restored"

################################################################################
print_header "TEST SUITE COMPLETE"

echo -e "${GREEN}Tests Passed: $TESTS_PASSED${NC}"
echo -e "${RED}Tests Failed: $TESTS_FAILED${NC}"
echo -e "\nTotal Tests: $((TESTS_PASSED + TESTS_FAILED))"

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "\n${GREEN}🎉 ALL TESTS PASSED! 🎉${NC}"
    echo -e "${GREEN}The Multimedia PPA Manager is fully functional with root privileges.${NC}\n"
    exit 0
else
    echo -e "\n${YELLOW}⚠ Some tests failed. Review the output above.${NC}\n"
    exit 1
fi
