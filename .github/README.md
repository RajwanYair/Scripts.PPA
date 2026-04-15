# .github Directory

This directory contains GitHub-specific configuration files, templates, and workflows for the Multimedia PPA Manager project.

## 📁 Directory Structure

```
.github/
├── workflows/              # GitHub Actions workflows
│   ├── ci.yml             # Continuous Integration
│   ├── release.yml        # Release automation
│   ├── codeql.yml         # Security scanning
│   ├── dependencies.yml   # Dependency updates
│   ├── stale.yml          # Stale issue management
│   └── labeler.yml        # Automatic PR labeling
├── ISSUE_TEMPLATE/         # Issue templates
│   ├── bug_report.md      # Bug report template
│   ├── feature_request.md # Feature request template
│   ├── package_request.md # Package addition template
│   └── config.yml         # Issue template configuration
├── copilot-instructions.md # GitHub Copilot AI instructions
├── pull_request_template.md # PR template
├── CONTRIBUTING.md         # Contribution guidelines
├── SECURITY.md            # Security policy
├── SUPPORT.md             # Support resources
├── dependabot.yml         # Dependabot configuration
├── labeler.yml            # File-based PR labeling
├── pr-labeler.yml         # Branch-based PR labeling
└── README.md              # This file
```

## 🔄 GitHub Actions Workflows

### CI Workflow (`workflows/ci.yml`)
**Trigger**: Push to main/develop, Pull requests  
**Purpose**: Run tests, linting, and code quality checks

**Jobs**:
- **Test**: Run pytest on multiple Python versions (3.8-3.12) and Ubuntu versions
- **Lint**: Check code formatting (Black), linting (flake8), type checking (mypy)
- **Security**: Scan for vulnerabilities (safety, bandit)
- **Build**: Build distribution packages

**Usage**: Automatically runs on every push and PR

### Release Workflow (`workflows/release.yml`)
**Trigger**: Git tags matching `v*.*.*`  
**Purpose**: Create GitHub releases and publish to PyPI

**Steps**:
1. Build distribution packages
2. Generate changelog
3. Create GitHub release
4. Publish to PyPI (if stable release)

**Usage**: Create a tag to trigger release:
```bash
git tag -a v6.1.0 -m "Release version 6.1.0"
git push origin v6.1.0
```

### CodeQL Workflow (`workflows/codeql.yml`)
**Trigger**: Push, Pull requests, Weekly schedule  
**Purpose**: Automated security vulnerability scanning

**Features**:
- Security-extended queries
- Quality checks
- Automated security advisories

### Dependencies Workflow (`workflows/dependencies.yml`)
**Trigger**: Weekly schedule, Manual  
**Purpose**: Check and update Python dependencies

**Features**:
- Automated dependency updates
- Security vulnerability checks
- Creates PR with updates

### Stale Workflow (`workflows/stale.yml`)
**Trigger**: Daily schedule  
**Purpose**: Manage inactive issues and PRs

**Configuration**:
- Issues: Stale after 60 days, close after 7
- PRs: Stale after 45 days, close after 7
- Exempt labels: pinned, security, roadmap

### Labeler Workflow (`workflows/labeler.yml`)
**Trigger**: PR open/update  
**Purpose**: Automatically label PRs

**Features**:
- File-based labeling (which files changed)
- Branch-based labeling (branch name patterns)
- Size-based labeling (PR size)

## 📝 Issue Templates

### Bug Report (`ISSUE_TEMPLATE/bug_report.md`)
Use when reporting bugs or issues.

**Includes**:
- Bug description
- Expected vs actual behavior
- Steps to reproduce
- Environment information
- Error messages

### Feature Request (`ISSUE_TEMPLATE/feature_request.md`)
Use when proposing new features.

**Includes**:
- Feature description
- Problem it solves
- Use cases
- Implementation ideas
- Priority level

### Package Request (`ISSUE_TEMPLATE/package_request.md`)
Use when requesting new multimedia packages.

**Includes**:
- Package information
- Package manager details
- Use case justification
- Hardware requirements

## 🤖 GitHub Copilot Configuration

### Copilot Instructions (`copilot-instructions.md`)
Comprehensive instructions for GitHub Copilot AI assistant with **8 specialized agent modes**.

**Core Features**:
- Code style guidelines (PEP 8, 100-char lines)
- Type hints and docstring standards
- Package manager priorities (APT → Snap → Flatpak → pip)
- Security best practices
- Testing requirements (90%+ coverage goal)
- Common patterns and examples

**For Developers**: Review this file to understand project conventions

**For Copilot**: These instructions help generate code that matches project standards

### Advanced Copilot Configuration (`copilot/`)

**NEW**: Specialized agent modes and prompt templates for enhanced AI assistance!

#### 📁 Directory Structure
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

#### 🎯 Specialized Modes

Use `@workspace /mode` to activate expert assistance:

| Mode | Trigger | Use When | Expertise |
|------|---------|----------|-----------|
| **Install Mode** | `@workspace /install-mode` | Adding packages, fixing installation | Package managers, bootstrap, hardware detection |
| **Test Mode** | `@workspace /test-mode` | Writing tests, improving coverage | Pytest, mocking, 90%+ coverage |
| **Fix Mode** | `@workspace /fix-mode` | Debugging errors, troubleshooting | Error resolution, root cause analysis |
| **Docs Mode** | `@workspace /docs-mode` | Writing documentation, examples | Google-style docs, tutorials, guides |
| **Security Mode** | `@workspace /security-mode` | Security audits, fixing vulnerabilities | Credential management, input validation |
| **Perf Mode** | `@workspace /perf-mode` | Optimizing speed, reducing memory | Caching, parallelization, profiling |
| **Deploy Mode** | `@workspace /deploy-mode` | Creating releases, Docker, packaging | CI/CD, distribution, containers |
| **Refactor Mode** | `@workspace /refactor-mode` | Improving structure, architecture | Modularity, design patterns, clean code |

#### 📋 Quick Examples

```bash
# Add a new package with expert guidance
@workspace /install-mode Add support for OBS Studio with NVENC support

# Write comprehensive tests
@workspace /test-mode Write tests for apt_manager.py with 90%+ coverage

# Security audit
@workspace /security-mode Audit proxy configuration for credential leaks

# Optimize performance
@workspace /perf-mode Optimize parallel installation to reduce time by 50%

# Debug an issue
@workspace /fix-mode Debug installation hang on WSL with proxy enabled

# Write documentation
@workspace /docs-mode Create tutorial for bootstrap system usage

# Prepare deployment
@workspace /deploy-mode Create Docker container with all package managers

# Refactor code
@workspace /refactor-mode Refactor multimedia_ppa_manager.py into modular structure
```

#### 🚀 Prompt Templates

Ready-to-use templates for common tasks in `copilot/prompts/prompt-templates.md`:

- **Package Management**: Add package, debug installation, optimize speed
- **Testing**: Write tests, fix failures, improve coverage  
- **Documentation**: Function docs, tutorials, README updates
- **Security**: Security audits, vulnerability fixes
- **Deployment**: Docker containers, release packages
- **Refactoring**: Modularity improvements, pattern extraction

#### ⚙️ Configuration (`copilot/config.json`)

Central configuration defines:
- 8 specialized modes with priorities
- Code standards (Python 3.8+, PEP 8, 100-char lines)
- Testing framework (pytest, 90% coverage target)
- Documentation format (Google-style docstrings)
- Security rules (no hard-coded secrets, parameterized commands)
- Auto-behaviors (suggest tests, check security, validate style)

#### 💡 Benefits

- **Faster Development**: Specialized modes provide targeted assistance
- **Higher Quality**: Consistent code style and patterns
- **Better Tests**: 90%+ coverage with proper mocking patterns
- **Improved Security**: Automatic security pattern checking
- **Comprehensive Docs**: Templates ensure complete documentation

#### 📚 Learn More

- **Full Documentation**: [copilot/README.md](copilot/README.md)
- **Mode Details**: [copilot/modes/](copilot/modes/)
- **Prompt Templates**: [copilot/prompts/prompt-templates.md](copilot/prompts/prompt-templates.md)
- **Configuration**: [copilot/config.json](copilot/config.json)

## 📋 Pull Request Template

### PR Template (`pull_request_template.md`)
Automatically populated when creating PRs.

**Sections**:
- Description and related issue
- Type of change
- Testing performed
- Code quality checklist
- Documentation checklist
- Breaking changes notes

**Usage**: Fill out all sections when creating a PR

## 📖 Documentation Files

### Contributing Guidelines (`CONTRIBUTING.md`)
Comprehensive guide for contributors.

**Topics**:
- Development setup
- Coding standards
- Testing guidelines
- Commit message format
- PR process
- Package manager guidelines

### Security Policy (`SECURITY.md`)
Security reporting and best practices.

**Topics**:
- Supported versions
- Vulnerability reporting process
- Security best practices
- Known security considerations

### Support Resources (`SUPPORT.md`)
Help and support information.

**Topics**:
- Documentation links
- Community support channels
- Common issues and solutions
- Diagnostic commands
- Contact information

## 🏷️ Labeling Configuration

### File-based Labels (`labeler.yml`)
Automatically labels PRs based on changed files.

**Labels**:
- `documentation`: Changes to docs
- `core`: Core functionality
- `tests`: Test changes
- `configuration`: Config files
- `dependencies`: Package updates
- Package manager specific labels

### Branch-based Labels (`pr-labeler.yml`)
Labels based on branch naming convention.

**Patterns**:
- `feature/*` → `feature` label
- `fix/*` → `bugfix` label
- `docs/*` → `documentation` label
- `test/*` → `test` label

## 🤖 Dependabot Configuration

### Dependabot (`dependabot.yml`)
Automated dependency updates.

**Features**:
- Weekly Python dependency updates
- GitHub Actions updates
- Grouped updates for related packages
- Automatic PR creation
- Configured ignore lists

**Usage**: Dependabot runs automatically, review and merge PRs

## 🎯 Best Practices

### For Contributors

1. **Read First**:
   - CONTRIBUTING.md
   - copilot-instructions.md
   - Code of conduct

2. **Use Templates**:
   - Fill out issue templates completely
   - Complete PR checklist
   - Link related issues

3. **Follow Conventions**:
   - Code style (PEP 8)
   - Commit messages (Conventional Commits)
   - Branch naming (feature/, fix/, etc.)

4. **Test Locally**:
   ```bash
   # Run tests
   python -m pytest tests/ -v
   
   # Check formatting
   black --check src/ tests/
   
   # Run linting
   flake8 src/ tests/
   ```

### For Maintainers

1. **Review PRs**:
   - Check all items in PR template
   - Run CI workflows
   - Test locally when needed
   - Provide constructive feedback

2. **Manage Issues**:
   - Label appropriately
   - Assign to milestones
   - Close duplicates
   - Link related issues

3. **Release Process**:
   - Update CHANGELOG.md
   - Create version tag
   - Monitor release workflow
   - Announce release

## 📊 Workflow Status Badges

Add these to your README.md:

```markdown
![CI Tests](https://github.com/YOUR_USERNAME/multimedia-ppa-manager/workflows/CI%20-%20Tests/badge.svg)
![CodeQL](https://github.com/YOUR_USERNAME/multimedia-ppa-manager/workflows/CodeQL/badge.svg)
![Release](https://github.com/YOUR_USERNAME/multimedia-ppa-manager/workflows/Release/badge.svg)
```

## 🔗 Useful Links

- **GitHub Actions Documentation**: https://docs.github.com/actions
- **Dependabot Documentation**: https://docs.github.com/code-security/dependabot
- **Issue Templates**: https://docs.github.com/communities/using-templates
- **CodeQL**: https://codeql.github.com/docs/
- **GitHub Copilot**: https://docs.github.com/copilot

## 📝 Customization

### Replace Placeholders

Before using, replace these placeholders:
- `YOUR_USERNAME` → Your GitHub username
- `security@your-domain.com` → Your security contact email
- `support@your-domain.com` → Your support email

### Enable Features

1. **CodeQL**: Enabled in repository settings → Security
2. **Dependabot**: Enabled in repository settings → Security
3. **Actions**: Enabled in repository settings → Actions

### Add Secrets

Required secrets for workflows:
- `CODECOV_TOKEN`: For coverage reporting (optional)
- `PYPI_TOKEN`: For publishing to PyPI (for releases)

Add in: Repository Settings → Secrets and variables → Actions

## 🛠️ Maintenance

### Regular Tasks

- Review and merge Dependabot PRs
- Monitor CI workflow failures
- Update security policies
- Review stale issues/PRs
- Update documentation

### Monthly Reviews

- Check workflow performance
- Review open issues
- Update labels and milestones
- Review security advisories

---

**Last Updated**: October 22, 2025  
**Version**: 1.0.0

For questions about GitHub configuration, open an issue with the `github` label.
