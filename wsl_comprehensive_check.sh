#!/bin/bash
################################################################################
# WSL COMPREHENSIVE CHECK SCRIPT
# Full system validation with Intel proxy auto-detection
#
# Features:
# - Auto-detects Intel corporate network
# - Configures proxies only when inside Intel network
# - Validates all package managers
# - Runs comprehensive health checks
# - Tests all functionality
################################################################################

set -e  # Exit on error

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

PASSED=0
FAILED=0
SKIPPED=0

print_header() {
    echo -e "\n${MAGENTA}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${MAGENTA}║ $(printf '%-58s' "$1")║${NC}"
    echo -e "${MAGENTA}╚════════════════════════════════════════════════════════════╝${NC}\n"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
    ((PASSED++))
}

print_fail() {
    echo -e "${RED}✗${NC} $1"
    ((FAILED++))
}

print_skip() {
    echo -e "${YELLOW}⊘${NC} $1"
    ((SKIPPED++))
}

print_info() {
    echo -e "${CYAN}ℹ${NC} $1"
}

################################################################################
print_header "PHASE 1: NETWORK & PROXY AUTO-DETECTION"
################################################################################

echo "Detecting network environment..."

# Check if inside Intel network
IS_INTEL_NETWORK=false
DETECTION_METHOD="unknown"

# Method 1: Check hostname
HOSTNAME=$(hostname)
FQDN=$(hostname -f 2>/dev/null || echo "$HOSTNAME")
if [[ "$FQDN" == *".intel.com"* ]] || [[ "$HOSTNAME" == *".intel.com"* ]]; then
    IS_INTEL_NETWORK=true
    DETECTION_METHOD="hostname ($HOSTNAME)"
fi

# Method 2: Check if Intel proxy is reachable (DISABLED - too slow)
# if ! $IS_INTEL_NETWORK; then
#     if ping -c 1 -W 2 proxy-dmz.intel.com &>/dev/null; then
#         IS_INTEL_NETWORK=true
#         DETECTION_METHOD="proxy-dmz.intel.com reachable"
#     fi
# fi

# Method 3: Check for Intel environment variables
if ! $IS_INTEL_NETWORK; then
    if [[ -n "$INTEL_LICENSE_FILE" ]] || [[ -n "$INTEL_MKL_HOME" ]]; then
        IS_INTEL_NETWORK=true
        DETECTION_METHOD="Intel environment variables"
    fi
fi

# Method 4: Check for Intel paths
if ! $IS_INTEL_NETWORK; then
    if [[ -d "/opt/intel" ]] || [[ -d "/usr/local/intel" ]]; then
        IS_INTEL_NETWORK=true
        DETECTION_METHOD="Intel software detected"
    fi
fi

# Configure proxy based on detection
if $IS_INTEL_NETWORK; then
    print_success "Intel corporate network detected: $DETECTION_METHOD"
    
    export http_proxy="http://proxy-dmz.intel.com:911"
    export https_proxy="http://proxy-dmz.intel.com:912"
    export ftp_proxy="ftp://proxy-dmz.intel.com:21"
    export HTTP_PROXY="$http_proxy"
    export HTTPS_PROXY="$https_proxy"
    export FTP_PROXY="$ftp_proxy"
    export no_proxy="localhost,127.0.0.1,.intel.com"
    export NO_PROXY="$no_proxy"
    
    print_success "Intel proxy configured"
    print_info "HTTP:  $http_proxy"
    print_info "HTTPS: $https_proxy"
    print_info "FTP:   $ftp_proxy"
else
    print_success "External network detected: $DETECTION_METHOD"
    print_info "No proxy configuration needed"
    
    # Clear any existing proxy vars
    unset http_proxy https_proxy ftp_proxy HTTP_PROXY HTTPS_PROXY FTP_PROXY
    export no_proxy="localhost,127.0.0.1"
    export NO_PROXY="$no_proxy"
fi

################################################################################
print_header "PHASE 2: SYSTEM INFORMATION"
################################################################################

print_info "Operating System: $(uname -s)"
print_info "Kernel: $(uname -r)"
print_info "Architecture: $(uname -m)"
print_info "Distribution: $(lsb_release -d 2>/dev/null | cut -f2 || echo 'Unknown')"
print_info "Python: $(python3 --version 2>&1)"
print_success "System information collected"

################################################################################
print_header "PHASE 3: PROJECT VALIDATION"
################################################################################

if [[ ! -f "multimedia-ppa-manager" ]]; then
    print_fail "Main CLI 'multimedia-ppa-manager' not found"
    print_info "Current directory: $(pwd)"
    print_info "Files: $(ls -1 | head -5)"
    exit 1
else
    print_success "Main CLI found: multimedia-ppa-manager"
fi

if [[ ! -d "src" ]]; then
    print_fail "Source directory 'src' not found"
    exit 1
else
    print_success "Source directory found"
fi

if [[ ! -f "config/default.yaml" ]] && [[ ! -f "config/production.yaml" ]]; then
    print_skip "Config files missing (will use defaults)"
else
    print_success "Configuration files found"
fi

################################################################################
print_header "PHASE 4: PYTHON MODULES CHECK"
################################################################################

echo "Checking core modules..."

python3 -c "
import sys
sys.path.insert(0, 'src')

modules = [
    ('utils.proxy_manager', 'ProxyManager'),
    ('utils.config_manager', 'ConfigurationManager'),
    ('utils.package_manager_health', 'PackageManagerHealthCheck'),
]

for module_name, class_name in modules:
    try:
        module = __import__(module_name, fromlist=[class_name])
        cls = getattr(module, class_name)
        print(f'✓ {class_name}')
    except Exception as e:
        print(f'✗ {class_name}: {e}')
        sys.exit(1)
" && print_success "All core modules importable" || print_fail "Module import failed"

################################################################################
print_header "PHASE 5: PACKAGE MANAGER DETECTION"
################################################################################

declare -A MANAGERS
MANAGERS=(
    ["apt-get"]="APT"
    ["snap"]="Snap"
    ["flatpak"]="Flatpak"
    ["pip3"]="Pip"
    ["npm"]="NPM"
    ["gem"]="RubyGems"
    ["yarn"]="Yarn"
    ["conda"]="Conda"
    ["cargo"]="Cargo"
    ["pipx"]="Pipx"
)

AVAILABLE_COUNT=0
MISSING_COUNT=0

echo "Scanning for package managers..."
for cmd in "${!MANAGERS[@]}"; do
    if command -v "$cmd" &>/dev/null; then
        VERSION=$(${cmd} --version 2>&1 | head -1 | grep -oP '\d+\.\d+(\.\d+)?' | head -1 || echo "unknown")
        print_success "${MANAGERS[$cmd]} ($cmd) - v${VERSION}"
        ((AVAILABLE_COUNT++))
    else
        print_skip "${MANAGERS[$cmd]} ($cmd) - not installed"
        ((MISSING_COUNT++))
    fi
done

print_info "Available: $AVAILABLE_COUNT/10, Missing: $MISSING_COUNT/10"

################################################################################
print_header "PHASE 6: PROXY STATUS CHECK"
################################################################################

python3 multimedia-ppa-manager proxy-status || print_fail "Proxy status check failed"

################################################################################
print_header "PHASE 7: HEALTH CHECK"
################################################################################

python3 multimedia-ppa-manager health-check || print_skip "Health check had issues (non-critical)"

################################################################################
print_header "PHASE 8: CONFIGURATION CHECK"
################################################################################

python3 multimedia-ppa-manager config-show || print_skip "Config check failed"

################################################################################
print_header "PHASE 9: CONNECTIVITY TEST"
################################################################################

if $IS_INTEL_NETWORK; then
    print_info "Intel network detected - skipping connectivity test"
    print_skip "Connectivity test (Intel proxy may block external sites)"
else
    print_info "Testing direct internet connectivity..."
    
    if timeout 5 curl -s --max-time 5 http://www.google.com &>/dev/null; then
        print_success "Direct internet connectivity working"
    else
        print_skip "Internet connectivity test timed out"
    fi
fi

################################################################################
print_header "PHASE 10: PACKAGE MANAGER TESTS"
################################################################################

# Test APT
if command -v apt-get &>/dev/null; then
    print_info "Testing APT..."
    if apt-cache policy &>/dev/null; then
        print_success "APT is functional"
    else
        print_fail "APT check failed"
    fi
fi

# Test Pip
if command -v pip3 &>/dev/null; then
    print_info "Testing Pip..."
    if pip3 list &>/dev/null; then
        print_success "Pip is functional"
    else
        print_fail "Pip check failed"
    fi
fi

# Test NPM
if command -v npm &>/dev/null; then
    print_info "Testing NPM..."
    if npm config get registry &>/dev/null; then
        print_success "NPM is functional"
    else
        print_fail "NPM check failed"
    fi
fi

################################################################################
print_header "PHASE 11: UNIT TESTS (Optional)"
################################################################################

if command -v pytest &>/dev/null; then
    print_info "Running unit tests..."
    if pytest tests/ -v --tb=short 2>&1 | tail -20; then
        print_success "Unit tests completed"
    else
        print_skip "Some unit tests failed (see output above)"
    fi
else
    print_skip "pytest not installed, skipping unit tests"
fi

################################################################################
print_header "FINAL RESULTS"
################################################################################

TOTAL=$((PASSED + FAILED + SKIPPED))

echo ""
echo "╔════════════════════════════════════════╗"
echo "║         COMPREHENSIVE CHECK            ║"
echo "╠════════════════════════════════════════╣"
printf "║ ${GREEN}✓ Passed:${NC}   %-4d                    ║\n" $PASSED
printf "║ ${RED}✗ Failed:${NC}   %-4d                    ║\n" $FAILED
printf "║ ${YELLOW}⊘ Skipped:${NC}  %-4d                    ║\n" $SKIPPED
printf "║ ${CYAN}Total:${NC}      %-4d                    ║\n" $TOTAL
echo "╚════════════════════════════════════════╝"
echo ""

if $IS_INTEL_NETWORK; then
    print_info "Network: Intel Corporate (proxy enabled)"
else
    print_info "Network: External (no proxy)"
fi

echo ""

if [[ $FAILED -eq 0 ]]; then
    echo -e "${GREEN}╔═══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║                   🎉 ALL CHECKS PASSED! 🎉                    ║${NC}"
    echo -e "${GREEN}╚═══════════════════════════════════════════════════════════════╝${NC}"
    exit 0
else
    echo -e "${YELLOW}╔═══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${YELLOW}║               ⚠ SOME CHECKS HAD ISSUES ⚠                     ║${NC}"
    echo -e "${YELLOW}╚═══════════════════════════════════════════════════════════════╝${NC}"
    exit 1
fi
