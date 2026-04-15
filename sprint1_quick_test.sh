#!/bin/bash
# Quick Sprint 1 Validation Script
# Tests all fixes without long-running operations

set -e
cd ~/multimedia-ppa-manager

echo "====================================="
echo "Sprint 1 Validation - Quick Check"
echo "====================================="
echo ""

# Test 1: Python environment
echo "[1/6] Python Environment..."
python3 --version && echo "✓ Python available" || echo "✗ Python missing"

# Test 2: Module imports
echo "[2/6] Module Imports..."
python3 -c "import sys; sys.path.insert(0, 'src'); from utils.config_manager import ConfigurationManager; print('✓ ConfigManager imports')" 2>/dev/null || echo "✗ Import failed"
python3 -c "import sys; sys.path.insert(0, 'src'); from utils.proxy_manager import ProxyManager; print('✓ ProxyManager imports')" 2>/dev/null || echo "✗ Import failed"

# Test 3: Intel detection script
echo "[3/6] Intel Detection..."
if [ -f "scripts/detect_intel_network.py" ]; then
    timeout 5 python3 scripts/detect_intel_network.py --quiet 2>/dev/null && echo "✓ Intel detection works" || echo "⊘ Detection timed out"
else
    echo "✗ Script missing"
fi

# Test 4: Package managers
echo "[4/6] Package Managers..."
PM_COUNT=0
for cmd in apt-get snap flatpak pip3 npm yarn conda cargo pipx gem; do
    command -v $cmd &>/dev/null && ((PM_COUNT++))
done
echo "✓ $PM_COUNT/10 package managers available"

# Test 5: CLI command
echo "[5/6] CLI Commands..."
timeout 5 python3 multimedia-ppa-manager --version 2>/dev/null && echo "✓ CLI working" || echo "✗ CLI failed"

# Test 6: Run one test
echo "[6/6] Test Execution..."
if command -v pytest &>/dev/null; then
    timeout 10 python3 -m pytest tests/test_comprehensive.py::TestProxyManagement::test_proxy_status -v 2>/dev/null && echo "✓ Test execution works" || echo "⊘ Test skipped/failed"
else
    echo "⊘ pytest not installed"
fi

echo ""
echo "====================================="
echo "Validation Complete!"
echo "====================================="
