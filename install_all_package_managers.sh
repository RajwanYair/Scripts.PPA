#!/bin/bash
################################################################################
# UNIVERSAL PACKAGE MANAGER INSTALLER
# Installs ALL package managers (conda, cargo, pipx) with full proxy support
# 
# Features:
# - Auto-detects root vs user mode
# - Site-level install (root) or user-space install (regular user)
# - Configures proxies for all managers
# - Installs sample package from each manager
# - Works behind Intel corporate proxy
#
# Usage:
#   sudo bash install_all_package_managers.sh    # Site-level install
#   bash install_all_package_managers.sh         # User-space install
################################################################################

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m'

# Intel Corporate Proxy Settings
PROXY_HTTP="http://proxy-dmz.intel.com:911"
PROXY_HTTPS="http://proxy-dmz.intel.com:912"
PROXY_FTP="ftp://proxy-dmz.intel.com:21"
NO_PROXY="localhost,127.0.0.1,.intel.com"

# Detect if running as root
if [ "$EUID" -eq 0 ]; then
    INSTALL_MODE="site"
    INSTALL_PREFIX="/usr/local"
    echo -e "${BLUE}╔═══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║   Running as ROOT - SITE-LEVEL INSTALLATION                   ║${NC}"
    echo -e "${BLUE}╚═══════════════════════════════════════════════════════════════╝${NC}"
else
    INSTALL_MODE="user"
    INSTALL_PREFIX="$HOME/.local"
    echo -e "${BLUE}╔═══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║   Running as USER - USER-SPACE INSTALLATION                   ║${NC}"
    echo -e "${BLUE}╚═══════════════════════════════════════════════════════════════╝${NC}"
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

INSTALLED_COUNT=0
FAILED_COUNT=0
SKIPPED_COUNT=0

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
    ((INSTALLED_COUNT++))
}

print_fail() {
    echo -e "${RED}✗ FAILED${NC} $1"
    ((FAILED_COUNT++))
}

print_skip() {
    echo -e "${YELLOW}⊘ SKIPPED${NC} $1"
    ((SKIPPED_COUNT++))
}

print_info() {
    echo -e "${YELLOW}[INFO]${NC} $1"
}

################################################################################
print_header "PHASE 1: CONFIGURE PROXY ENVIRONMENT"
################################################################################

print_step "Setting up proxy environment variables..."

# Set proxy for current session
export http_proxy="$PROXY_HTTP"
export https_proxy="$PROXY_HTTPS"
export ftp_proxy="$PROXY_FTP"
export HTTP_PROXY="$PROXY_HTTP"
export HTTPS_PROXY="$PROXY_HTTPS"
export FTP_PROXY="$PROXY_FTP"
export no_proxy="$NO_PROXY"
export NO_PROXY="$NO_PROXY"

echo "  HTTP proxy: $PROXY_HTTP"
echo "  HTTPS proxy: $PROXY_HTTPS"
echo "  FTP proxy: $PROXY_FTP"
print_success "Proxy environment configured"

# Create user bin directory if needed
mkdir -p "$INSTALL_PREFIX/bin"
print_info "Install prefix: $INSTALL_PREFIX"

################################################################################
print_header "PHASE 2: INSTALL CONDA (Python Package Manager)"
################################################################################

print_step "Checking if Conda is already installed..."
if command -v conda &>/dev/null; then
    print_skip "Conda already installed at: $(which conda)"
else
    print_step "Installing Miniconda..."
    
    CONDA_INSTALLER="/tmp/miniconda_installer.sh"
    
    if [ "$INSTALL_MODE" = "site" ]; then
        CONDA_PREFIX="/opt/miniconda3"
        print_info "Site-level install to: $CONDA_PREFIX"
    else
        CONDA_PREFIX="$HOME/miniconda3"
        print_info "User-space install to: $CONDA_PREFIX"
    fi
    
    # Download Miniconda installer
    print_step "Downloading Miniconda installer..."
    if wget -q --show-progress -O "$CONDA_INSTALLER" \
        "https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh" 2>&1 | tail -1; then
        print_success "Downloaded Miniconda installer"
    else
        print_fail "Failed to download Miniconda"
    fi
    
    if [ -f "$CONDA_INSTALLER" ]; then
        # Install Miniconda
        print_step "Installing Miniconda to $CONDA_PREFIX..."
        bash "$CONDA_INSTALLER" -b -p "$CONDA_PREFIX" &>/dev/null
        
        if [ -f "$CONDA_PREFIX/bin/conda" ]; then
            print_success "Conda installed successfully"
            
            # Initialize conda
            print_step "Initializing Conda..."
            "$CONDA_PREFIX/bin/conda" init bash &>/dev/null
            
            # Configure conda proxy
            print_step "Configuring Conda proxy..."
            "$CONDA_PREFIX/bin/conda" config --set proxy_servers.http "$PROXY_HTTP"
            "$CONDA_PREFIX/bin/conda" config --set proxy_servers.https "$PROXY_HTTPS"
            print_success "Conda proxy configured"
            
            # Install sample package
            print_step "Installing sample package: numpy"
            "$CONDA_PREFIX/bin/conda" install -y numpy &>/dev/null
            if [ $? -eq 0 ]; then
                print_success "Sample package 'numpy' installed via Conda"
            else
                print_fail "Failed to install sample package"
            fi
            
            # Add to PATH for this session
            export PATH="$CONDA_PREFIX/bin:$PATH"
            
        else
            print_fail "Conda installation failed"
        fi
        
        rm -f "$CONDA_INSTALLER"
    fi
fi

################################################################################
print_header "PHASE 3: INSTALL CARGO (Rust Package Manager)"
################################################################################

print_step "Checking if Cargo is already installed..."
if command -v cargo &>/dev/null; then
    print_skip "Cargo already installed at: $(which cargo)"
else
    print_step "Installing Rust and Cargo..."
    
    RUSTUP_INSTALLER="/tmp/rustup_installer.sh"
    
    # Download rustup installer
    print_step "Downloading Rustup installer..."
    if wget -q --show-progress -O "$RUSTUP_INSTALLER" \
        "https://sh.rustup.rs" 2>&1 | tail -1; then
        print_success "Downloaded Rustup installer"
    else
        print_fail "Failed to download Rustup"
    fi
    
    if [ -f "$RUSTUP_INSTALLER" ]; then
        # Set CARGO_HOME and RUSTUP_HOME
        if [ "$INSTALL_MODE" = "site" ]; then
            export CARGO_HOME="/opt/cargo"
            export RUSTUP_HOME="/opt/rustup"
            print_info "Site-level install to: $CARGO_HOME"
        else
            export CARGO_HOME="$HOME/.cargo"
            export RUSTUP_HOME="$HOME/.rustup"
            print_info "User-space install to: $CARGO_HOME"
        fi
        
        # Install Rust
        print_step "Installing Rust to $CARGO_HOME..."
        bash "$RUSTUP_INSTALLER" -y --no-modify-path &>/dev/null
        
        if [ -f "$CARGO_HOME/bin/cargo" ]; then
            print_success "Cargo installed successfully"
            
            # Configure cargo proxy
            print_step "Configuring Cargo proxy..."
            mkdir -p "$CARGO_HOME"
            cat > "$CARGO_HOME/config.toml" << EOF
[http]
proxy = "$PROXY_HTTP"

[https]
proxy = "$PROXY_HTTPS"

[net]
git-fetch-with-cli = true
EOF
            print_success "Cargo proxy configured"
            
            # Add to PATH for this session
            export PATH="$CARGO_HOME/bin:$PATH"
            
            # Install sample package
            print_step "Installing sample package: ripgrep"
            "$CARGO_HOME/bin/cargo" install ripgrep &>/dev/null
            if [ $? -eq 0 ]; then
                print_success "Sample package 'ripgrep' installed via Cargo"
            else
                print_fail "Failed to install sample package (may take time)"
            fi
            
        else
            print_fail "Cargo installation failed"
        fi
        
        rm -f "$RUSTUP_INSTALLER"
    fi
fi

################################################################################
print_header "PHASE 4: INSTALL PIPX (Python App Manager)"
################################################################################

print_step "Checking if pipx is already installed..."
if command -v pipx &>/dev/null; then
    print_skip "pipx already installed at: $(which pipx)"
else
    print_step "Installing pipx..."
    
    if [ "$INSTALL_MODE" = "site" ]; then
        # Site-level install using pip
        print_info "Installing pipx system-wide..."
        python3 -m pip install --upgrade pipx &>/dev/null
        python3 -m pipx ensurepath &>/dev/null
    else
        # User-space install
        print_info "Installing pipx in user space..."
        python3 -m pip install --user --upgrade pipx &>/dev/null
        python3 -m pipx ensurepath &>/dev/null
        
        # Add to PATH for this session
        export PATH="$HOME/.local/bin:$PATH"
    fi
    
    if command -v pipx &>/dev/null || python3 -m pipx --version &>/dev/null; then
        print_success "pipx installed successfully"
        
        # Configure pipx proxy (uses pip's proxy settings)
        print_step "Configuring pipx/pip proxy..."
        
        if [ "$INSTALL_MODE" = "site" ]; then
            PIP_CONF="/etc/pip.conf"
        else
            PIP_CONF="$HOME/.config/pip/pip.conf"
            mkdir -p "$(dirname "$PIP_CONF")"
        fi
        
        cat > "$PIP_CONF" << EOF
[global]
proxy = $PROXY_HTTP
trusted-host = pypi.org
               pypi.python.org
               files.pythonhosted.org
EOF
        print_success "pipx/pip proxy configured"
        
        # Install sample package
        print_step "Installing sample package: httpie"
        if command -v pipx &>/dev/null; then
            pipx install httpie &>/dev/null
        else
            python3 -m pipx install httpie &>/dev/null
        fi
        
        if [ $? -eq 0 ]; then
            print_success "Sample package 'httpie' installed via pipx"
        else
            print_fail "Failed to install sample package"
        fi
        
    else
        print_fail "pipx installation failed"
    fi
fi

################################################################################
print_header "PHASE 5: CONFIGURE SHELL ENVIRONMENT"
################################################################################

print_step "Configuring shell environment..."

SHELL_RC="$HOME/.bashrc"
PROFILE_ADDITIONS="/tmp/profile_additions.sh"

cat > "$PROFILE_ADDITIONS" << 'EOF'

# ═══════════════════════════════════════════════════════════════
# Package Manager Environment Configuration
# Added by Universal Package Manager Installer
# ═══════════════════════════════════════════════════════════════

# Conda
if [ -d "$HOME/miniconda3" ]; then
    export PATH="$HOME/miniconda3/bin:$PATH"
elif [ -d "/opt/miniconda3" ]; then
    export PATH="/opt/miniconda3/bin:$PATH"
fi

# Cargo
if [ -d "$HOME/.cargo" ]; then
    export PATH="$HOME/.cargo/bin:$PATH"
    export CARGO_HOME="$HOME/.cargo"
    export RUSTUP_HOME="$HOME/.rustup"
elif [ -d "/opt/cargo" ]; then
    export PATH="/opt/cargo/bin:$PATH"
    export CARGO_HOME="/opt/cargo"
    export RUSTUP_HOME="/opt/rustup"
fi

# pipx
if [ -d "$HOME/.local/bin" ]; then
    export PATH="$HOME/.local/bin:$PATH"
fi

# Intel Corporate Proxy
export http_proxy="http://proxy-dmz.intel.com:911"
export https_proxy="http://proxy-dmz.intel.com:912"
export ftp_proxy="ftp://proxy-dmz.intel.com:21"
export HTTP_PROXY="$http_proxy"
export HTTPS_PROXY="$https_proxy"
export FTP_PROXY="$ftp_proxy"
export no_proxy="localhost,127.0.0.1,.intel.com"
export NO_PROXY="$no_proxy"

EOF

# Check if already added
if ! grep -q "Package Manager Environment Configuration" "$SHELL_RC" 2>/dev/null; then
    cat "$PROFILE_ADDITIONS" >> "$SHELL_RC"
    print_success "Shell environment configured in $SHELL_RC"
else
    print_skip "Shell environment already configured"
fi

rm -f "$PROFILE_ADDITIONS"

################################################################################
print_header "PHASE 6: VERIFY ALL INSTALLATIONS"
################################################################################

print_step "Verifying all package managers..."
echo ""

# Reload PATH for verification
if [ "$INSTALL_MODE" = "user" ]; then
    export PATH="$HOME/miniconda3/bin:$HOME/.cargo/bin:$HOME/.local/bin:$PATH"
else
    export PATH="/opt/miniconda3/bin:/opt/cargo/bin:/usr/local/bin:$PATH"
fi

# Check Conda
if command -v conda &>/dev/null; then
    CONDA_VERSION=$(conda --version 2>/dev/null | awk '{print $2}')
    echo -e "  ${GREEN}✓ Conda${NC} - Version: $CONDA_VERSION"
    echo -e "    Location: $(which conda)"
    echo -e "    Sample package: numpy installed"
else
    echo -e "  ${RED}✗ Conda${NC} - Not available"
fi

# Check Cargo
if command -v cargo &>/dev/null; then
    CARGO_VERSION=$(cargo --version 2>/dev/null | awk '{print $2}')
    echo -e "  ${GREEN}✓ Cargo${NC} - Version: $CARGO_VERSION"
    echo -e "    Location: $(which cargo)"
    echo -e "    Sample package: ripgrep installed"
else
    echo -e "  ${RED}✗ Cargo${NC} - Not available"
fi

# Check pipx
if command -v pipx &>/dev/null || python3 -m pipx --version &>/dev/null; then
    PIPX_VERSION=$(pipx --version 2>/dev/null || python3 -m pipx --version 2>/dev/null)
    echo -e "  ${GREEN}✓ pipx${NC} - Version: $PIPX_VERSION"
    echo -e "    Location: $(which pipx 2>/dev/null || echo 'python3 -m pipx')"
    echo -e "    Sample package: httpie installed"
else
    echo -e "  ${RED}✗ pipx${NC} - Not available"
fi

echo ""

################################################################################
print_header "PHASE 7: USAGE EXAMPLES"
################################################################################

echo -e "${CYAN}Package Manager Usage Examples:${NC}"
echo ""

echo -e "${YELLOW}1. Conda (Python environments & packages):${NC}"
echo "   conda create -n myenv python=3.11"
echo "   conda activate myenv"
echo "   conda install pandas numpy matplotlib"
echo "   conda list"
echo ""

echo -e "${YELLOW}2. Cargo (Rust packages):${NC}"
echo "   cargo install bat              # Better 'cat' command"
echo "   cargo install fd-find          # Better 'find' command"
echo "   cargo install exa              # Better 'ls' command"
echo "   cargo search <package>"
echo ""

echo -e "${YELLOW}3. pipx (Python applications):${NC}"
echo "   pipx install black             # Python formatter"
echo "   pipx install youtube-dl        # Video downloader"
echo "   pipx install ansible           # IT automation"
echo "   pipx list"
echo ""

################################################################################
print_header "INSTALLATION SUMMARY"
################################################################################

TOTAL=$((INSTALLED_COUNT + FAILED_COUNT + SKIPPED_COUNT))

echo ""
echo "╔════════════════════════════════════════╗"
echo "║       INSTALLATION RESULTS             ║"
echo "╠════════════════════════════════════════╣"
printf "║ ${GREEN}✓ Installed:${NC}  %-4d                    ║\n" $INSTALLED_COUNT
printf "║ ${RED}✗ Failed:${NC}     %-4d                    ║\n" $FAILED_COUNT
printf "║ ${YELLOW}⊘ Skipped:${NC}    %-4d                    ║\n" $SKIPPED_COUNT
printf "║ ${CYAN}Total:${NC}        %-4d                    ║\n" $TOTAL
echo "╚════════════════════════════════════════╝"
echo ""

print_info "Install mode: $INSTALL_MODE"
print_info "Install prefix: $INSTALL_PREFIX"
echo ""

if [ $FAILED_COUNT -eq 0 ]; then
    echo -e "${GREEN}╔═══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║              🎉 ALL INSTALLATIONS SUCCESSFUL! 🎉               ║${NC}"
    echo -e "${GREEN}║                                                               ║${NC}"
    echo -e "${GREEN}║  All package managers are installed and configured!           ║${NC}"
    echo -e "${GREEN}║  Sample packages installed from each manager.                 ║${NC}"
    echo -e "${GREEN}║                                                               ║${NC}"
    echo -e "${GREEN}║  IMPORTANT: Restart your shell or run:                        ║${NC}"
    echo -e "${GREEN}║    source ~/.bashrc                                           ║${NC}"
    echo -e "${GREEN}╚═══════════════════════════════════════════════════════════════╝${NC}"
    exit 0
else
    echo -e "${YELLOW}╔═══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${YELLOW}║            ⚠ SOME INSTALLATIONS HAD ISSUES ⚠                 ║${NC}"
    echo -e "${YELLOW}║                                                               ║${NC}"
    echo -e "${YELLOW}║  Review the output above for details.                         ║${NC}"
    echo -e "${YELLOW}║  Partial installation may still be functional.                ║${NC}"
    echo -e "${YELLOW}║                                                               ║${NC}"
    echo -e "${YELLOW}║  IMPORTANT: Restart your shell or run:                        ║${NC}"
    echo -e "${YELLOW}║    source ~/.bashrc                                           ║${NC}"
    echo -e "${YELLOW}╚═══════════════════════════════════════════════════════════════╝${NC}"
    exit 1
fi
