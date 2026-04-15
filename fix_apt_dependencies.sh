#!/bin/bash
################################################################################
# APT DEPENDENCY FIXER WITH AI FEEDBACK
# Automatically fixes APT dependencies and provides detailed feedback
# Run as: sudo bash fix_apt_dependencies.sh
################################################################################

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo -e "${RED}ERROR: This script must be run with sudo${NC}"
    echo "Usage: sudo bash fix_apt_dependencies.sh"
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

FIXES_APPLIED=0
FIXES_FAILED=0

print_header() {
    echo -e "\n${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║ $(printf '%-58s' "$1")║${NC}"
    echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}\n"
}

print_step() {
    echo -e "${CYAN}[STEP]${NC} $1"
}

print_success() {
    echo -e "${GREEN}✓ SUCCESS${NC} $1"
    ((FIXES_APPLIED++))
}

print_fail() {
    echo -e "${RED}✗ FAILED${NC} $1"
    ((FIXES_FAILED++))
}

print_info() {
    echo -e "${YELLOW}[INFO]${NC} $1"
}

################################################################################
print_header "APT DEPENDENCY FIXER - INITIAL DIAGNOSIS"
################################################################################

print_step "Checking initial APT status..."
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.package_manager_health import PackageManagerHealthCheck

pm = PackageManagerHealthCheck()
print("\n📊 Initial Health Status:")
print("=" * 60)

if pm.available_managers.get('apt'):
    print("✓ APT is available")
    
    # Check for common issues
    import subprocess
    
    # Check for broken packages
    result = subprocess.run(['dpkg', '-l'], capture_output=True, text=True)
    broken = result.stdout.count('iU') + result.stdout.count('iF')
    print(f"  Broken packages detected: {broken}")
    
    # Check disk space
    result = subprocess.run(['df', '-h', '/'], capture_output=True, text=True)
    print(f"\nDisk Space:")
    for line in result.stdout.split('\n')[1:2]:
        print(f"  {line}")
    
else:
    print("✗ APT is not available")
    sys.exit(1)
EOF

if [ $? -ne 0 ]; then
    print_fail "Initial diagnosis failed"
    exit 1
fi

################################################################################
print_header "FIX 1: CONFIGURE PENDING PACKAGES"
################################################################################

print_step "Running: dpkg --configure -a"
print_info "This configures any packages that were left in an inconsistent state"

if dpkg --configure -a 2>&1 | tee /tmp/apt_fix_dpkg.log; then
    if grep -qi "error" /tmp/apt_fix_dpkg.log; then
        print_fail "dpkg configure had errors (see details above)"
    else
        print_success "dpkg configuration completed"
    fi
else
    print_fail "dpkg configure failed"
fi

################################################################################
print_header "FIX 2: UPDATE PACKAGE LISTS"
################################################################################

print_step "Running: apt-get update"
print_info "This refreshes the package lists from repositories"

if apt-get update 2>&1 | tee /tmp/apt_fix_update.log | tail -5; then
    print_success "Package lists updated"
else
    print_fail "Package list update failed"
fi

################################################################################
print_header "FIX 3: FIX BROKEN DEPENDENCIES"
################################################################################

print_step "Running: apt-get install -f"
print_info "This fixes broken dependencies by installing missing packages"

if apt-get install -f -y 2>&1 | tee /tmp/apt_fix_install.log | tail -10; then
    print_success "Broken dependencies fixed"
else
    print_fail "Dependency fix failed"
fi

################################################################################
print_header "FIX 4: CLEAN PACKAGE CACHE"
################################################################################

print_step "Running: apt-get clean && apt-get autoclean"
print_info "This removes old package files to free up space"

apt-get clean 2>&1
apt-get autoclean -y 2>&1 | tail -5

if [ $? -eq 0 ]; then
    print_success "Package cache cleaned"
else
    print_fail "Cache cleaning failed"
fi

################################################################################
print_header "FIX 5: REMOVE UNNECESSARY PACKAGES"
################################################################################

print_step "Running: apt-get autoremove"
print_info "This removes packages that were automatically installed and are no longer needed"

if apt-get autoremove -y 2>&1 | tee /tmp/apt_fix_autoremove.log | tail -10; then
    # Count how many packages were removed
    removed=$(grep -oP '\d+(?= packages will be REMOVED)' /tmp/apt_fix_autoremove.log | head -1)
    if [ -n "$removed" ] && [ "$removed" -gt 0 ]; then
        print_success "Removed $removed unnecessary packages"
    else
        print_success "No unnecessary packages to remove"
    fi
else
    print_fail "Autoremove failed"
fi

################################################################################
print_header "FIX 6: VERIFY APT HEALTH"
################################################################################

print_step "Running: apt-get check"
print_info "This verifies the APT system integrity"

if apt-get check 2>&1 | tee /tmp/apt_fix_check.log; then
    if grep -qi "error" /tmp/apt_fix_check.log; then
        print_fail "APT check found errors"
    else
        print_success "APT system is healthy"
    fi
else
    print_fail "APT check failed"
fi

################################################################################
print_header "POST-FIX DIAGNOSIS - AI FEEDBACK"
################################################################################

print_step "Running comprehensive health check..."
python3 << 'EOF'
import sys
import subprocess
sys.path.insert(0, 'src')
from utils.package_manager_health import PackageManagerHealthCheck

print("\n" + "=" * 60)
print("📊 POST-FIX HEALTH STATUS")
print("=" * 60)

pm = PackageManagerHealthCheck()

# Run health check
print("\n[Running health diagnostics...]")
results = pm.run_full_health_check()

print("\n" + "=" * 60)
print("📋 DETAILED ANALYSIS FOR AI")
print("=" * 60)

# APT Status
print("\n1. APT Package Manager:")
if pm.available_managers.get('apt'):
    print("   Status: ✓ AVAILABLE")
    
    # Check for broken packages
    result = subprocess.run(['dpkg', '-l'], capture_output=True, text=True)
    broken_count = result.stdout.count('iU') + result.stdout.count('iF')
    
    if broken_count == 0:
        print("   Broken packages: ✓ NONE (HEALTHY)")
    else:
        print(f"   Broken packages: ✗ {broken_count} found (NEEDS ATTENTION)")
    
    # Check for held packages
    result = subprocess.run(['apt-mark', 'showhold'], capture_output=True, text=True)
    held = len([l for l in result.stdout.strip().split('\n') if l])
    print(f"   Held packages: {held}")
    
    # Check for updates available
    result = subprocess.run(['apt-get', '-s', 'upgrade'], capture_output=True, text=True)
    if 'upgraded' in result.stdout:
        import re
        match = re.search(r'(\d+) upgraded', result.stdout)
        if match:
            upgradable = int(match.group(1))
            if upgradable > 0:
                print(f"   Updates available: {upgradable} packages can be upgraded")
            else:
                print("   Updates: ✓ System is up to date")
    
    # Test a simple operation
    result = subprocess.run(['apt-cache', 'policy', 'curl'], capture_output=True, text=True)
    if result.returncode == 0:
        print("   Repository access: ✓ WORKING")
    else:
        print("   Repository access: ✗ ISSUES DETECTED")
        
else:
    print("   Status: ✗ NOT AVAILABLE")

# Overall system health
print("\n2. System Package Managers:")
available = sum(1 for v in pm.available_managers.values() if v)
total = len(pm.available_managers)
print(f"   Available: {available}/{total} managers")
for mgr, avail in pm.available_managers.items():
    status = "✓" if avail else "✗"
    print(f"     {status} {mgr}")

# Disk space
print("\n3. Disk Space:")
result = subprocess.run(['df', '-h', '/var/cache/apt'], capture_output=True, text=True)
for line in result.stdout.split('\n')[1:2]:
    parts = line.split()
    if len(parts) >= 5:
        print(f"   Used: {parts[2]} / {parts[1]} ({parts[4]})")
        use_percent = int(parts[4].rstrip('%'))
        if use_percent > 90:
            print("   ⚠ WARNING: Disk usage is high")
        else:
            print("   ✓ Disk space is adequate")

# Recommendations
print("\n" + "=" * 60)
print("💡 AI RECOMMENDATIONS")
print("=" * 60)

if broken_count == 0:
    print("\n✓ APT SYSTEM IS HEALTHY")
    print("  All dependency issues have been resolved.")
    print("  You can now install packages normally.")
else:
    print(f"\n⚠ ATTENTION NEEDED: {broken_count} broken packages remain")
    print("  Additional steps may be required:")
    print("  1. Check specific package errors: dpkg -l | grep '^.[UF]'")
    print("  2. Try forceful removal: sudo dpkg --remove --force-all <package-name>")
    print("  3. Reinstall problematic packages")

# Summary for AI to parse
print("\n" + "=" * 60)
print("🤖 AI-PARSEABLE SUMMARY")
print("=" * 60)
print(f"APT_AVAILABLE={pm.available_managers.get('apt', False)}")
print(f"BROKEN_PACKAGES={broken_count}")
print(f"HELD_PACKAGES={held}")
print(f"MANAGERS_AVAILABLE={available}/{total}")
print(f"OVERALL_HEALTH={'HEALTHY' if broken_count == 0 else 'NEEDS_ATTENTION'}")
EOF

if [ $? -eq 0 ]; then
    print_success "Health check completed"
else
    print_fail "Health check failed"
fi

################################################################################
print_header "SUMMARY REPORT"
################################################################################

echo ""
echo "╔════════════════════════════════════════╗"
echo "║         FIX RESULTS SUMMARY            ║"
echo "╠════════════════════════════════════════╣"
printf "║ ${GREEN}✓ Fixes Applied:${NC}  %-4d                ║\n" $FIXES_APPLIED
printf "║ ${RED}✗ Fixes Failed:${NC}   %-4d                ║\n" $FIXES_FAILED
echo "╚════════════════════════════════════════╝"
echo ""

# Save logs
print_info "Detailed logs saved to:"
echo "  - /tmp/apt_fix_dpkg.log"
echo "  - /tmp/apt_fix_update.log"
echo "  - /tmp/apt_fix_install.log"
echo "  - /tmp/apt_fix_autoremove.log"
echo "  - /tmp/apt_fix_check.log"
echo ""

if [ $FIXES_FAILED -eq 0 ]; then
    echo -e "${GREEN}╔═══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║                   🎉 ALL FIXES SUCCESSFUL! 🎉                 ║${NC}"
    echo -e "${GREEN}║          APT dependencies have been resolved                  ║${NC}"
    echo -e "${GREEN}╚═══════════════════════════════════════════════════════════════╝${NC}"
    exit 0
else
    echo -e "${YELLOW}╔═══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${YELLOW}║            ⚠ SOME FIXES HAD ISSUES ⚠                         ║${NC}"
    echo -e "${YELLOW}║      Review the detailed output above                         ║${NC}"
    echo -e "${YELLOW}║      Check logs in /tmp/apt_fix_*.log                         ║${NC}"
    echo -e "${YELLOW}╚═══════════════════════════════════════════════════════════════╝${NC}"
    exit 1
fi
