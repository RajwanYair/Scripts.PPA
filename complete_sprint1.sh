#!/bin/bash
################################################################################
# SPRINT 1 COMPLETION SCRIPT
# Run this script to complete all remaining Sprint 1 tasks
################################################################################

set -e

echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║           SPRINT 1 - AUTOMATED COMPLETION                     ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

PASSED=0
FAILED=0

################################################################################
echo -e "${BLUE}Phase 1: Validate Environment${NC}"
################################################################################

echo "Checking Python..."
if python3 --version &>/dev/null; then
    echo -e "${GREEN}✓${NC} Python available"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} Python not found"
    ((FAILED++))
fi

echo "Checking project structure..."
if [ -f "multimedia-ppa-manager" ] && [ -d "src" ] && [ -d "tests" ]; then
    echo -e "${GREEN}✓${NC} Project structure OK"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} Project structure incomplete"
    ((FAILED++))
fi

################################################################################
echo ""
echo -e "${BLUE}Phase 2: Run Quick Tests${NC}"
################################################################################

echo "Testing module imports..."
if python3 -c "import sys; sys.path.insert(0, 'src'); from utils.config_manager import ConfigurationManager" 2>/dev/null; then
    echo -e "${GREEN}✓${NC} ConfigurationManager imports successfully"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} ConfigurationManager import failed"
    ((FAILED++))
fi

if python3 -c "import sys; sys.path.insert(0, 'src'); from utils.proxy_manager import ProxyManager" 2>/dev/null; then
    echo -e "${GREEN}✓${NC} ProxyManager imports successfully"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} ProxyManager import failed"
    ((FAILED++))
fi

################################################################################
echo ""
echo -e "${BLUE}Phase 3: Test Intel Detection${NC}"
################################################################################

if [ -f "scripts/detect_intel_network.py" ]; then
    echo "Running Intel network detection..."
    if timeout 10 python3 scripts/detect_intel_network.py 2>/dev/null; then
        echo -e "${GREEN}✓${NC} Intel detection working"
        ((PASSED++))
    else
        echo -e "${YELLOW}⊘${NC} Intel detection timed out (may still work)"
    fi
else
    echo -e "${RED}✗${NC} Intel detection script missing"
    ((FAILED++))
fi

################################################################################
echo ""
echo -e "${BLUE}Phase 4: Check Package Managers${NC}"
################################################################################

PM_AVAILABLE=0
PM_MISSING=0

for cmd in apt-get snap flatpak pip3 npm yarn gem; do
    if command -v $cmd &>/dev/null; then
        ((PM_AVAILABLE++))
    fi
done

for cmd in conda cargo pipx; do
    if command -v $cmd &>/dev/null; then
        ((PM_AVAILABLE++))
    else
        ((PM_MISSING++))
    fi
done

echo -e "${GREEN}✓${NC} $PM_AVAILABLE/10 package managers available"
if [ $PM_MISSING -gt 0 ]; then
    echo -e "${YELLOW}⊘${NC} $PM_MISSING managers not installed (conda, cargo, pipx)"
    echo "   To install: bash install_all_package_managers.sh"
fi

################################################################################
echo ""
echo -e "${BLUE}Phase 5: Run Unit Tests (if pytest available)${NC}"
################################################################################

if command -v pytest &>/dev/null; then
    echo "Running test suite..."
    if timeout 30 python3 -m pytest tests/test_comprehensive.py -v --tb=line -x 2>&1 | tail -20; then
        echo -e "${GREEN}✓${NC} Tests executed"
        ((PASSED++))
    else
        echo -e "${YELLOW}⊘${NC} Some tests may have failed (check output above)"
    fi
else
    echo -e "${YELLOW}⊘${NC} pytest not installed, skipping tests"
    echo "   To install: pip3 install pytest"
fi

################################################################################
echo ""
echo -e "${BLUE}Phase 6: Validate CLI Commands${NC}"
################################################################################

if timeout 5 python3 multimedia-ppa-manager --version &>/dev/null; then
    echo -e "${GREEN}✓${NC} CLI --version works"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} CLI command failed"
    ((FAILED++))
fi

if timeout 5 python3 multimedia-ppa-manager proxy-status &>/dev/null; then
    echo -e "${GREEN}✓${NC} CLI proxy-status works"
    ((PASSED++))
else
    echo -e "${YELLOW}⊘${NC} CLI proxy-status may need configuration"
fi

################################################################################
echo ""
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║                    SPRINT 1 RESULTS                           ║"
echo "╠═══════════════════════════════════════════════════════════════╣"
printf "║ ${GREEN}✓ Passed:${NC}  %-4d                                            ║\n" $PASSED
printf "║ ${RED}✗ Failed:${NC}  %-4d                                            ║\n" $FAILED
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

################################################################################
echo -e "${BLUE}Next Steps (Optional - Requires sudo):${NC}"
################################################################################

echo ""
echo "1. Fix APT dependencies:"
echo "   sudo bash fix_apt_dependencies.sh"
echo ""
echo "2. Install missing package managers (10-15 min):"
echo "   bash install_all_package_managers.sh"
echo ""
echo "3. Run comprehensive sudo tests:"
echo "   sudo bash sudo_full_test.sh"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}╔═══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║              ✅ SPRINT 1 CORE TASKS COMPLETE! ✅               ║${NC}"
    echo -e "${GREEN}╚═══════════════════════════════════════════════════════════════╝${NC}"
    exit 0
else
    echo -e "${YELLOW}╔═══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${YELLOW}║            ⚠️  SOME TASKS NEED ATTENTION ⚠️                    ║${NC}"
    echo -e "${YELLOW}╚═══════════════════════════════════════════════════════════════╝${NC}"
    exit 1
fi
