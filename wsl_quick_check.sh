#!/bin/bash
################################################################################
# QUICK WSL VALIDATION (30 seconds)
# Fast validation without slow network tests
################################################################################

set -e

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

PASSED=0
FAILED=0

check() {
    if $1; then
        echo -e "${GREEN}✓${NC} $2"
        ((PASSED++))
    else
        echo -e "${RED}✗${NC} $2"
        ((FAILED++))
    fi
}

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║          QUICK WSL VALIDATION (30s)                        ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# 1. Network Detection
echo -e "${CYAN}[1/8]${NC} Network Detection..."
HOSTNAME=$(hostname)
if [[ "$HOSTNAME" == *".intel.com"* ]] || [[ "$HOSTNAME" == "soc-"* ]]; then
    IS_INTEL=true
    check true "Intel network detected: $HOSTNAME"
    export http_proxy="http://proxy-dmz.intel.com:911"
    export https_proxy="http://proxy-dmz.intel.com:912"
    export HTTP_PROXY="$http_proxy"
    export HTTPS_PROXY="$https_proxy"
    echo -e "  ${CYAN}→${NC} Proxy configured: $http_proxy"
else
    IS_INTEL=false
    check true "External network: $HOSTNAME"
    echo -e "  ${CYAN}→${NC} No proxy needed"
fi

# 2. Python Check
echo -e "\n${CYAN}[2/8]${NC} Python Environment..."
check "command -v python3 &>/dev/null" "Python3 available"
PY_VER=$(python3 --version 2>&1 | grep -oP '\d+\.\d+' || echo "")
echo -e "  ${CYAN}→${NC} Version: $PY_VER"

# 3. Project Structure
echo -e "\n${CYAN}[3/8]${NC} Project Structure..."
check "test -f multimedia-ppa-manager" "Main CLI exists"
check "test -d src/utils" "Source directory exists"
check "test -d config" "Config directory exists"

# 4. Core Modules
echo -e "\n${CYAN}[4/8]${NC} Core Modules..."
python3 -c "import sys; sys.path.insert(0, 'src'); from utils.proxy_manager import ProxyManager" 2>/dev/null
check "test $? -eq 0" "ProxyManager imports"

python3 -c "import sys; sys.path.insert(0, 'src'); from utils.config_manager import ConfigurationManager" 2>/dev/null
check "test $? -eq 0" "ConfigurationManager imports"

python3 -c "import sys; sys.path.insert(0, 'src'); from utils.package_manager_health import PackageManagerHealthCheck" 2>/dev/null
check "test $? -eq 0" "PackageManagerHealthCheck imports"

# 5. Package Managers (Quick Check)
echo -e "\n${CYAN}[5/8]${NC} Package Managers..."
PM_COUNT=0
for cmd in apt-get snap flatpak pip3 npm conda cargo pipx; do
    if command -v $cmd &>/dev/null; then
        ((PM_COUNT++))
    fi
done
check "test $PM_COUNT -ge 4" "$PM_COUNT/10 package managers available"

# 6. CLI Commands
echo -e "\n${CYAN}[6/8]${NC} CLI Commands..."
timeout 5 python3 multimedia-ppa-manager --version &>/dev/null
check "test $? -eq 0" "CLI --version works"

# 7. Proxy Status (Quick)
echo -e "\n${CYAN}[7/8]${NC} Proxy Status..."
timeout 5 python3 multimedia-ppa-manager proxy-status &>/dev/null
check "test $? -eq 0" "Proxy status command works"

# 8. Configuration
echo -e "\n${CYAN}[8/8]${NC} Configuration..."
if [[ -f "config/production.yaml" ]] || [[ -f "config/default.yaml" ]]; then
    check true "Config files present"
else
    check false "Config files missing"
fi

# Results
echo ""
echo "╔════════════════════════════════════════╗"
echo "║         VALIDATION RESULTS             ║"
echo "╠════════════════════════════════════════╣"
printf "║ ${GREEN}✓ Passed:${NC}   %-4d                    ║\n" $PASSED
printf "║ ${RED}✗ Failed:${NC}   %-4d                    ║\n" $FAILED
echo "╚════════════════════════════════════════╝"
echo ""

if [[ $FAILED -eq 0 ]]; then
    echo -e "${GREEN}✅ WSL environment ready!${NC}"
    if $IS_INTEL; then
        echo -e "${CYAN}🌐 Intel proxy auto-configured${NC}"
    fi
    exit 0
else
    echo -e "${YELLOW}⚠️  Some checks failed${NC}"
    exit 1
fi
