#!/bin/bash
################################################################################
# PROJECT PACKAGING SCRIPT
# Creates a deployment-ready archive of the multimedia-ppa-manager project
#
# Features:
# - Creates clean tarball with only essential files
# - Excludes cache, temp, and development files
# - Includes installation script and documentation
# - Generates SHA256 checksum for verification
# - Creates deployment instructions
#
# Usage:
#   bash package_for_deployment.sh
#
# Output:
#   multimedia-ppa-manager-v7.0.0.tar.gz  - Project archive
#   multimedia-ppa-manager-v7.0.0.sha256  - Checksum file
#   DEPLOYMENT_INSTRUCTIONS.txt           - How to deploy
################################################################################

set -e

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

# Read version
VERSION=$(cat VERSION 2>/dev/null || echo "7.0.0")
PROJECT_NAME="multimedia-ppa-manager"
ARCHIVE_NAME="${PROJECT_NAME}-v${VERSION}"
OUTPUT_DIR="/tmp/${ARCHIVE_NAME}"
TARBALL="${SCRIPT_DIR}/${ARCHIVE_NAME}.tar.gz"
CHECKSUM="${SCRIPT_DIR}/${ARCHIVE_NAME}.sha256"

print_header() {
    echo -e "\n${MAGENTA}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${MAGENTA}║ $(printf '%-58s' "$1")║${NC}"
    echo -e "${MAGENTA}╚════════════════════════════════════════════════════════════╝${NC}\n"
}

print_step() {
    echo -e "${CYAN}[STEP]${NC} $1"
}

print_success() {
    echo -e "${GREEN}✓ SUCCESS${NC} $1"
}

print_info() {
    echo -e "${YELLOW}[INFO]${NC} $1"
}

################################################################################
print_header "PACKAGING PROJECT FOR DEPLOYMENT"
################################################################################

print_info "Project: $PROJECT_NAME"
print_info "Version: $VERSION"
print_info "Output: $TARBALL"
echo ""

################################################################################
print_header "PHASE 1: PREPARE CLEAN DIRECTORY"
################################################################################

print_step "Creating temporary directory..."
rm -rf "$OUTPUT_DIR"
mkdir -p "$OUTPUT_DIR"
print_success "Temporary directory created: $OUTPUT_DIR"

################################################################################
print_header "PHASE 2: COPY ESSENTIAL FILES"
################################################################################

print_step "Copying Python source files..."
mkdir -p "$OUTPUT_DIR/src"
cp -r src/utils "$OUTPUT_DIR/src/"
cp -r src/core "$OUTPUT_DIR/src/" 2>/dev/null || true
print_success "Source files copied"

print_step "Copying configuration files..."
mkdir -p "$OUTPUT_DIR/config"
cp config/*.yaml "$OUTPUT_DIR/config/" 2>/dev/null || true
cp config/apt_packages.txt "$OUTPUT_DIR/config/" 2>/dev/null || true
print_success "Configuration files copied"

print_step "Copying test suite..."
mkdir -p "$OUTPUT_DIR/tests"
cp tests/*.py "$OUTPUT_DIR/tests/" 2>/dev/null || true
print_success "Test files copied"

print_step "Copying scripts..."
cp multimedia-ppa-manager "$OUTPUT_DIR/" 2>/dev/null || true
cp install_all_package_managers.sh "$OUTPUT_DIR/" 2>/dev/null || true
cp fix_apt_dependencies.sh "$OUTPUT_DIR/" 2>/dev/null || true
cp sudo_full_test.sh "$OUTPUT_DIR/" 2>/dev/null || true
cp comprehensive_test_all_managers.sh "$OUTPUT_DIR/" 2>/dev/null || true
cp wsl_production_tests.sh "$OUTPUT_DIR/" 2>/dev/null || true
print_success "Scripts copied"

print_step "Copying project files..."
cp pyproject.toml "$OUTPUT_DIR/" 2>/dev/null || true
cp setup.py "$OUTPUT_DIR/" 2>/dev/null || true
cp requirements.txt "$OUTPUT_DIR/" 2>/dev/null || true
cp VERSION "$OUTPUT_DIR/" 2>/dev/null || true
cp LICENSE "$OUTPUT_DIR/" 2>/dev/null || true
cp README.md "$OUTPUT_DIR/" 2>/dev/null || true
print_success "Project files copied"

print_step "Copying essential documentation..."
mkdir -p "$OUTPUT_DIR/docs"
cp docs/QUICK_REFERENCE.md "$OUTPUT_DIR/docs/" 2>/dev/null || true
cp docs/INSTALLATION_QUICK_REFERENCE.md "$OUTPUT_DIR/docs/" 2>/dev/null || true
cp docs/PROXY_QUICKSTART.md "$OUTPUT_DIR/docs/" 2>/dev/null || true
print_success "Documentation copied"

################################################################################
print_header "PHASE 3: CREATE DEPLOYMENT INSTRUCTIONS"
################################################################################

print_step "Generating deployment instructions..."

cat > "$OUTPUT_DIR/DEPLOYMENT_INSTRUCTIONS.txt" << 'EOF'
╔═══════════════════════════════════════════════════════════════════════════╗
║                   MULTIMEDIA PPA MANAGER v7.0.0                           ║
║                      DEPLOYMENT INSTRUCTIONS                              ║
╚═══════════════════════════════════════════════════════════════════════════╝

═══════════════════════════════════════════════════════════════════════════
  STEP 1: VERIFY ARCHIVE INTEGRITY
═══════════════════════════════════════════════════════════════════════════

Before deployment, verify the archive hasn't been corrupted:

  sha256sum -c multimedia-ppa-manager-v7.0.0.sha256

Expected output: "multimedia-ppa-manager-v7.0.0.tar.gz: OK"

═══════════════════════════════════════════════════════════════════════════
  STEP 2: EXTRACT ARCHIVE
═══════════════════════════════════════════════════════════════════════════

Extract to the desired location:

  # Option A: Extract to home directory
  cd ~
  tar -xzf multimedia-ppa-manager-v7.0.0.tar.gz
  cd multimedia-ppa-manager-v7.0.0

  # Option B: Extract to /opt (system-wide)
  sudo tar -xzf multimedia-ppa-manager-v7.0.0.tar.gz -C /opt
  cd /opt/multimedia-ppa-manager-v7.0.0

═══════════════════════════════════════════════════════════════════════════
  STEP 3: MAKE SCRIPTS EXECUTABLE
═══════════════════════════════════════════════════════════════════════════

Make all scripts executable:

  chmod +x multimedia-ppa-manager
  chmod +x *.sh

═══════════════════════════════════════════════════════════════════════════
  STEP 4: INSTALL PACKAGE MANAGERS (Optional)
═══════════════════════════════════════════════════════════════════════════

If conda, cargo, or pipx are missing, install them:

  # User-space install (recommended for non-root users)
  bash install_all_package_managers.sh

  # Site-level install (requires sudo)
  sudo bash install_all_package_managers.sh

This will install:
  - Conda (Python package manager)
  - Cargo (Rust package manager)
  - pipx (Python application manager)

═══════════════════════════════════════════════════════════════════════════
  STEP 5: FIX APT DEPENDENCIES (If needed)
═══════════════════════════════════════════════════════════════════════════

If APT has dependency issues:

  sudo bash fix_apt_dependencies.sh

═══════════════════════════════════════════════════════════════════════════
  STEP 6: RUN COMPREHENSIVE TESTS
═══════════════════════════════════════════════════════════════════════════

Test all functionality:

  # Non-sudo tests (safe to run first)
  bash comprehensive_test_all_managers.sh

  # Root-level tests (requires sudo)
  sudo bash sudo_full_test.sh

═══════════════════════════════════════════════════════════════════════════
  STEP 7: BASIC USAGE
═══════════════════════════════════════════════════════════════════════════

Command-line interface:

  # Check system status
  python3 multimedia-ppa-manager status

  # View proxy configuration
  python3 multimedia-ppa-manager proxy-status

  # Enable proxies (requires sudo)
  sudo python3 multimedia-ppa-manager proxy-enable

  # Disable proxies (requires sudo)
  sudo python3 multimedia-ppa-manager proxy-disable

  # Health check
  python3 multimedia-ppa-manager health-check

  # Show configuration
  python3 multimedia-ppa-manager config-show

═══════════════════════════════════════════════════════════════════════════
  PYTHON API USAGE
═══════════════════════════════════════════════════════════════════════════

Use as a Python module:

  from src.utils.proxy_manager import ProxyManager
  from src.utils.package_manager_health import PackageManagerHealthCheck
  from src.utils.config_manager import ConfigurationManager

  # Proxy management
  proxy = ProxyManager()
  proxy.enable_all_proxies()
  status = proxy.get_proxy_status()

  # Health checks
  health = PackageManagerHealthCheck()
  results = health.run_full_health_check()

  # Configuration
  config = ConfigurationManager()
  proxy_url = config.get('proxy.http_proxy')

═══════════════════════════════════════════════════════════════════════════
  REQUIREMENTS
═══════════════════════════════════════════════════════════════════════════

  - Python 3.8+
  - Linux/WSL2 (Ubuntu recommended)
  - Root access (for proxy configuration and package management)
  - Internet access (for package downloads)
  - pytest (optional, for running tests)

═══════════════════════════════════════════════════════════════════════════
  INTEL CORPORATE PROXY CONFIGURATION
═══════════════════════════════════════════════════════════════════════════

Default proxy settings (configured automatically):

  HTTP:  http://proxy-dmz.intel.com:911
  HTTPS: http://proxy-dmz.intel.com:912
  FTP:   ftp://proxy-dmz.intel.com:21

To modify proxy settings, edit: config/proxy_config.yaml

═══════════════════════════════════════════════════════════════════════════
  TROUBLESHOOTING
═══════════════════════════════════════════════════════════════════════════

Issue: "ModuleNotFoundError" when running scripts
Fix:   Ensure you're in the project directory or add to PYTHONPATH:
       export PYTHONPATH="$PWD:$PYTHONPATH"

Issue: APT has unmet dependencies
Fix:   Run: sudo bash fix_apt_dependencies.sh

Issue: Permission denied
Fix:   Make scripts executable: chmod +x *.sh multimedia-ppa-manager

Issue: Proxy not working
Fix:   Check connectivity: curl -I http://www.google.com
       Enable proxies: sudo python3 multimedia-ppa-manager proxy-enable

═══════════════════════════════════════════════════════════════════════════
  SUPPORT & DOCUMENTATION
═══════════════════════════════════════════════════════════════════════════

  README.md                              - Project overview
  docs/QUICK_REFERENCE.md                - Command reference
  docs/INSTALLATION_QUICK_REFERENCE.md   - Installation guide
  docs/PROXY_QUICKSTART.md               - Proxy configuration guide

═══════════════════════════════════════════════════════════════════════════
  LICENSE
═══════════════════════════════════════════════════════════════════════════

See LICENSE file for terms and conditions.

═══════════════════════════════════════════════════════════════════════════

For questions or issues, refer to the project documentation.

EOF

print_success "Deployment instructions created"

################################################################################
print_header "PHASE 4: CREATE QUICK START SCRIPT"
################################################################################

print_step "Creating quick start script..."

cat > "$OUTPUT_DIR/quick_start.sh" << 'EOF'
#!/bin/bash
# Quick Start Script - Automated Setup

set -e

echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║     MULTIMEDIA PPA MANAGER - QUICK START                      ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

# Make scripts executable
echo "[1/4] Making scripts executable..."
chmod +x multimedia-ppa-manager *.sh 2>/dev/null
echo "  ✓ Scripts are executable"

# Check Python
echo "[2/4] Checking Python installation..."
if command -v python3 &>/dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "  ✓ $PYTHON_VERSION found"
else
    echo "  ✗ Python 3 not found. Please install Python 3.8+"
    exit 1
fi

# Test basic functionality
echo "[3/4] Testing basic functionality..."
if python3 multimedia-ppa-manager --version &>/dev/null; then
    echo "  ✓ CLI working"
else
    echo "  ✗ CLI test failed"
    exit 1
fi

# Show next steps
echo "[4/4] Setup complete!"
echo ""
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║  NEXT STEPS:                                                  ║"
echo "╠═══════════════════════════════════════════════════════════════╣"
echo "║                                                               ║"
echo "║  1. Check system status:                                      ║"
echo "║     python3 multimedia-ppa-manager status                     ║"
echo "║                                                               ║"
echo "║  2. Install missing package managers (optional):              ║"
echo "║     bash install_all_package_managers.sh                      ║"
echo "║                                                               ║"
echo "║  3. Run comprehensive tests:                                  ║"
echo "║     bash comprehensive_test_all_managers.sh                   ║"
echo "║                                                               ║"
echo "║  4. Read full instructions:                                   ║"
echo "║     cat DEPLOYMENT_INSTRUCTIONS.txt                           ║"
echo "║                                                               ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""
EOF

chmod +x "$OUTPUT_DIR/quick_start.sh"
print_success "Quick start script created"

################################################################################
print_header "PHASE 5: CREATE ARCHIVE"
################################################################################

print_step "Creating tarball..."
cd /tmp
tar -czf "$TARBALL" "$ARCHIVE_NAME"
print_success "Archive created: $TARBALL"

# Get archive size
ARCHIVE_SIZE=$(du -h "$TARBALL" | cut -f1)
print_info "Archive size: $ARCHIVE_SIZE"

################################################################################
print_header "PHASE 6: GENERATE CHECKSUM"
################################################################################

print_step "Generating SHA256 checksum..."
cd "$SCRIPT_DIR"
sha256sum "$(basename "$TARBALL")" > "$CHECKSUM"
print_success "Checksum created: $CHECKSUM"

HASH=$(cat "$CHECKSUM" | cut -d' ' -f1)
print_info "SHA256: $HASH"

################################################################################
print_header "PHASE 7: CLEANUP"
################################################################################

print_step "Removing temporary directory..."
rm -rf "$OUTPUT_DIR"
print_success "Cleanup complete"

################################################################################
print_header "PACKAGING COMPLETE"
################################################################################

echo ""
echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║                  📦 PACKAGING SUCCESSFUL! 📦                       ║"
echo "╠════════════════════════════════════════════════════════════════════╣"
echo "║                                                                    ║"
printf "║  Archive:  %-55s ║\n" "$(basename "$TARBALL")"
printf "║  Size:     %-55s ║\n" "$ARCHIVE_SIZE"
printf "║  Checksum: %-55s ║\n" "$(basename "$CHECKSUM")"
echo "║                                                                    ║"
echo "╠════════════════════════════════════════════════════════════════════╣"
echo "║  FILES TO TRANSFER:                                                ║"
echo "╠════════════════════════════════════════════════════════════════════╣"
printf "║  1. %-63s║\n" "$(basename "$TARBALL")"
printf "║  2. %-63s║\n" "$(basename "$CHECKSUM")"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""

echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}TRANSFER METHODS:${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
echo ""

echo -e "${YELLOW}1. SCP (Secure Copy):${NC}"
echo "   scp $ARCHIVE_NAME.tar.gz $ARCHIVE_NAME.sha256 user@remote-machine:/path/"
echo ""

echo -e "${YELLOW}2. USB Drive:${NC}"
echo "   cp $ARCHIVE_NAME.tar.gz $ARCHIVE_NAME.sha256 /media/usb/"
echo ""

echo -e "${YELLOW}3. Network Share:${NC}"
echo "   cp $ARCHIVE_NAME.tar.gz $ARCHIVE_NAME.sha256 /mnt/share/"
echo ""

echo -e "${YELLOW}4. Email/Cloud (if size permits):${NC}"
echo "   Attach both files to email or upload to cloud storage"
echo ""

echo -e "${YELLOW}5. HTTP Server (for local network):${NC}"
echo "   python3 -m http.server 8000"
echo "   # On target: wget http://source-ip:8000/$ARCHIVE_NAME.tar.gz"
echo ""

echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}ON TARGET MACHINE:${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
echo ""
echo "  # Verify integrity"
echo "  sha256sum -c $ARCHIVE_NAME.sha256"
echo ""
echo "  # Extract"
echo "  tar -xzf $ARCHIVE_NAME.tar.gz"
echo "  cd $ARCHIVE_NAME"
echo ""
echo "  # Quick start"
echo "  bash quick_start.sh"
echo ""
echo "  # Or read full instructions"
echo "  cat DEPLOYMENT_INSTRUCTIONS.txt"
echo ""

print_success "Package ready for deployment!"
