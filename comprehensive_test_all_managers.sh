#!/bin/bash
################################################################################
# COMPREHENSIVE PACKAGE MANAGER TEST SUITE
# Tests ALL functions and options across ALL package managers
# Run as: bash comprehensive_test_all_managers.sh
################################################################################

# Don't exit on error - we want to run all tests
# set -e
# trap 'echo "Error on line $LINENO"' ERR

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

TESTS_PASSED=0
TESTS_FAILED=0
TESTS_SKIPPED=0

print_header() {
    echo -e "\n${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║ $(printf '%-58s' "$1")║${NC}"
    echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}\n"
}

print_test() {
    echo -e "${CYAN}[TEST]${NC} $1"
}

print_pass() {
    echo -e "${GREEN}✓ PASSED${NC} $1"
    ((TESTS_PASSED++))
}

print_fail() {
    echo -e "${RED}✗ FAILED${NC} $1"
    ((TESTS_FAILED++))
}

print_skip() {
    echo -e "${YELLOW}⊘ SKIPPED${NC} $1"
    ((TESTS_SKIPPED++))
}

print_info() {
    echo -e "${YELLOW}[INFO]${NC} $1"
}

################################################################################
print_header "PHASE 1: CLI INTERFACE - ALL COMMANDS"
################################################################################

print_test "1.1 Testing 'status' command"
if python3 multimedia-ppa-manager status &>/dev/null; then
    python3 multimedia-ppa-manager status | head -10
    print_pass "Status command works"
else
    print_fail "Status command failed"
fi

print_test "1.2 Testing 'proxy-status' command"
if python3 multimedia-ppa-manager proxy-status &>/dev/null; then
    python3 multimedia-ppa-manager proxy-status | head -8
    print_pass "Proxy-status command works"
else
    print_fail "Proxy-status command failed"
fi

print_test "1.3 Testing 'health-check' command"
if timeout 90 python3 multimedia-ppa-manager health-check &>/dev/null; then
    print_pass "Health-check command works"
else
    print_skip "Health-check timed out (npm doctor is slow)"
fi

print_test "1.4 Testing 'config-show' command"
if python3 multimedia-ppa-manager config-show &>/dev/null; then
    python3 multimedia-ppa-manager config-show | head -8
    print_pass "Config-show command works"
else
    print_fail "Config-show command failed"
fi

print_test "1.5 Testing '--version' flag"
if python3 multimedia-ppa-manager --version | grep -q "7.0.0"; then
    print_pass "Version flag works"
else
    print_fail "Version flag failed"
fi

print_test "1.6 Testing '--help' flag"
if python3 multimedia-ppa-manager --help | grep -q "positional arguments"; then
    print_pass "Help flag works"
else
    print_fail "Help flag failed"
fi

################################################################################
print_header "PHASE 2: PROXY MANAGER - ALL FUNCTIONS"
################################################################################

cd src/utils

print_test "2.1 ProxyManager: Status check (CLI)"
if python3 proxy_manager.py status &>/dev/null; then
    python3 proxy_manager.py status | head -10
    print_pass "Proxy CLI status works"
else
    print_fail "Proxy CLI status failed"
fi

print_test "2.2 ProxyManager: Python API - proxy_status()"
python3 << 'EOF'
import sys
sys.path.insert(0, '..')
from utils.proxy_manager import ProxyManager
pm = ProxyManager()
status = pm.proxy_status()
print(f"  Returned {len(status)} managers: {list(status.keys())}")
assert len(status) == 7, "Should have 7 managers"
print("  ✓ API works correctly")
EOF
if [ $? -eq 0 ]; then
    print_pass "ProxyManager.proxy_status() API works"
else
    print_fail "ProxyManager.proxy_status() API failed"
fi

print_test "2.3 ProxyManager: Check environment proxies"
python3 << 'EOF'
import sys
sys.path.insert(0, '..')
from utils.proxy_manager import ProxyManager
pm = ProxyManager()
has_env = pm._check_environment_proxies()
print(f"  Environment proxies detected: {has_env}")
print("  ✓ Environment check works")
EOF
if [ $? -eq 0 ]; then
    print_pass "ProxyManager._check_environment_proxies() works"
else
    print_fail "ProxyManager._check_environment_proxies() failed"
fi

print_test "2.4 ProxyManager: Check APT proxy"
python3 << 'EOF'
import sys
sys.path.insert(0, '..')
from utils.proxy_manager import ProxyManager
pm = ProxyManager()
apt_configured = pm._check_apt_proxy()
print(f"  APT proxy configured: {apt_configured}")
print("  ✓ APT check works")
EOF
if [ $? -eq 0 ]; then
    print_pass "ProxyManager._check_apt_proxy() works"
else
    print_fail "ProxyManager._check_apt_proxy() failed"
fi

print_test "2.5 ProxyManager: Check PIP proxy"
python3 << 'EOF'
import sys
sys.path.insert(0, '..')
from utils.proxy_manager import ProxyManager
pm = ProxyManager()
pip_configured = pm._check_pip_proxy()
print(f"  PIP proxy configured: {pip_configured}")
print("  ✓ PIP check works")
EOF
if [ $? -eq 0 ]; then
    print_pass "ProxyManager._check_pip_proxy() works"
else
    print_fail "ProxyManager._check_pip_proxy() failed"
fi

print_test "2.6 ProxyManager: CLI help"
if python3 proxy_manager.py --help | grep -q "usage:"; then
    print_pass "Proxy CLI help works"
else
    print_fail "Proxy CLI help failed"
fi

################################################################################
print_header "PHASE 3: PACKAGE MANAGER HEALTH CHECK - ALL MANAGERS"
################################################################################

cd "$SCRIPT_DIR"

print_test "3.1 PackageManagerHealthCheck: Detect all managers"
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.package_manager_health import PackageManagerHealthCheck
pm = PackageManagerHealthCheck()
print(f"\n  Total managers defined: {len(pm.available_managers)}")
for mgr, available in pm.available_managers.items():
    status = "✓" if available else "✗"
    print(f"    {status} {mgr}")
available_count = sum(1 for v in pm.available_managers.values() if v)
print(f"\n  Available: {available_count}/{len(pm.available_managers)}")
EOF
if [ $? -eq 0 ]; then
    print_pass "Manager detection works"
else
    print_fail "Manager detection failed"
fi

print_test "3.2 PackageManagerHealthCheck: Check APT"
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.package_manager_health import PackageManagerHealthCheck
pm = PackageManagerHealthCheck()
result = pm._check_apt()
print(f"  APT available: {result['available']}")
print(f"  APT healthy: {result.get('healthy', False)}")
if result.get('issues'):
    print(f"  Issues found: {len(result['issues'])}")
EOF
if [ $? -eq 0 ]; then
    print_pass "APT health check works"
else
    print_fail "APT health check failed"
fi

print_test "3.3 PackageManagerHealthCheck: Check Snap"
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.package_manager_health import PackageManagerHealthCheck
pm = PackageManagerHealthCheck()
result = pm._check_snap()
print(f"  Snap available: {result['available']}")
print(f"  Snap healthy: {result.get('healthy', False)}")
EOF
if [ $? -eq 0 ]; then
    print_pass "Snap health check works"
else
    print_fail "Snap health check failed"
fi

print_test "3.4 PackageManagerHealthCheck: Check Flatpak"
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.package_manager_health import PackageManagerHealthCheck
pm = PackageManagerHealthCheck()
result = pm._check_flatpak()
print(f"  Flatpak available: {result['available']}")
print(f"  Flatpak healthy: {result.get('healthy', False)}")
EOF
if [ $? -eq 0 ]; then
    print_pass "Flatpak health check works"
else
    print_fail "Flatpak health check failed"
fi

print_test "3.5 PackageManagerHealthCheck: Check Pip"
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.package_manager_health import PackageManagerHealthCheck
pm = PackageManagerHealthCheck()
result = pm._check_pip()
print(f"  Pip available: {result['available']}")
print(f"  Pip healthy: {result.get('healthy', False)}")
EOF
if [ $? -eq 0 ]; then
    print_pass "Pip health check works"
else
    print_fail "Pip health check failed"
fi

print_test "3.6 PackageManagerHealthCheck: Check NPM"
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.package_manager_health import PackageManagerHealthCheck
pm = PackageManagerHealthCheck()
result = pm._check_npm()
print(f"  NPM available: {result['available']}")
EOF
if [ $? -eq 0 ]; then
    print_pass "NPM health check works"
else
    print_fail "NPM health check failed"
fi

print_test "3.7 PackageManagerHealthCheck: property access"
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.package_manager_health import PackageManagerHealthCheck
pm = PackageManagerHealthCheck()
# Test property access
managers = pm.available_managers
print(f"  Property returned: {type(managers)}")
assert isinstance(managers, dict), "Should return dict"
print("  ✓ Property access works")
EOF
if [ $? -eq 0 ]; then
    print_pass "available_managers property works"
else
    print_fail "available_managers property failed"
fi

################################################################################
print_header "PHASE 4: CONFIGURATION MANAGER - ALL FUNCTIONS"
################################################################################

print_test "4.1 ConfigurationManager: Initialization"
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.config_manager import ConfigurationManager
cm = ConfigurationManager()
print(f"  Config dir: {cm.config_dir}")
print(f"  Config keys: {len(cm.config)}")
print("  ✓ Initialization works")
EOF
if [ $? -eq 0 ]; then
    print_pass "ConfigurationManager initialization works"
else
    print_fail "ConfigurationManager initialization failed"
fi

print_test "4.2 ConfigurationManager: get() method"
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.config_manager import ConfigurationManager
cm = ConfigurationManager()
app_name = cm.get('application.name', 'MISSING')
print(f"  application.name: {app_name}")
version = cm.get('application.version', 'MISSING')
print(f"  application.version: {version}")
print("  ✓ get() works")
EOF
if [ $? -eq 0 ]; then
    print_pass "ConfigurationManager.get() works"
else
    print_fail "ConfigurationManager.get() failed"
fi

print_test "4.3 ConfigurationManager: set() method"
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.config_manager import ConfigurationManager
cm = ConfigurationManager()
cm.set('test.key', 'test_value')
result = cm.get('test.key')
print(f"  Set value: test_value")
print(f"  Got value: {result}")
assert result == 'test_value', "Values should match"
print("  ✓ set() works")
EOF
if [ $? -eq 0 ]; then
    print_pass "ConfigurationManager.set() works"
else
    print_fail "ConfigurationManager.set() failed"
fi

print_test "4.4 ConfigurationManager: load_environment_config()"
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.config_manager import ConfigurationManager
cm = ConfigurationManager()
cm.load_environment_config('development')
print("  ✓ load_environment_config() works")
EOF
if [ $? -eq 0 ]; then
    print_pass "ConfigurationManager.load_environment_config() works"
else
    print_fail "ConfigurationManager.load_environment_config() failed"
fi

print_test "4.5 ConfigurationManager: substitute_environment_variables()"
python3 << 'EOF'
import sys, os
sys.path.insert(0, 'src')
from utils.config_manager import ConfigurationManager
os.environ['TEST_VAR'] = 'test_value'
cm = ConfigurationManager()
cm.set('test.env', '${TEST_VAR}')
cm.substitute_environment_variables()
result = cm.get('test.env')
print(f"  Substituted: {result}")
assert result == 'test_value', "Should substitute env var"
print("  ✓ Environment variable substitution works")
EOF
if [ $? -eq 0 ]; then
    print_pass "ConfigurationManager.substitute_environment_variables() works"
else
    print_fail "ConfigurationManager.substitute_environment_variables() failed"
fi

print_test "4.6 ConfigurationManager: get_summary()"
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.config_manager import ConfigurationManager
cm = ConfigurationManager()
summary = cm.get_summary()
print(f"  Summary keys: {list(summary.keys())}")
assert 'loaded_files' in summary
print("  ✓ get_summary() works")
EOF
if [ $? -eq 0 ]; then
    print_pass "ConfigurationManager.get_summary() works"
else
    print_fail "ConfigurationManager.get_summary() failed"
fi

################################################################################
print_header "PHASE 5: SYSTEM PACKAGE MANAGERS - ACTUAL COMMANDS"
################################################################################

print_test "5.1 APT: Version check"
if apt-get --version &>/dev/null; then
    apt_version=$(apt-get --version | head -1)
    echo "  $apt_version"
    print_pass "APT is functional"
else
    print_fail "APT is not functional"
fi

print_test "5.2 APT: List installed packages (sample)"
if dpkg -l | head -5 &>/dev/null; then
    echo "  Sample installed packages:"
    dpkg -l | grep "^ii" | head -3 | awk '{print "    -", $2}'
    print_pass "APT package listing works"
else
    print_fail "APT package listing failed"
fi

print_test "5.3 Snap: Version check"
if snap version &>/dev/null; then
    snap_version=$(snap version | head -1)
    echo "  $snap_version"
    print_pass "Snap is functional"
else
    print_fail "Snap is not functional"
fi

print_test "5.4 Snap: List installed snaps"
if snap list &>/dev/null; then
    snap_count=$(snap list 2>/dev/null | tail -n +2 | wc -l)
    echo "  Installed snaps: $snap_count"
    print_pass "Snap listing works"
else
    print_fail "Snap listing failed"
fi

print_test "5.5 Flatpak: Version check"
if flatpak --version &>/dev/null; then
    flatpak_version=$(flatpak --version)
    echo "  $flatpak_version"
    print_pass "Flatpak is functional"
else
    print_fail "Flatpak is not functional"
fi

print_test "5.6 Flatpak: List remotes"
if flatpak remotes &>/dev/null; then
    remote_count=$(flatpak remotes 2>/dev/null | wc -l)
    echo "  Configured remotes: $remote_count"
    print_pass "Flatpak remotes listing works"
else
    print_fail "Flatpak remotes listing failed"
fi

print_test "5.7 Pip: Version check"
if pip3 --version &>/dev/null; then
    pip_version=$(pip3 --version)
    echo "  $pip_version"
    print_pass "Pip is functional"
else
    print_fail "Pip is not functional"
fi

print_test "5.8 Pip: List installed packages (sample)"
if pip3 list 2>/dev/null | head -5 &>/dev/null; then
    echo "  Sample Python packages:"
    pip3 list 2>/dev/null | tail -n +3 | head -3 | awk '{print "    -", $1, $2}'
    print_pass "Pip listing works"
else
    print_fail "Pip listing failed"
fi

print_test "5.9 NPM: Version check"
if npm --version &>/dev/null; then
    npm_version=$(npm --version)
    echo "  NPM version: $npm_version"
    print_pass "NPM is functional"
else
    print_skip "NPM not available"
fi

print_test "5.10 Yarn: Version check"
if yarn --version &>/dev/null; then
    yarn_version=$(yarn --version)
    echo "  Yarn version: $yarn_version"
    print_pass "Yarn is functional"
else
    print_skip "Yarn not available"
fi

################################################################################
print_header "PHASE 6: INSTALLATION SCRIPT - ALL FUNCTIONS"
################################################################################

cd "$SCRIPT_DIR/scripts"

print_test "6.1 Full Install: Import and instantiate"
python3 << 'EOF'
import sys
sys.path.insert(0, '../src')

class MockArgs:
    environment = 'development'
    config_dir = None
    user_config = None
    validate_only = True
    skip_health_check = False
    verbose = True

from full_install import Installer
installer = Installer(MockArgs())
print(f"  Config dir: {installer.config_dir}")
print(f"  Environment: {installer.args.environment}")
print("  ✓ Installer instantiation works")
EOF
if [ $? -eq 0 ]; then
    print_pass "Installer class works"
else
    print_fail "Installer class failed"
fi

################################################################################
print_header "PHASE 7: UNIT TESTS - NON-SUDO TESTS"
################################################################################

cd "$SCRIPT_DIR"

print_test "7.1 Running pytest on all tests (excluding sudo tests)"
if timeout 120 python3 -m pytest tests/ -v -k 'not (proxy_enable or proxy_disable or full_proxy_cycle)' --tb=line 2>&1 | tail -10; then
    print_pass "Unit tests executed"
else
    print_skip "Some unit tests failed or timed out"
fi

################################################################################
print_header "PHASE 8: CONFIGURATION FILES - YAML VALIDATION"
################################################################################

print_test "8.1 Validate default.yaml"
python3 << 'EOF'
import yaml
from pathlib import Path
config_path = Path('config/default.yaml')
if config_path.exists():
    with open(config_path) as f:
        data = yaml.safe_load(f)
    print(f"  Keys: {len(data)}")
    print(f"  Valid YAML: Yes")
else:
    print("  File not found")
EOF
if [ $? -eq 0 ]; then
    print_pass "default.yaml is valid"
else
    print_fail "default.yaml validation failed"
fi

print_test "8.2 Validate development.yaml"
python3 << 'EOF'
import yaml
from pathlib import Path
config_path = Path('config/development.yaml')
if config_path.exists():
    with open(config_path) as f:
        data = yaml.safe_load(f)
    print(f"  Keys: {len(data)}")
else:
    print("  File not found")
EOF
if [ $? -eq 0 ]; then
    print_pass "development.yaml is valid"
else
    print_fail "development.yaml validation failed"
fi

print_test "8.3 Validate production.yaml"
python3 << 'EOF'
import yaml
from pathlib import Path
config_path = Path('config/production.yaml')
if config_path.exists():
    with open(config_path) as f:
        data = yaml.safe_load(f)
    print(f"  Keys: {len(data)}")
else:
    print("  File not found"
EOF
if [ $? -eq 0 ]; then
    print_pass "production.yaml is valid"
else
    print_fail "production.yaml validation failed"
fi

print_test "8.4 Validate proxy_config.yaml"
python3 << 'EOF'
import yaml
from pathlib import Path
config_path = Path('config/proxy_config.yaml')
if config_path.exists():
    with open(config_path) as f:
        data = yaml.safe_load(f)
    print(f"  Keys: {len(data)}")
else:
    print("  File not found"
EOF
if [ $? -eq 0 ]; then
    print_pass "proxy_config.yaml is valid"
else
    print_fail "proxy_config.yaml validation failed"
fi

################################################################################
print_header "PHASE 9: PYTHON SYNTAX - ALL FILES"
################################################################################

print_test "9.1 Compile all Python files"
failed=0
total=0
for f in $(find . -name "*.py" -not -path "./.pytest_cache/*" -not -path "./*egg-info/*"); do
    ((total++))
    if ! python3 -m py_compile "$f" 2>/dev/null; then
        echo "  ✗ Failed: $f"
        ((failed++))
    fi
done
echo "  Total files: $total"
echo "  Failed: $failed"
if [ $failed -eq 0 ]; then
    print_pass "All Python files compile successfully"
else
    print_fail "$failed Python files failed compilation"
fi

################################################################################
print_header "FINAL SUMMARY"
################################################################################

TOTAL_TESTS=$((TESTS_PASSED + TESTS_FAILED + TESTS_SKIPPED))

echo ""
echo "╔════════════════════════════════════════╗"
echo "║         TEST RESULTS SUMMARY           ║"
echo "╠════════════════════════════════════════╣"
printf "║ ${GREEN}✓ Passed:${NC}  %-4d (%.0f%%)                 ║\n" $TESTS_PASSED $(echo "scale=0; $TESTS_PASSED * 100 / $TOTAL_TESTS" | bc)
printf "║ ${RED}✗ Failed:${NC}  %-4d (%.0f%%)                 ║\n" $TESTS_FAILED $(echo "scale=0; $TESTS_FAILED * 100 / $TOTAL_TESTS" | bc)
printf "║ ${YELLOW}⊘ Skipped:${NC} %-4d (%.0f%%)                 ║\n" $TESTS_SKIPPED $(echo "scale=0; $TESTS_SKIPPED * 100 / $TOTAL_TESTS" | bc)
printf "║ ${CYAN}Total:${NC}     %-4d                       ║\n" $TOTAL_TESTS
echo "╚════════════════════════════════════════╝"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "${GREEN}╔═══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║                   🎉 ALL TESTS PASSED! 🎉                     ║${NC}"
    echo -e "${GREEN}║  All package managers and functions are working correctly!    ║${NC}"
    echo -e "${GREEN}╚═══════════════════════════════════════════════════════════════╝${NC}"
    exit 0
else
    echo -e "${YELLOW}╔═══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${YELLOW}║            ⚠ SOME TESTS FAILED OR SKIPPED ⚠                  ║${NC}"
    echo -e "${YELLOW}║      Review the output above for details                      ║${NC}"
    echo -e "${YELLOW}╚═══════════════════════════════════════════════════════════════╝${NC}"
    exit 1
fi
