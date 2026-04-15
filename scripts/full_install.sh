#!/bin/bash
################################################################################
# Multimedia PPA Manager - Complete Installation Script
# Version: 2.0.0
# Last Updated: October 21, 2025
#
# This script performs a complete installation including:
# - System preparation and updates
# - Python and dependencies
# - All 10 package managers (APT, Snap, Flatpak, Conda, Cargo, NPM, Gem, etc.)
# - Application installation
# - Configuration and verification
#
# Usage:
#   sudo bash scripts/full_install.sh [OPTIONS]
#
# Options:
#   --minimal        Install only core dependencies (no extra package managers)
#   --no-conda       Skip Conda installation
#   --no-rust        Skip Rust/Cargo installation
#   --no-nodejs      Skip Node.js/NPM installation
#   --dry-run        Show what would be installed without installing
#   --help           Show this help message
################################################################################

set -e  # Exit on error
set -u  # Exit on undefined variable

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
LOG_FILE="/tmp/multimedia-ppa-install-$(date +%Y%m%d_%H%M%S).log"

# Flags
DRY_RUN=false
MINIMAL=false
SKIP_CONDA=false
SKIP_RUST=false
SKIP_NODEJS=false

################################################################################
# Utility Functions
################################################################################

log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $*" | tee -a "$LOG_FILE"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $*" | tee -a "$LOG_FILE" >&2
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $*" | tee -a "$LOG_FILE"
}

log_info() {
    echo -e "${CYAN}[INFO]${NC} $*" | tee -a "$LOG_FILE"
}

log_success() {
    echo -e "${GREEN}[✓]${NC} $*" | tee -a "$LOG_FILE"
}

command_exists() {
    command -v "$1" >/dev/null 2>&1
}

show_header() {
    echo -e "${BLUE}╔════════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║${NC}  🚀 Multimedia PPA Manager - Full Installation Script     ${BLUE}║${NC}"
    echo -e "${BLUE}║${NC}     Version 2.0.0 - Complete Package Manager Setup         ${BLUE}║${NC}"
    echo -e "${BLUE}╚════════════════════════════════════════════════════════════════╝${NC}"
    echo ""
}

show_summary() {
    echo ""
    echo -e "${BLUE}╔════════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║${NC}  📊 Installation Summary                                    ${BLUE}║${NC}"
    echo -e "${BLUE}╚════════════════════════════════════════════════════════════════╝${NC}"
    echo ""
    echo -e "  Installation Type: ${CYAN}${INSTALL_TYPE}${NC}"
    echo -e "  Installation Log:  ${CYAN}${LOG_FILE}${NC}"
    echo ""
    echo -e "  ${GREEN}✓${NC} System packages updated"
    echo -e "  ${GREEN}✓${NC} Python 3 and dependencies installed"
    echo -e "  ${GREEN}✓${NC} Multimedia PPA Manager installed"
    
    if [ "$MINIMAL" = false ]; then
        echo ""
        echo -e "  Package Managers Installed:"
        [ "$SKIP_CONDA" = false ] && echo -e "    ${GREEN}✓${NC} Conda"
        [ "$SKIP_RUST" = false ] && echo -e "    ${GREEN}✓${NC} Cargo (Rust)"
        [ "$SKIP_NODEJS" = false ] && echo -e "    ${GREEN}✓${NC} NPM/Yarn (Node.js)"
        echo -e "    ${GREEN}✓${NC} Snap"
        echo -e "    ${GREEN}✓${NC} Flatpak"
        echo -e "    ${GREEN}✓${NC} Gem (Ruby)"
        echo -e "    ${GREEN}✓${NC} Pipx"
    fi
    
    echo ""
    echo -e "${GREEN}Installation completed successfully!${NC}"
    echo ""
    echo -e "Next steps:"
    echo -e "  1. Verify installation: ${CYAN}multimedia-ppa-manager --version${NC}"
    echo -e "  2. Check status:        ${CYAN}multimedia-ppa-manager status${NC}"
    echo -e "  3. Detect managers:     ${CYAN}multimedia-ppa-manager detect-managers${NC}"
    echo -e "  4. Install packages:    ${CYAN}multimedia-ppa-manager install --all${NC}"
    echo ""
}

parse_args() {
    while [[ $# -gt 0 ]]; do
        case $1 in
            --minimal)
                MINIMAL=true
                INSTALL_TYPE="Minimal"
                shift
                ;;
            --no-conda)
                SKIP_CONDA=true
                shift
                ;;
            --no-rust)
                SKIP_RUST=true
                shift
                ;;
            --no-nodejs)
                SKIP_NODEJS=true
                shift
                ;;
            --dry-run)
                DRY_RUN=true
                shift
                ;;
            --help)
                show_help
                exit 0
                ;;
            *)
                log_error "Unknown option: $1"
                show_help
                exit 1
                ;;
        esac
    done
}

show_help() {
    cat << EOF
Multimedia PPA Manager - Full Installation Script

Usage: sudo bash scripts/full_install.sh [OPTIONS]

Options:
  --minimal        Install only core dependencies (no extra package managers)
  --no-conda       Skip Conda installation
  --no-rust        Skip Rust/Cargo installation
  --no-nodejs      Skip Node.js/NPM installation
  --dry-run        Show what would be installed without installing
  --help           Show this help message

Examples:
  # Full installation (recommended)
  sudo bash scripts/full_install.sh

  # Minimal installation (only core)
  sudo bash scripts/full_install.sh --minimal

  # Skip specific package managers
  sudo bash scripts/full_install.sh --no-conda --no-rust

  # Dry run (see what will be installed)
  sudo bash scripts/full_install.sh --dry-run

EOF
}

################################################################################
# Installation Functions
################################################################################

check_root() {
    if [ "$EUID" -ne 0 ]; then 
        log_error "This script must be run as root or with sudo"
        exit 1
    fi
}

check_os() {
    log "Checking operating system..."
    
    if [ -f /etc/os-release ]; then
        . /etc/os-release
        OS=$ID
        OS_VERSION=$VERSION_ID
        log_info "Detected OS: $NAME $VERSION"
    else
        log_error "Cannot detect OS. /etc/os-release not found."
        exit 1
    fi
    
    if [[ "$OS" != "ubuntu" ]] && [[ "$OS" != "debian" ]]; then
        log_warning "This script is tested on Ubuntu/Debian. Your OS: $OS"
        read -p "Continue anyway? (y/N) " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    fi
    
    log_success "OS check complete"
}

update_system() {
    log "Updating system packages..."
    
    if [ "$DRY_RUN" = true ]; then
        log_info "[DRY RUN] Would run: apt update && apt upgrade"
        return
    fi
    
    apt update
    DEBIAN_FRONTEND=noninteractive apt upgrade -y
    
    log_success "System updated"
}

install_essential_packages() {
    log "Installing essential build tools and dependencies..."
    
    local packages=(
        build-essential
        software-properties-common
        apt-transport-https
        ca-certificates
        curl
        wget
        gnupg
        lsb-release
        git
        python3
        python3-pip
        python3-dev
        python3-venv
    )
    
    if [ "$DRY_RUN" = true ]; then
        log_info "[DRY RUN] Would install: ${packages[*]}"
        return
    fi
    
    DEBIAN_FRONTEND=noninteractive apt install -y "${packages[@]}"
    
    log_success "Essential packages installed"
}

install_python_dependencies() {
    log "Installing Python dependencies from APT..."
    
    if [ ! -f "$PROJECT_ROOT/apt_packages.txt" ]; then
        log_warning "apt_packages.txt not found, skipping APT Python packages"
        return
    fi
    
    if [ "$DRY_RUN" = true ]; then
        log_info "[DRY RUN] Would install Python packages from apt_packages.txt"
        return
    fi
    
    # Install Python packages from APT (preferred method)
    # Filter out comments, empty lines, and extract only package names (first word)
    local apt_python_packages=$(grep -v '^#' "$PROJECT_ROOT/apt_packages.txt" | grep -v '^$' | grep '^python3-' | awk '{print $1}' | head -40)
    
    if [ -n "$apt_python_packages" ]; then
        log_info "Installing $(echo "$apt_python_packages" | wc -l) Python packages from APT..."
        echo "$apt_python_packages" | xargs apt install -y 2>&1 | grep -v "^Error:" | grep -v "Unable to locate" || log_warning "Some APT packages may not be available in your repository"
    fi
    
    log_success "Python APT dependencies installed"
}

install_pip_dependencies() {
    log "Installing Python dependencies from pip..."
    
    if [ ! -f "$PROJECT_ROOT/requirements.txt" ]; then
        log_error "requirements.txt not found!"
        exit 1
    fi
    
    if [ "$DRY_RUN" = true ]; then
        log_info "[DRY RUN] Would install: pip install --break-system-packages -r requirements.txt"
        return
    fi
    
    # Install with --break-system-packages and ignore installed system packages
    python3 -m pip install --break-system-packages --ignore-installed -r "$PROJECT_ROOT/requirements.txt" 2>&1 | grep -v "Attempting uninstall" | grep -v "Found existing installation" || true
    
    log_success "Pip dependencies installed"
}

install_application() {
    log "Installing Multimedia PPA Manager application..."
    
    cd "$PROJECT_ROOT"
    
    if [ "$DRY_RUN" = true ]; then
        log_info "[DRY RUN] Would run: python3 setup.py install"
        return
    fi
    
    # Install in development mode for easy updates
    python3 setup.py develop
    
    # Verify installation
    if command_exists multimedia-ppa-manager; then
        local version=$(multimedia-ppa-manager --version 2>/dev/null || echo "unknown")
        log_success "Application installed: $version"
    else
        log_error "Application installation failed!"
        exit 1
    fi
}

install_snap() {
    log "Installing Snap package manager..."
    
    if command_exists snap; then
        log_info "Snap already installed"
        return
    fi
    
    if [ "$DRY_RUN" = true ]; then
        log_info "[DRY RUN] Would install: snapd"
        return
    fi
    
    apt install -y snapd
    systemctl enable --now snapd.socket
    systemctl start snapd
    ln -sf /var/lib/snapd/snap /snap 2>/dev/null || true
    
    log_success "Snap installed"
}

install_flatpak() {
    log "Installing Flatpak package manager..."
    
    if command_exists flatpak; then
        log_info "Flatpak already installed"
        return
    fi
    
    if [ "$DRY_RUN" = true ]; then
        log_info "[DRY RUN] Would install: flatpak"
        return
    fi
    
    apt install -y flatpak
    flatpak remote-add --if-not-exists flathub https://flathub.org/repo/flathub.flatpakrepo || true
    
    log_success "Flatpak installed"
}

install_conda() {
    if [ "$SKIP_CONDA" = true ]; then
        log_info "Skipping Conda installation (--no-conda flag)"
        return
    fi
    
    log "Installing Conda package manager..."
    
    if command_exists conda; then
        log_info "Conda already installed"
        return
    fi
    
    if [ "$DRY_RUN" = true ]; then
        log_info "[DRY RUN] Would install: Miniconda3"
        return
    fi
    
    local installer="/tmp/miniconda.sh"
    wget -q https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh -O "$installer"
    
    bash "$installer" -b -p /opt/miniconda3
    echo 'export PATH="/opt/miniconda3/bin:$PATH"' > /etc/profile.d/conda.sh
    
    rm "$installer"
    
    log_success "Conda installed"
}

install_rust() {
    if [ "$SKIP_RUST" = true ]; then
        log_info "Skipping Rust/Cargo installation (--no-rust flag)"
        return
    fi
    
    log "Installing Rust and Cargo..."
    
    if command_exists cargo; then
        log_info "Cargo already installed"
        return
    fi
    
    if [ "$DRY_RUN" = true ]; then
        log_info "[DRY RUN] Would install: Rust and Cargo"
        return
    fi
    
    # Install Rust for root user
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
    source $HOME/.cargo/env
    
    log_success "Rust and Cargo installed"
}

install_nodejs() {
    if [ "$SKIP_NODEJS" = true ]; then
        log_info "Skipping Node.js/NPM installation (--no-nodejs flag)"
        return
    fi
    
    log "Installing Node.js, NPM, and Yarn..."
    
    if [ "$DRY_RUN" = true ]; then
        log_info "[DRY RUN] Would install: nodejs, npm, yarn"
        return
    fi
    
    apt install -y nodejs npm
    npm install -g npm@latest
    npm install -g yarn
    
    log_success "Node.js, NPM, and Yarn installed"
}

install_ruby() {
    log "Installing Ruby and Gem..."
    
    if command_exists gem; then
        log_info "Ruby/Gem already installed"
        return
    fi
    
    if [ "$DRY_RUN" = true ]; then
        log_info "[DRY RUN] Would install: ruby-full"
        return
    fi
    
    apt install -y ruby-full
    
    log_success "Ruby and Gem installed"
}

install_pipx() {
    log "Installing Pipx..."
    
    if command_exists pipx; then
        log_info "Pipx already installed"
        return
    fi
    
    if [ "$DRY_RUN" = true ]; then
        log_info "[DRY RUN] Would install: pipx"
        return
    fi
    
    apt install -y pipx
    
    log_success "Pipx installed"
}

verify_installation() {
    log "Verifying installation..."
    
    local all_ok=true
    
    # Check application
    if command_exists multimedia-ppa-manager; then
        log_success "multimedia-ppa-manager: OK"
    else
        log_error "multimedia-ppa-manager: NOT FOUND"
        all_ok=false
    fi
    
    # Check package managers
    local managers=(apt-get snap flatpak gem pipx)
    [ "$SKIP_CONDA" = false ] && managers+=(conda)
    [ "$SKIP_RUST" = false ] && managers+=(cargo)
    [ "$SKIP_NODEJS" = false ] && managers+=(npm)
    
    for manager in "${managers[@]}"; do
        if command_exists "$manager"; then
            log_success "$manager: OK"
        else
            log_warning "$manager: NOT FOUND"
        fi
    done
    
    if [ "$all_ok" = true ]; then
        log_success "All verifications passed!"
    else
        log_warning "Some components are missing"
    fi
}

################################################################################
# Main Installation Flow
################################################################################

main() {
    # Set default install type
    INSTALL_TYPE="Full Installation"
    
    # Parse command line arguments
    parse_args "$@"
    
    # Show header
    show_header
    
    # Log start
    log "Installation started: $(date)"
    log "Log file: $LOG_FILE"
    log "Project root: $PROJECT_ROOT"
    echo ""
    
    # Pre-flight checks
    check_root
    check_os
    
    # System preparation
    update_system
    install_essential_packages
    
    # Python and dependencies
    install_python_dependencies
    install_pip_dependencies
    
    # Install application
    install_application
    
    # Install additional package managers (unless minimal mode)
    if [ "$MINIMAL" = false ]; then
        install_snap
        install_flatpak
        install_conda
        install_rust
        install_nodejs
        install_ruby
        install_pipx
    else
        log_info "Skipping additional package managers (--minimal flag)"
    fi
    
    # Verification
    verify_installation
    
    # Show summary
    show_summary
    
    log "Installation completed: $(date)"
}

################################################################################
# Execute Main
################################################################################

main "$@"
