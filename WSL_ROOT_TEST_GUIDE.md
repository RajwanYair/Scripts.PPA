# WSL ROOT PRIVILEGES - FULL TEST GUIDE

## Quick Start

On your WSL terminal, run:

```bash
sudo bash ~/multimedia-ppa-manager/sudo_full_test.sh
```

This single command will test **ALL** functionality of the Multimedia PPA Manager with root privileges.

---

## What It Tests (11 Phases)

### Phase 1: Backup Current State
- Saves current `/etc/apt/apt.conf`
- Saves current `/etc/environment`
- Ensures safe restoration after tests

### Phase 2: Proxy Manager - Enable Proxies ⭐
- Enables Intel corporate proxies for ALL package managers
- Tests: `python3 proxy_manager.py enable`
- Verifies proxy configuration in:
  - `/etc/apt/apt.conf` (APT)
  - `/etc/environment` (system-wide)
  - PIP, Snap, Conda, NPM, Git configs

### Phase 3: Package Manager Health Checks ⭐
- Detects all available package managers (10 types)
- Runs comprehensive health diagnostics
- Auto-detects issues and suggests fixes

### Phase 4: APT Package Manager Operations ⭐
- Updates package lists with proxy: `apt-get update`
- Tests package installation: `apt-get install curl`
- Verifies proxy is working for downloads

### Phase 5: Snap Package Manager
- Checks Snap availability
- Lists installed snaps
- Tests Snap commands

### Phase 6: Flatpak Package Manager
- Checks Flatpak availability
- Lists Flatpak remotes
- Tests Flatpak commands

### Phase 7: PIP Package Manager ⭐
- Installs test package: `pip3 install --upgrade requests`
- Verifies pip proxy configuration
- Tests Python package downloads with proxy

### Phase 8: Proxy Manager - Disable Proxies ⭐
- Disables proxies for ALL package managers
- Tests: `python3 proxy_manager.py disable`
- Verifies clean removal (no residual clutter)
- Ensures symmetric add/remove

### Phase 9: Full Installation Script
- Validates the main installation script
- Tests Installer class instantiation
- Verifies configuration loading

### Phase 10: Unit Tests with Sudo ⭐
- Runs **ALL** unit tests including:
  - `test_proxy_enable` (requires sudo)
  - `test_proxy_disable` (requires sudo)
  - `test_full_proxy_cycle` (requires sudo)
- Runs full test suite: `pytest tests/ -v`

### Phase 11: Restore Original State
- Restores backed-up configurations
- Returns system to pre-test state
- Ensures no side effects

---

## Expected Results

### ✅ Full Success Output:
```
========================================
TEST SUITE COMPLETE
========================================
Tests Passed: 20+
Tests Failed: 0

🎉 ALL TESTS PASSED! 🎉
The Multimedia PPA Manager is fully functional with root privileges.
```

### Test Counters:
- **Green ✓ PASSED**: Functionality works correctly
- **Red ✗ FAILED**: Issue detected (see error details)

---

## Key Features Tested

1. **Proxy Management (Full Cycle)**
   - Enable proxies → Test → Disable proxies → Verify clean state
   - Intel corporate proxy URLs:
     - HTTP: `http://proxy-dmz.intel.com:911`
     - HTTPS: `http://proxy-dmz.intel.com:912`
     - FTP: `ftp://proxy-dmz.intel.com:21`

2. **Multi-Package-Manager Support**
   - APT (Debian/Ubuntu)
   - Snap (Universal packages)
   - Flatpak (Universal packages)
   - pip (Python packages)
   - Conda (optional)
   - npm (optional)
   - git (optional)

3. **Health Monitoring**
   - Auto-detection of available managers
   - Health diagnostics
   - Issue reporting
   - Auto-fix suggestions

4. **Safe Operations**
   - Automatic backup before changes
   - Automatic restore after tests
   - No permanent system modifications
   - Clean rollback on failure

---

## Manual Testing Commands

If you prefer to test individual components:

### 1. Proxy Status (No sudo required)
```bash
cd ~/multimedia-ppa-manager/src/utils
python3 proxy_manager.py status
```

### 2. Enable Proxies (Requires sudo)
```bash
cd ~/multimedia-ppa-manager/src/utils
sudo python3 proxy_manager.py enable
```

### 3. Disable Proxies (Requires sudo)
```bash
cd ~/multimedia-ppa-manager/src/utils
sudo python3 proxy_manager.py disable
```

### 4. Package Manager Health Check
```bash
cd ~/multimedia-ppa-manager
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from utils.package_manager_health import PackageManagerHealthCheck
pm = PackageManagerHealthCheck()
results = pm.run_full_health_check()
for mgr, result in results.items():
    print(f"{mgr}: {result}")
EOF
```

### 5. Run All Unit Tests (Requires sudo for some)
```bash
cd ~/multimedia-ppa-manager
sudo python3 -m pytest tests/ -v
```

### 6. APT Update with Proxy
```bash
sudo apt-get update
```

### 7. Install Package via APT
```bash
sudo apt-get install -y curl
```

---

## Troubleshooting

### Issue: "Permission denied" errors
**Solution**: Make sure to run with `sudo`:
```bash
sudo bash ~/multimedia-ppa-manager/sudo_full_test.sh
```

### Issue: Proxy tests fail
**Check**: Are you on Intel network or have VPN access?
```bash
curl -x http://proxy-dmz.intel.com:911 http://www.google.com
```

### Issue: Package manager not found
**Note**: Some package managers are optional (Conda, npm, yarn). The script gracefully handles missing managers.

### Issue: Tests fail to restore state
**Manual restore**:
```bash
sudo cp /tmp/mmpm_backup/apt.conf.bak /etc/apt/apt.conf
sudo cp /tmp/mmpm_backup/environment.bak /etc/environment
```

---

## What Makes This Script Special

✅ **Comprehensive**: Tests ALL functionality in one command  
✅ **Safe**: Automatic backup/restore of system files  
✅ **Production-Ready**: Tests real package installations  
✅ **Colorful Output**: Easy to read test results  
✅ **Intel Corporate Proxy**: Pre-configured for Intel network  
✅ **Multi-Manager**: Tests 7+ package managers  
✅ **Symmetric Operations**: Verifies clean add/remove  
✅ **Exit Codes**: Returns 0 on success, 1 on failure  

---

## File Locations

- **Test Script**: `~/multimedia-ppa-manager/sudo_full_test.sh`
- **Backup Location**: `/tmp/mmpm_backup/`
- **ProxyManager**: `~/multimedia-ppa-manager/src/utils/proxy_manager.py`
- **Health Check**: `~/multimedia-ppa-manager/src/utils/package_manager_health.py`
- **Config Manager**: `~/multimedia-ppa-manager/src/utils/config_manager.py`
- **Tests**: `~/multimedia-ppa-manager/tests/`

---

## Success Indicators

After running the script, you should see:

1. ✅ Proxies successfully enabled for APT, pip, environment
2. ✅ APT update successful (with proxy)
3. ✅ Package installation successful (curl via APT)
4. ✅ All package managers detected
5. ✅ Health checks completed
6. ✅ Proxies successfully disabled (clean removal)
7. ✅ Unit tests pass (including sudo tests)
8. ✅ Original state restored

**Final message**: "🎉 ALL TESTS PASSED! 🎉"

---

## Production Usage

Once tests pass, you can use these commands in production:

```bash
# Enable proxies before updates
sudo python3 ~/multimedia-ppa-manager/src/utils/proxy_manager.py enable

# Update and install packages
sudo apt-get update
sudo apt-get install <package-name>

# Disable proxies after (if needed)
sudo python3 ~/multimedia-ppa-manager/src/utils/proxy_manager.py disable

# Check status anytime (no sudo)
python3 ~/multimedia-ppa-manager/src/utils/proxy_manager.py status
```

---

## Quick Reference Card

| Command | Requires Sudo | Purpose |
|---------|---------------|---------|
| `sudo bash sudo_full_test.sh` | ✅ Yes | **Run ALL tests** |
| `python3 proxy_manager.py status` | ❌ No | Check proxy status |
| `sudo python3 proxy_manager.py enable` | ✅ Yes | Enable all proxies |
| `sudo python3 proxy_manager.py disable` | ✅ Yes | Disable all proxies |
| `sudo python3 -m pytest tests/ -v` | ✅ Yes | Run all unit tests |
| `python3 -m pytest tests/ -k 'not proxy'` | ❌ No | Run non-sudo tests |

---

**Ready to test?** Just run:

```bash
sudo bash ~/multimedia-ppa-manager/sudo_full_test.sh
```

This will validate **100% of the project's functionality** with root privileges! 🚀
