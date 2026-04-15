# Multimedia PPA Manager - Quick Reference Guide

## ✅ FIXED - Main CLI Now Working!

The `multimedia-ppa-manager` command is now fully functional and simplified.

---

## Available Commands

### 1. **System Status** (Overview)
```bash
python3 multimedia-ppa-manager status
```
Shows complete system status including:
- Proxy configuration summary (3/7 managers enabled)
- Package managers available (7/10 detected)
- Configuration environment and files loaded

**Output:**
```
Multimedia PPA Manager v7.0.0
==================================================

[1] Proxy Configuration:
  Enabled: 3/7 managers

[2] Package Managers:
  Available: 7/10 managers

[3] Configuration:
  Environment: development
  Files loaded: 1
```

---

### 2. **Proxy Status** (Detailed)
```bash
python3 multimedia-ppa-manager proxy-status
```
Shows proxy configuration for all 7 package managers:
- environment (system-wide)
- apt, snap, conda, npm, pip, git

**Output:**
```
Proxy Configuration Status:
==================================================
environment          : [ENABLED]
apt                  : [ENABLED]
pip                  : [ENABLED]
snap                 : [DISABLED]
```

---

### 3. **Enable Proxies** ⚠️ Requires sudo
```bash
sudo python3 multimedia-ppa-manager proxy-enable
```
Enables Intel corporate proxies for ALL package managers symmetrically.

**Proxy URLs configured:**
- HTTP: `http://proxy-dmz.intel.com:911`
- HTTPS: `http://proxy-dmz.intel.com:912`
- FTP: `ftp://proxy-dmz.intel.com:21`

**Output:**
```
✓ Proxies enabled for all package managers
```

---

### 4. **Disable Proxies** ⚠️ Requires sudo
```bash
sudo python3 multimedia-ppa-manager proxy-disable
```
Disables proxies for ALL package managers with clean removal (no residual clutter).

**Output:**
```
✓ Proxies disabled for all package managers
```

---

### 5. **Health Check**
```bash
python3 multimedia-ppa-manager health-check
```
Runs comprehensive health diagnostics on all package managers:
- Detects available managers (10 total: apt, snap, flatpak, conda, npm, pip, cargo, gem, pipx, yarn)
- Checks health status for each
- Reports issues and warnings

**Output:**
```
Available Managers:
  apt             : ✓ AVAILABLE
  snap            : ✓ AVAILABLE
  flatpak         : ✓ AVAILABLE
  pip             : ✓ AVAILABLE
  ...

Running Health Diagnostics...
⚠ Some package managers have issues (see warnings above)
```

---

### 6. **Configuration Summary**
```bash
python3 multimedia-ppa-manager config-show
```
Shows current configuration:
- Application name and version
- Environment (development/production)
- Loaded configuration files

**Output:**
```
Configuration Summary:
==================================================
Application: Multimedia PPA Manager
Version: 7.0.0
Environment: development

Loaded Files:
  - /home/user/multimedia-ppa-manager/config/default.yaml
```

---

### 7. **Help**
```bash
python3 multimedia-ppa-manager --help
```
Shows all available commands with examples.

---

### 8. **Version**
```bash
python3 multimedia-ppa-manager --version
```
Shows version number: `7.0.0`

---

## Usage from Any Directory

The command works from any directory as long as you provide the path:

```bash
# From home directory
python3 ~/multimedia-ppa-manager/multimedia-ppa-manager status

# From project directory
cd ~/multimedia-ppa-manager
python3 multimedia-ppa-manager status

# Shortcut: Create alias in ~/.bashrc
echo 'alias mmpm="python3 ~/multimedia-ppa-manager/multimedia-ppa-manager"' >> ~/.bashrc
source ~/.bashrc

# Then use:
mmpm status
mmpm proxy-status
sudo mmpm proxy-enable
```

---

## Common Workflows

### Check System Before Update
```bash
python3 multimedia-ppa-manager status
python3 multimedia-ppa-manager health-check
```

### Enable Proxy → Update → Disable Proxy
```bash
# 1. Enable proxies
sudo python3 multimedia-ppa-manager proxy-enable

# 2. Update packages
sudo apt-get update
sudo apt-get upgrade

# 3. Disable proxies (optional)
sudo python3 multimedia-ppa-manager proxy-disable

# 4. Verify
python3 multimedia-ppa-manager proxy-status
```

### Daily Health Check
```bash
python3 multimedia-ppa-manager health-check
```

---

## What Was Fixed

### ❌ Old Issue:
```
python3 multimedia-ppa-manager status
# Error: No module named 'core.package_manager_bootstrap'
```

The old script tried to import deleted modules (`core.package_manager_bootstrap`, `cli.main_cli`, `gui.tkinter_app`, `gui.fastapi_app`) that were removed during project consolidation.

### ✅ Fixed:
- Removed all references to deleted modules
- Simplified to use only existing utilities:
  - `utils.proxy_manager.ProxyManager`
  - `utils.package_manager_health.PackageManagerHealthCheck`
  - `utils.config_manager.ConfigurationManager`
- All commands now work without errors
- No bootstrap required
- Clean, focused CLI interface

---

## File Location

**Script:** `~/multimedia-ppa-manager/multimedia-ppa-manager`  
**Size:** ~6 KB (simplified from 15 KB)  
**Python:** 3.10+  
**Dependencies:** PyYAML (already installed)

---

## Permissions Note

| Command | Requires sudo | Why |
|---------|---------------|-----|
| `status` | ❌ No | Read-only |
| `proxy-status` | ❌ No | Read-only |
| `health-check` | ❌ No | Read-only |
| `config-show` | ❌ No | Read-only |
| `proxy-enable` | ✅ Yes | Writes to `/etc/apt/apt.conf`, `/etc/environment` |
| `proxy-disable` | ✅ Yes | Writes to `/etc/apt/apt.conf`, `/etc/environment` |

---

## Troubleshooting

### Issue: Command not found
**Solution:**
```bash
# Make sure file is executable
chmod +x ~/multimedia-ppa-manager/multimedia-ppa-manager

# Or always use python3 explicitly
python3 ~/multimedia-ppa-manager/multimedia-ppa-manager status
```

### Issue: Permission denied (proxy commands)
**Solution:**
```bash
# Always use sudo for proxy enable/disable
sudo python3 ~/multimedia-ppa-manager/multimedia-ppa-manager proxy-enable
```

### Issue: Module import errors
**Solution:**
```bash
# Make sure you're in the right directory or use full path
cd ~/multimedia-ppa-manager
python3 multimedia-ppa-manager status

# Or always use absolute path
python3 ~/multimedia-ppa-manager/multimedia-ppa-manager status
```

---

## Integration with Root Test Suite

The comprehensive root test suite (`sudo_full_test.sh`) uses these CLI commands internally:

```bash
# The test suite calls:
python3 src/utils/proxy_manager.py enable
python3 src/utils/proxy_manager.py disable
python3 src/utils/proxy_manager.py status

# You can also use the main CLI:
python3 multimedia-ppa-manager proxy-enable
python3 multimedia-ppa-manager proxy-disable
python3 multimedia-ppa-manager proxy-status
```

Both work identically!

---

## Summary

✅ **Fixed:** Main CLI now works without bootstrap errors  
✅ **Simplified:** Only 6 commands (was 20+)  
✅ **Focused:** Proxy management + health checks + config  
✅ **Clean:** No deleted module references  
✅ **Tested:** All commands verified on WSL  

**You can now use:**
```bash
python3 multimedia-ppa-manager status
```

**From anywhere with full path:**
```bash
python3 ~/multimedia-ppa-manager/multimedia-ppa-manager status
```

🎉 **Problem solved!**
