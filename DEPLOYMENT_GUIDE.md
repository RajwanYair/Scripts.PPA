# 📦 Deployment Guide - Multimedia PPA Manager v7.0.0

## Quick Summary

Transfer these files to the target machine:
- **Entire project folder** OR
- **Just the essentials** (see below)

---

## Method 1: Simple Copy (Recommended)

### **Copy Entire Project Folder**

**From Windows to another Windows machine:**
```powershell
# Using network share
Copy-Item -Recurse "C:\Users\ryair\OneDrive - Intel Corporation\Documents\MyScripts\Scripts.PPA" \\target-machine\Share\

# Using USB
Copy-Item -Recurse "C:\Users\ryair\OneDrive - Intel Corporation\Documents\MyScripts\Scripts.PPA" D:\
```

**From Windows to Linux/WSL:**
```powershell
# Using SCP
scp -r "C:\Users\ryair\OneDrive - Intel Corporation\Documents\MyScripts\Scripts.PPA" user@target-machine:/home/user/

# Using WinSCP (GUI tool) - drag and drop
```

**From WSL to another Linux machine:**
```bash
# Using SCP
scp -r ~/multimedia-ppa-manager user@target-machine:/home/user/

# Using rsync (preserves permissions)
rsync -avz ~/multimedia-ppa-manager user@target-machine:/home/user/
```

---

## Method 2: Essential Files Only (Minimal Transfer)

### **Create Minimal Package**

```bash
cd "/mnt/c/Users/ryair/OneDrive - Intel Corporation/Documents/MyScripts/Scripts.PPA"

# Create archive with only essentials
tar -czf multimedia-ppa-manager-minimal.tar.gz \
  --exclude='*.pyc' \
  --exclude='__pycache__' \
  --exclude='.pytest_cache' \
  --exclude='*.egg-info' \
  --exclude='archive' \
  --exclude='deployment' \
  src/ \
  config/ \
  tests/ \
  multimedia-ppa-manager \
  *.sh \
  *.py \
  *.txt \
  *.md \
  VERSION \
  LICENSE
```

**File size:** ~200 KB (vs ~1.4 MB full project)

### **Transfer Archive**

```bash
# Generate checksum
sha256sum multimedia-ppa-manager-minimal.tar.gz > multimedia-ppa-manager-minimal.sha256

# Transfer both files
scp multimedia-ppa-manager-minimal.tar.gz multimedia-ppa-manager-minimal.sha256 user@target:/tmp/
```

---

## Method 3: Using Git (If available)

```bash
# On source machine: Push to Git
cd "/mnt/c/Users/ryair/OneDrive - Intel Corporation/Documents/MyScripts/Scripts.PPA"
git init
git add src/ config/ tests/ *.sh *.py *.txt *.md VERSION LICENSE multimedia-ppa-manager
git commit -m "Package for deployment"
git remote add origin https://github.com/yourusername/multimedia-ppa-manager.git
git push -u origin main

# On target machine: Clone
git clone https://github.com/yourusername/multimedia-ppa-manager.git
cd multimedia-ppa-manager
```

---

## Method 4: HTTP Server (Local Network)

**On source machine (Windows):**
```powershell
cd "C:\Users\ryair\OneDrive - Intel Corporation\Documents\MyScripts\Scripts.PPA"
python -m http.server 8000
# Note the IP address: ipconfig
```

**On target machine (Linux):**
```bash
# Download entire project
wget -r -np -nH --cut-dirs=3 http://source-ip:8000/

# Or download specific archive
wget http://source-ip:8000/multimedia-ppa-manager-minimal.tar.gz
```

---

## On Target Machine: Installation

### **Step 1: Extract (if using archive)**
```bash
cd ~
tar -xzf multimedia-ppa-manager-minimal.tar.gz
cd multimedia-ppa-manager
```

### **Step 2: Make Scripts Executable**
```bash
chmod +x multimedia-ppa-manager *.sh
```

### **Step 3: Quick Test**
```bash
python3 multimedia-ppa-manager --version
python3 multimedia-ppa-manager status
```

### **Step 4: Install Missing Package Managers (Optional)**
```bash
# User-space install
bash install_all_package_managers.sh

# OR site-level install
sudo bash install_all_package_managers.sh
```

### **Step 5: Run Tests**
```bash
# Non-sudo tests
bash comprehensive_test_all_managers.sh

# Root-level tests
sudo bash sudo_full_test.sh
```

---

## Transfer Methods Comparison

| Method | Speed | Complexity | Best For |
|--------|-------|------------|----------|
| **Network Share** | ⚡⚡⚡ Fast | ⭐ Easy | Windows ↔ Windows |
| **SCP** | ⚡⚡ Medium | ⭐⭐ Medium | Windows ↔ Linux |
| **USB Drive** | ⚡⚡⚡ Fast | ⭐ Easy | Air-gapped systems |
| **Git** | ⚡ Slow | ⭐⭐⭐ Complex | Version control needed |
| **HTTP Server** | ⚡⚡ Medium | ⭐⭐ Medium | Local network only |
| **rsync** | ⚡⚡ Medium | ⭐⭐ Medium | Linux ↔ Linux |

---

## Essential Files Checklist

### **Must Have:**
- ✅ `src/` - Python source code
- ✅ `config/` - Configuration files
- ✅ `multimedia-ppa-manager` - Main CLI
- ✅ `install_all_package_managers.sh` - Package manager installer
- ✅ `VERSION` - Version info

### **Important:**
- ✅ `tests/` - Test suite
- ✅ `fix_apt_dependencies.sh` - APT fixer
- ✅ `sudo_full_test.sh` - Comprehensive tests
- ✅ `comprehensive_test_all_managers.sh` - Manager tests
- ✅ `README.md` - Documentation

### **Optional:**
- ⭕ `requirements.txt` - Python dependencies
- ⭕ `pyproject.toml` - Python project config
- ⭕ `setup.py` - Python setup script
- ⭕ `docs/` - Extended documentation

### **Not Needed:**
- ❌ `__pycache__/` - Compiled Python
- ❌ `.pytest_cache/` - Test cache
- ❌ `*.egg-info/` - Build artifacts
- ❌ `archive/` - Old files

---

## Quick Commands Reference

### **Create Minimal Archive (Linux/WSL):**
```bash
tar -czf ppa-mgr.tar.gz \
  --exclude='__pycache__' \
  --exclude='*.pyc' \
  --exclude='.pytest_cache' \
  --exclude='*.egg-info' \
  src/ config/ tests/ multimedia-ppa-manager *.sh VERSION LICENSE README.md
```

### **Transfer via SCP:**
```bash
scp ppa-mgr.tar.gz user@target:/tmp/
```

### **Extract on Target:**
```bash
cd /tmp
tar -xzf ppa-mgr.tar.gz
cd multimedia-ppa-manager
chmod +x multimedia-ppa-manager *.sh
python3 multimedia-ppa-manager status
```

---

## Troubleshooting

### **"Permission denied" on scripts**
```bash
chmod +x multimedia-ppa-manager *.sh
```

### **"ModuleNotFoundError" when running**
```bash
# Ensure you're in the project directory
cd /path/to/multimedia-ppa-manager
export PYTHONPATH="$PWD:$PYTHONPATH"
python3 multimedia-ppa-manager status
```

### **Missing Python packages**
```bash
pip3 install --user pyyaml requests
# Or install all dependencies
pip3 install --user -r requirements.txt
```

---

## Example: Complete Deployment Workflow

```bash
# ═══════════════════════════════════════════════════════════
# ON SOURCE MACHINE (WSL)
# ═══════════════════════════════════════════════════════════
cd ~/multimedia-ppa-manager

# Create clean archive
tar -czf ~/ppa-mgr.tar.gz \
  --exclude='__pycache__' \
  --exclude='*.pyc' \
  src/ config/ tests/ multimedia-ppa-manager *.sh VERSION LICENSE README.md

# Generate checksum
sha256sum ~/ppa-mgr.tar.gz > ~/ppa-mgr.sha256

# Transfer
scp ~/ppa-mgr.tar.gz ~/ppa-mgr.sha256 user@192.168.1.100:/tmp/

# ═══════════════════════════════════════════════════════════
# ON TARGET MACHINE
# ═══════════════════════════════════════════════════════════
cd /tmp

# Verify integrity
sha256sum -c ppa-mgr.sha256

# Extract
tar -xzf ppa-mgr.tar.gz
cd multimedia-ppa-manager

# Make executable
chmod +x multimedia-ppa-manager *.sh

# Quick test
python3 multimedia-ppa-manager --version
python3 multimedia-ppa-manager status

# Install package managers
bash install_all_package_managers.sh

# Run tests
bash comprehensive_test_all_managers.sh

# Done! ✓
```

---

## Support

For issues during deployment, check:
1. Python 3.8+ installed: `python3 --version`
2. Scripts are executable: `ls -la *.sh`
3. PYTHONPATH includes project: `export PYTHONPATH="$PWD:$PYTHONPATH"`
4. All required files present: Check checklist above

---

**Version:** 7.0.0  
**Last Updated:** November 5, 2025
