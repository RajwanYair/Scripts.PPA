#!/usr/bin/env bash
#
# Ultimate Multimedia PPA Manager v6.0 - Single Execution Script
# Professional deployment-ready launcher with user-space operation
#
# Author: Enhanced for Enterprise Deployment
# Date: September 28, 2025
# License: MIT

set -euo pipefail

# Script metadata
readonly SCRIPT_NAME="Ultimate Multimedia PPA Manager"
readonly SCRIPT_VERSION="6.0.0"
readonly SCRIPT_DATE="2025-09-28"

# Color definitions for output
readonly RED='\033[0;31m'
readonly GREEN='\033[0;32m'
readonly YELLOW='\033[1;33m'
readonly BLUE='\033[0;34m'
readonly PURPLE='\033[0;35m'
readonly CYAN='\033[0;36m'
readonly WHITE='\033[1;37m'
readonly BOLD='\033[1m'
readonly NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $*"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $*"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $*"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $*"
}

log_header() {
    echo -e "${PURPLE}${BOLD}$*${NC}"
}

# Banner display
show_banner() {
    echo -e "${CYAN}${BOLD}"
    cat << 'EOF'
🚀 Ultimate Multimedia PPA Manager v6.0
========================================
Professional Package Management Suite
EOF
    echo -e "${NC}"
    echo -e "${WHITE}Enterprise-Grade • Cross-Platform • Mass Deployment Ready${NC}"
    echo -e "${CYAN}All 7 Package Managers Enabled by Default${NC}"
    echo ""
}

# System detection
detect_system() {
    local system_info=""
    
    if [[ -f /proc/version ]] && grep -qi microsoft /proc/version; then
        system_info="WSL $(lsb_release -si 2>/dev/null || echo 'Linux')"
    elif [[ -f /etc/os-release ]]; then
        source /etc/os-release
        system_info="$NAME $VERSION_ID"
    elif command -v lsb_release &> /dev/null; then
        system_info=$(lsb_release -d | cut -f2-)
    elif [[ -f /etc/debian_version ]]; then
        system_info="Debian $(cat /etc/debian_version)"
    else
        system_info="$(uname -s) $(uname -r)"
    fi
    
    echo "$system_info"
}

# Python detection and validation
check_python() {
    local python_cmd=""
    local python_version=""
    
    # Try different Python commands
    for cmd in python3 python python3.11 python3.10 python3.9 python3.8; do
        if command -v "$cmd" &> /dev/null; then
            python_version=$($cmd --version 2>&1 | grep -oE '[0-9]+\.[0-9]+' | head -1)
            if [[ -n "$python_version" ]]; then
                # Check if version is 3.8+
                if python3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" 2>/dev/null; then
                    python_cmd="$cmd"
                    break
                fi
            fi
        fi
    done
    
    if [[ -z "$python_cmd" ]]; then
        log_error "Python 3.8+ not found. Please install Python 3.8 or higher."
        log_info "On Ubuntu/Debian: sudo apt update && sudo apt install python3 python3-pip"
        log_info "On CentOS/RHEL: sudo yum install python3 python3-pip"
        exit 1
    fi
    
    echo "$python_cmd"
}

# Dependencies check and installation
check_dependencies() {
    local python_cmd="$1"
    log_info "Checking Python dependencies..."
    
    # Check if pip is available
    if ! "$python_cmd" -m pip --version &> /dev/null; then
        log_warning "pip not found. Installing pip..."
        if command -v apt-get &> /dev/null; then
            sudo apt-get update -qq
            sudo apt-get install -y python3-pip
        elif command -v yum &> /dev/null; then
            sudo yum install -y python3-pip
        elif command -v dnf &> /dev/null; then
            sudo dnf install -y python3-pip
        else
            log_error "Cannot install pip automatically. Please install pip manually."
            exit 1
        fi
    fi
    
    # Install requirements if they don't exist
    local missing_deps=()
    
    # Check critical dependencies
    for module in psutil distro requests yaml concurrent.futures; do
        if ! "$python_cmd" -c "import $module" &> /dev/null; then
            case "$module" in
                yaml) missing_deps+=("pyyaml") ;;
                concurrent.futures) 
                    # Built-in since Python 3.2, skip for modern Python
                    if ! "$python_cmd" -c "import sys; exit(0 if sys.version_info >= (3, 2) else 1)" &> /dev/null; then
                        missing_deps+=("futures")
                    fi
                    ;;
                *) missing_deps+=("$module") ;;
            esac
        fi
    done
    
    if [[ ${#missing_deps[@]} -gt 0 ]]; then
        log_warning "Installing missing dependencies: ${missing_deps[*]}"
        "$python_cmd" -m pip install --user "${missing_deps[@]}" --quiet
    fi
    
    log_success "All dependencies satisfied"
}

# Package manager detection
detect_package_managers() {
    local managers=()
    local manager_status=""
    
    log_info "Detecting available package managers..."
    
    # Check each package manager
    for manager in apt snap flatpak conda cargo npm gem; do
        if command -v "$manager" &> /dev/null; then
            managers+=("$manager")
            manager_status="${manager_status}✅ $manager "
        else
            manager_status="${manager_status}⚠️  $manager "
        fi
    done
    
    log_info "Package managers: $manager_status"
    log_success "${#managers[@]}/7 package managers available"
    
    return 0
}

# User space operation check
check_user_space() {
    if [[ $EUID -eq 0 ]]; then
        log_warning "Running as root. Switching to user-space operation when possible."
        export RUNNING_AS_ROOT=true
    else
        export RUNNING_AS_ROOT=false
        log_success "Running in user-space mode (recommended)"
    fi
}

# Directory setup
setup_directories() {
    local config_dir="${CONFIG_DIR:-$HOME/.config/multimedia-ppa}"
    local cache_dir="$config_dir/cache"
    local logs_dir="$config_dir/logs"
    
    # Create directories if they don't exist
    for dir in "$config_dir" "$cache_dir" "$logs_dir"; do
        if [[ ! -d "$dir" ]]; then
            mkdir -p "$dir"
            log_info "Created directory: $dir"
        fi
    done
    
    export MULTIMEDIA_PPA_CONFIG_DIR="$config_dir"
    export MULTIMEDIA_PPA_CACHE_DIR="$cache_dir"
    export MULTIMEDIA_PPA_LOGS_DIR="$logs_dir"
}

# Main application launcher
launch_application() {
    local python_cmd="$1"
    shift
    local args=("$@")
    
    # Set environment variables for the application
    export PYTHONPATH="${PYTHONPATH:-.}:$(pwd)/src"
    export MULTIMEDIA_PPA_VERSION="$SCRIPT_VERSION"
    export MULTIMEDIA_PPA_USER_MODE=true
    
    # Launch the Python application
    log_info "Launching $SCRIPT_NAME..."
    
    # Execute with all arguments passed through
    if [[ ${#args[@]} -eq 0 ]]; then
        # No arguments provided, show help
        "$python_cmd" multimedia_ppa_manager.py --help
    else
        # Execute with provided arguments
        exec "$python_cmd" multimedia_ppa_manager.py "${args[@]}"
    fi
}

# Self-update functionality
self_update() {
    log_info "Checking for updates..."
    # Placeholder for future self-update functionality
    log_warning "Self-update functionality not implemented yet"
    log_info "Please check the repository for updates manually"
}

# Help display
show_help() {
    show_banner
    cat << EOF
${BOLD}USAGE:${NC}
    $0 [OPTIONS] [COMMAND] [COMMAND_OPTIONS]

${BOLD}QUICK START:${NC}
    $0                              # Show help
    $0 install                      # Install all multimedia packages
    $0 --dry-run install           # Preview what would be installed
    $0 status --detailed           # Show system status
    $0 test --comprehensive        # Run system tests

${BOLD}GLOBAL OPTIONS:${NC}
    --help                         # Show this help message
    --version                      # Show version information
    --dry-run                      # Preview actions without executing
    --verbose                      # Enable verbose output
    --quiet                        # Suppress non-essential output
    --config-dir DIR               # Custom configuration directory
    --log-level LEVEL              # Set logging level (DEBUG, INFO, WARNING, ERROR)
    --enterprise-mode              # Enable enterprise features
    --user-mode                    # Force user-space operation (default)
    --update                       # Check for script updates

${BOLD}COMMANDS:${NC}
    install                        # Install multimedia packages
    update                         # Update package repositories
    status                         # Show system and package manager status
    configure                      # Manage application configuration
    test                           # Run system tests and validation
    deploy                         # Prepare deployment packages

${BOLD}EXAMPLES:${NC}
    $0 install --max-workers 8                    # Install with 8 parallel workers
    $0 --dry-run install --categories multimedia  # Preview multimedia packages only
    $0 status --detailed --hardware               # Show detailed system info
    $0 test --comprehensive --platform wsl        # Test WSL compatibility
    $0 deploy --target enterprise                 # Prepare enterprise deployment

${BOLD}ENVIRONMENT VARIABLES:${NC}
    MAX_WORKERS=N                  # Override default worker count
    PROXY_URL=url                  # Set corporate proxy URL
    LOG_LEVEL=level                # Set logging level
    CONFIG_DIR=path                # Custom configuration directory

${BOLD}SUPPORT:${NC}
    All 7 package managers are enabled by default (no optional packages).
    User-space operation with selective root elevation when required.
    Enterprise-grade features with comprehensive logging and monitoring.

For more detailed help on specific commands, use:
    $0 COMMAND --help

EOF
}

# Version information
show_version() {
    show_banner
    echo -e "${BOLD}Version Information:${NC}"
    echo "Script: $SCRIPT_VERSION"
    echo "Date: $SCRIPT_DATE"
    echo "System: $(detect_system)"
    echo "Python: $(check_python --version 2>&1 || echo 'Not found')"
    echo ""
    echo -e "${BOLD}Features:${NC}"
    echo "✅ All 7 package managers enabled by default"
    echo "✅ User-space operation with selective elevation"
    echo "✅ Enterprise-grade configuration management"
    echo "✅ Cross-platform compatibility (Linux, WSL, macOS)"
    echo "✅ Hardware detection and optimization"
    echo "✅ Multithreaded parallel processing"
    echo "✅ Professional CLI with colored output"
    echo "✅ Mass deployment ready"
}

# Cleanup function
cleanup() {
    local exit_code=$?
    if [[ $exit_code -eq 0 ]]; then
        log_success "Operation completed successfully"
    else
        log_error "Operation failed with exit code $exit_code"
    fi
    exit $exit_code
}

# Signal handlers
trap cleanup EXIT
trap 'log_warning "Interrupted by user"; exit 130' INT TERM

# Main execution function
main() {
    local args=()
    local show_help_flag=false
    local show_version_flag=false
    local update_flag=false
    
    # Parse global arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            --help|-h)
                show_help_flag=true
                shift
                ;;
            --version|-V)
                show_version_flag=true
                shift
                ;;
            --update)
                update_flag=true
                shift
                ;;
            --enterprise-mode)
                export MULTIMEDIA_PPA_ENTERPRISE_MODE=true
                args+=("$1")
                shift
                ;;
            --user-mode)
                export MULTIMEDIA_PPA_USER_MODE=true
                args+=("$1")
                shift
                ;;
            --config-dir)
                if [[ -n "${2:-}" ]]; then
                    export CONFIG_DIR="$2"
                    args+=("$1" "$2")
                    shift 2
                else
                    log_error "Option $1 requires an argument"
                    exit 1
                fi
                ;;
            *)
                args+=("$1")
                shift
                ;;
        esac
    done
    
    # Handle special flags
    if [[ "$show_help_flag" == true ]]; then
        show_help
        exit 0
    fi
    
    if [[ "$show_version_flag" == true ]]; then
        show_version
        exit 0
    fi
    
    if [[ "$update_flag" == true ]]; then
        self_update
        exit 0
    fi
    
    # Main execution flow
    show_banner
    
    # System checks
    log_header "🔍 System Analysis"
    log_info "System: $(detect_system)"
    check_user_space
    
    # Python environment setup
    log_header "🐍 Python Environment"
    local python_cmd
    python_cmd=$(check_python)
    log_success "Python: $($python_cmd --version)"
    
    check_dependencies "$python_cmd"
    
    # Package manager detection
    log_header "📦 Package Manager Detection"
    detect_package_managers
    
    # Directory setup
    log_header "📁 Environment Setup"
    setup_directories
    
    # Launch application
    log_header "🚀 Launching Application"
    launch_application "$python_cmd" "${args[@]}"
}

# Script entry point
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi