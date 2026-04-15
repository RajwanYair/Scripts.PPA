# GitHub Copilot Configuration

This directory contains advanced GitHub Copilot configuration, specialized agent modes, and reusable prompt templates for the Multimedia PPA Manager project.

## 📁 Directory Structure

```
copilot/
├── config.json              # Central Copilot configuration
├── modes/                   # Specialized agent modes
│   ├── package-manager-mode.md
│   ├── testing-mode.md
│   └── security-mode.md
└── prompts/                 # Reusable prompt templates
    └── prompt-templates.md
```

## 🎯 What's Included

### 1. **Configuration** (`config.json`)
Central configuration file that defines:
- ✅ 8 specialized agent modes
- ✅ Code standards and style preferences
- ✅ Testing and documentation requirements
- ✅ Context loading rules
- ✅ Auto-behavior settings
- ✅ Project structure definitions

### 2. **Specialized Modes** (`modes/`)
Detailed documentation for each agent mode:

#### Package Manager Mode
- Expert in installation across 10 package managers
- Bootstrap system integration
- Hardware-aware installation
- Parallel processing optimization
- **Trigger**: `@workspace /install-mode`

#### Testing Mode
- Comprehensive test writing (90%+ coverage goal)
- Mocking external dependencies
- Arrange-Act-Assert pattern
- Pytest fixtures and parametrized tests
- **Trigger**: `@workspace /test-mode`

#### Security Mode
- Security vulnerability detection
- Credential management
- Command injection prevention
- Input validation patterns
- **Trigger**: `@workspace /security-mode`

### 3. **Prompt Templates** (`prompts/`)
Ready-to-use prompts for common tasks:
- 📦 Package management (add, debug, optimize)
- 🧪 Testing (write tests, fix failures, improve coverage)
- 📝 Documentation (functions, tutorials, README updates)
- 🔒 Security (audits, vulnerability fixes)
- 🚀 Deployment (Docker, releases)
- 🎨 Refactoring (modularity, patterns)

## 🚀 Quick Start

### Using Specialized Modes

```bash
# Install a new package with expert guidance
@workspace /install-mode Add support for OBS Studio with GPU encoding

# Write comprehensive tests
@workspace /test-mode Write tests for apt_manager.py with 90%+ coverage

# Security audit
@workspace /security-mode Audit proxy configuration for credential leaks

# Performance optimization
@workspace /perf-mode Optimize parallel package installation

# Debug an issue
@workspace /fix-mode Debug installation hang on WSL with proxy

# Write documentation
@workspace /docs-mode Create tutorial for proxy configuration

# Prepare deployment
@workspace /deploy-mode Create Docker container with all package managers

# Refactor code
@workspace /refactor-mode Refactor multimedia_ppa_manager.py for modularity
```

### Using Prompt Templates

1. Open `prompts/prompt-templates.md`
2. Find the template for your task
3. Copy and fill in the `[PLACEHOLDERS]`
4. Use with appropriate mode

Example:
```
@workspace /install-mode

Task: Add support for OBS Studio

Requirements:
- Check availability in APT, Snap, Flatpak
- Add to multimedia_packages.txt
- Include hardware requirements: NVIDIA GPU for NVENC
- Add installation verification
- Update FULL_INSTALLATION_GUIDE.md

Hardware considerations: NVIDIA GPU (optional but recommended for encoding)
Dependencies: FFmpeg, x264, Qt5
```

## 📋 Mode Selection Guide

| Task | Mode | Template |
|------|------|----------|
| Add new package | `/install-mode` | Add New Package |
| Fix installation | `/fix-mode` | Debug Installation Failure |
| Write tests | `/test-mode` | Write Unit Tests |
| Fix test | `/test-mode` | Fix Failing Test |
| Security check | `/security-mode` | Security Audit |
| Optimize speed | `/perf-mode` | Optimize Performance |
| Write docs | `/docs-mode` | Write Function Documentation |
| Create release | `/deploy-mode` | Create Release Package |
| Refactor code | `/refactor-mode` | Refactor for Modularity |

## 🎓 How Copilot Uses This

### Automatic Context Loading

When you use a specialized mode, Copilot automatically loads relevant context:

```
/install-mode → Loads:
  - Package manager implementations
  - Bootstrap system docs
  - Package lists
  - Hardware detection code
  
/test-mode → Loads:
  - All test files
  - Pytest configuration
  - Mock patterns
  - CI/CD workflows
  
/security-mode → Loads:
  - All source code
  - Security documentation
  - Proxy configuration
  - Authentication patterns
```

### Code Standards Application

Copilot follows project-specific standards from `config.json`:
- Python 3.8+ with PEP 8 style (100-char lines)
- Google-style docstrings with type hints
- APT → Snap → Flatpak → pip priority
- 90%+ test coverage goal
- Security: no hard-coded secrets, parameterized commands

### Auto-Behaviors

Copilot automatically:
- ✅ Suggests tests for new code
- ✅ Recommends documentation updates
- ✅ Checks security patterns
- ✅ Validates code style
- ✅ Recommends refactoring when appropriate

## 🔧 Configuration Details

### Mode Configuration (`config.json`)

Each mode has:
- **Enabled**: Whether mode is active
- **Aliases**: Alternative trigger commands
- **Priority**: Critical/High/Medium
- **Context Files**: Relevant files to load
- **Description**: What the mode specializes in

Example:
```json
{
  "install-mode": {
    "enabled": true,
    "aliases": ["pkg-mode", "install", "package"],
    "priority": "high",
    "context_files": [
      "src/core/*_manager.py",
      "src/core/package_manager_bootstrap.py",
      "*_packages.txt"
    ]
  }
}
```

### Code Standards

```json
{
  "code_standards": {
    "language": "python",
    "version": "3.8+",
    "style_guide": "PEP 8",
    "line_length": 100,
    "docstring_format": "Google",
    "type_hints": "required",
    "package_manager_priority": ["apt", "snap", "flatpak", "pip"]
  }
}
```

### Testing Configuration

```json
{
  "testing": {
    "framework": "pytest",
    "coverage_target": 90,
    "mock_external_calls": true,
    "fixtures": "tests/conftest.py"
  }
}
```

## 💡 Best Practices

### ✅ DO

1. **Use specific modes** for better context
   ```
   ✅ @workspace /install-mode Add VLC
   ❌ @workspace Add VLC
   ```

2. **Fill out templates completely**
   - All placeholders replaced
   - Context provided
   - Expected outcomes stated

3. **Iterate and refine**
   - Start with mode
   - Review Copilot response
   - Ask follow-up questions

4. **Combine modes when appropriate**
   ```
   @workspace /install-mode Add package X
   # Then test it:
   @workspace /test-mode Write tests for package X installation
   ```

### ❌ DON'T

1. **Don't skip context** - Provide all relevant information
2. **Don't use wrong mode** - Use mode selection guide
3. **Don't ignore templates** - They include important details
4. **Don't mix concerns** - One task per conversation

## 📊 Mode Capabilities Matrix

| Mode | Code Gen | Testing | Docs | Security | Refactor | Deploy |
|------|----------|---------|------|----------|----------|--------|
| **Install** | ✅ | ⚠️ | ⚠️ | ⚠️ | ❌ | ❌ |
| **Test** | ⚠️ | ✅ | ⚠️ | ⚠️ | ❌ | ❌ |
| **Fix** | ✅ | ✅ | ⚠️ | ⚠️ | ⚠️ | ❌ |
| **Docs** | ❌ | ❌ | ✅ | ❌ | ❌ | ⚠️ |
| **Security** | ⚠️ | ✅ | ⚠️ | ✅ | ⚠️ | ❌ |
| **Perf** | ✅ | ⚠️ | ⚠️ | ⚠️ | ✅ | ❌ |
| **Deploy** | ⚠️ | ❌ | ✅ | ⚠️ | ❌ | ✅ |
| **Refactor** | ✅ | ✅ | ⚠️ | ⚠️ | ✅ | ❌ |

Legend: ✅ Primary | ⚠️ Secondary | ❌ Not Applicable

## 🎯 Success Metrics

Using these Copilot configurations should result in:
- **Faster development** - Reduced time for common tasks
- **Higher quality** - Consistent code style and patterns
- **Better tests** - 90%+ coverage with proper mocking
- **Improved security** - Fewer vulnerabilities
- **Better docs** - Comprehensive and consistent documentation

## 🔄 Updates and Maintenance

### When to Update

- Adding new package managers → Update `install-mode`
- New testing patterns → Update `test-mode`
- Security best practices change → Update `security-mode`
- Project structure changes → Update `config.json`

### How to Update

1. Edit relevant mode file in `modes/`
2. Update `config.json` if needed
3. Add new prompts to `prompts/prompt-templates.md`
4. Test with actual Copilot queries
5. Document changes in `.github/CHANGELOG.md`

## 📚 Related Documentation

- **Parent Directory**: `.github/` - GitHub configuration
- **Instructions**: `.github/copilot-instructions.md` - General Copilot guidelines
- **Contributing**: `.github/CONTRIBUTING.md` - Contribution guidelines
- **Security**: `.github/SECURITY.md` - Security policy

## 🆘 Troubleshooting

### Copilot not loading context?
- Ensure mode is enabled in `config.json`
- Check file paths in `context_files`
- Try using full mode name (not alias)

### Getting generic responses?
- Use specific mode for your task
- Fill out prompt template completely
- Provide more context in your query

### Mode not working?
- Verify mode exists in `modes/` directory
- Check `config.json` for mode configuration
- Update to latest Copilot version

### Wrong code style?
- Check `code_standards` in `config.json`
- Verify `.github/copilot-instructions.md` is up to date
- Explicitly mention standards in your prompt

## 🚀 Advanced Usage

### Custom Modes

Create your own mode:

1. Create `modes/my-custom-mode.md`
2. Add configuration to `config.json`:
   ```json
   {
     "my-custom-mode": {
       "enabled": true,
       "aliases": ["custom"],
       "priority": "medium",
       "context_files": ["relevant/files/**/*.py"]
     }
   }
   ```
3. Document in this README

### Custom Prompts

Add project-specific prompts:

1. Edit `prompts/prompt-templates.md`
2. Follow existing template format
3. Include mode recommendations
4. Add to usage guide

### Integration with CI/CD

```yaml
# .github/workflows/copilot-validation.yml
name: Validate Copilot Config

on: [push]

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Validate config.json
        run: |
          python -m json.tool .github/copilot/config.json
          # Add more validation as needed
```

## 📞 Support

- **Issues**: Open a GitHub issue with `copilot` label
- **Discussions**: Use GitHub Discussions for questions
- **Documentation**: See `.github/SUPPORT.md`

---

**Version**: 1.0.0  
**Last Updated**: October 22, 2025  
**Maintainer**: Project Team  
**Status**: ✅ Production Ready
