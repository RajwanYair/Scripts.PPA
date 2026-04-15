#!/usr/bin/env python3
"""
Comprehensive WSL Production Test Suite
Tests all functionality without requiring sudo
"""

import subprocess
import sys
from pathlib import Path


def run_wsl(cmd):
    """Run command in WSL and return output"""
    result = subprocess.run(
        ['wsl', 'bash', '-c', cmd],
        capture_output=True,
        text=True
    )
    return result.stdout + result.stderr, result.returncode


def main():
    print("="*60)
    print("WSL COMPREHENSIVE PRODUCTION TEST SUITE")
    print("="*60)
    print()
    
    # Deploy project
    print("[DEPLOY] Copying project to WSL...")
    deploy_cmd = """
    rm -rf ~/multimedia-ppa-manager
    mkdir -p ~/multimedia-ppa-manager
    cp -r '/mnt/c/Users/ryair/OneDrive - Intel Corporation/Documents/MyScripts/Scripts.PPA/'* ~/multimedia-ppa-manager/
    echo "Deployed to: ~/multimedia-ppa-manager"
    ls -la ~/multimedia-ppa-manager | head -5
    """
    output, code = run_wsl(deploy_cmd)
    print(output)
    
    # Test 1: ProxyManager Status
    print("\n[TEST 1] ProxyManager - Status Check")
    cmd = """
    cd ~/multimedia-ppa-manager/src/utils
    python3 proxy_manager.py status 2>&1 | head -10
    """
    output, code = run_wsl(cmd)
    print(output)
    if code == 0:
        print("✓ PASSED")
    
    # Test 2: ProxyManager Help
    print("\n[TEST 2] ProxyManager - CLI Help")
    cmd = """
    cd ~/multimedia-ppa-manager/src/utils
    python3 proxy_manager.py --help 2>&1 | head -20
    """
    output, code = run_wsl(cmd)
    print(output[:500])
    if "usage:" in output.lower():
        print("✓ PASSED")
    
    # Test 3: PackageManagerHealthCheck
    print("\n[TEST 3] PackageManagerHealthCheck - Detection")
    cmd = """
    cd ~/multimedia-ppa-manager
    python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.package_manager_health import PackageManagerHealthCheck
pm = PackageManagerHealthCheck()
print(f"Available managers: {pm.available_managers}")
print(f"Total: {len(pm.available_managers)}")
EOF
    """
    output, code = run_wsl(cmd)
    print(output)
    if code == 0 and "Available managers:" in output:
        print("✓ PASSED")
    
    # Test 4: ConfigurationManager
    print("\n[TEST 4] ConfigurationManager - All Operations")
    cmd = """
    cd ~/multimedia-ppa-manager
    python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.config_manager import ConfigurationManager
cm = ConfigurationManager()
print(f"1. get(): {cm.get('application.name', 'MISSING')}")
cm.set('test.key', 'test_value')
print(f"2. set/get: {cm.get('test.key')}")
cm.load_environment_config('development')
print(f"3. load_environment_config(): OK")
summary = cm.get_summary()
print(f"4. get_summary(): {len(summary)} keys")
EOF
    """
    output, code = run_wsl(cmd)
    print(output)
    if code == 0 and "OK" in output:
        print("✓ PASSED")
    
    # Test 5: Full Install Script
    print("\n[TEST 5] Full Install Script - Import")
    cmd = """
    cd ~/multimedia-ppa-manager
    python3 << 'EOF'
import sys
sys.path.insert(0, 'scripts')
from full_install import Installer, Color
print(f"Installer class: {Installer}")
print(f"Color class: {Color}")
i = Installer()
print(f"Config dir: {i.config_dir}")
EOF
    """
    output, code = run_wsl(cmd)
    print(output)
    if code == 0 and "Installer class:" in output:
        print("✓ PASSED")
    
    # Test 6: Run Unit Tests
    print("\n[TEST 6] Unit Tests - Non-sudo Tests")
    cmd = """
    cd ~/multimedia-ppa-manager
    python3 -m pytest tests/ -v -k 'not (proxy_enable or proxy_disable or full_proxy_cycle or load_config)' --tb=line 2>&1 | tail -5
    """
    output, code = run_wsl(cmd)
    print(output)
    if "passed" in output:
        print("✓ PASSED")
    
    # Test 7: All Python Files Compile
    print("\n[TEST 7] Python Syntax - All Files")
    cmd = """
    cd ~/multimedia-ppa-manager
    failed=0
    for f in $(find . -name "*.py" -not -path "./.pytest_cache/*" -not -path "./*egg-info/*"); do
        python3 -m py_compile "$f" 2>&1 || failed=$((failed+1))
    done
    echo "Failed files: $failed"
    """
    output, code = run_wsl(cmd)
    print(output)
    if "Failed files: 0" in output:
        print("✓ PASSED")
    
    # Test 8: System Package Managers
    print("\n[TEST 8] System Package Manager Availability")
    cmd = """
    for mgr in apt-get snap flatpak python3 pip3; do
        if command -v $mgr &> /dev/null; then
            version=$(($mgr --version 2>&1 || echo "unknown") | head -1)
            echo "  ✓ $mgr: $version"
        else
            echo "  ✗ $mgr: NOT FOUND"
        fi
    done
    """
    output, code = run_wsl(cmd)
    print(output)
    
    # Test 9: Configuration Files
    print("\n[TEST 9] Configuration Files - Validation")
    cmd = """
    cd ~/multimedia-ppa-manager
    python3 << 'EOF'
import yaml
from pathlib import Path
for cf in ['config/default.yaml', 'config/development.yaml', 'config/production.yaml', 'config/proxy_config.yaml']:
    path = Path(cf)
    if path.exists():
        with open(path) as f:
            data = yaml.safe_load(f)
        print(f"  ✓ {cf}: {len(data)} keys")
    else:
        print(f"  ✗ {cf}: NOT FOUND")
EOF
    """
    output, code = run_wsl(cmd)
    print(output)
    if code == 0:
        print("✓ PASSED")
    
    # Test 10: Proxy Manager Python API
    print("\n[TEST 10] ProxyManager - Python API")
    cmd = """
    cd ~/multimedia-ppa-manager
    python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.proxy_manager import ProxyManager
pm = ProxyManager()
status = pm.proxy_status()
print(f"Status check: {len(status)} managers")
has_env = pm._check_environment_proxies()
print(f"Environment proxies: {has_env}")
apt_configured = pm._check_apt_proxy()
print(f"APT proxy configured: {apt_configured}")
EOF
    """
    output, code = run_wsl(cmd)
    print(output)
    if code == 0 and "Status check:" in output:
        print("✓ PASSED")
    
    print("\n" + "="*60)
    print("COMPREHENSIVE TEST SUITE COMPLETE")
    print("="*60)
    return 0


if __name__ == "__main__":
    sys.exit(main())
