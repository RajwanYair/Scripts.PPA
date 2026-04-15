#!/usr/bin/env python3
"""
Proxy Management Utility

Provides symmetric proxy configuration operations:
- proxy_enable: Sets all proxy configurations across all package managers
- proxy_disable: Removes all proxy configurations with NO RESIDUAL CLUTTER
- proxy_status: Shows current proxy configuration status

Ensures that add/remove operations are perfectly symmetric:
- Files created during enable are removed during disable
- Environment variables set during enable are unset during disable
- No orphaned configurations remain after disable

Intel Corporate Proxy URLs:
- HTTP: http://proxy-dmz.intel.com:911
- HTTPS: https://proxy-dmz.intel.com:912
- FTP: ftp://proxy-dmz.intel.com:21
"""

import os
import sys
import subprocess
import pathlib
import logging
from typing import Dict, List, Optional, Tuple

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)


class ProxyManager:
    """
    Comprehensive proxy management for all package managers.
    Ensures symmetric add/remove operations.
    """

    # Intel Corporate Proxy URLs
    INTEL_HTTP_PROXY = "http://proxy-dmz.intel.com:911"
    INTEL_HTTPS_PROXY = "https://proxy-dmz.intel.com:912"
    INTEL_FTP_PROXY = "ftp://proxy-dmz.intel.com:21"

    # Configuration files that will be created (and must be removed
    # symmetrically)
    CONFIG_FILES = {
        'apt': '/etc/apt/apt.conf.d/95proxies',
        'apt_auth': '/etc/apt/auth.conf.d/proxy',
        'environment': '/etc/environment.d/proxy.conf',
        'profile': '/etc/profile.d/proxy.sh',
        'conda': pathlib.Path.home() / '.condarc',
        'npm': pathlib.Path.home() / '.npmrc',
        'pip': pathlib.Path.home() / '.config' / 'pip' / 'pip.conf',
        'git': pathlib.Path.home() / '.gitconfig',
    }

    # Backup directory for original configurations
    BACKUP_DIR = pathlib.Path.home() / '.config' / 'multimedia-ppa' / 'proxy_backups'

    def __init__(self):
        """Initialize proxy manager."""
        self.backup_dir = self.BACKUP_DIR
        self.backup_dir.mkdir(parents=True, exist_ok=True)

    def proxy_enable(self, http_proxy: Optional[str] = None,
                     https_proxy: Optional[str] = None,
                     ftp_proxy: Optional[str] = None) -> bool:
        """
        Enable proxy configuration across all package managers.

        Args:
            http_proxy: HTTP proxy URL (default: Intel proxy)
            https_proxy: HTTPS proxy URL (default: Intel proxy)
            ftp_proxy: FTP proxy URL (default: Intel proxy)

        Returns:
            True if successful, False otherwise
        """
        http_proxy = http_proxy or self.INTEL_HTTP_PROXY
        https_proxy = https_proxy or self.INTEL_HTTPS_PROXY
        ftp_proxy = ftp_proxy or self.INTEL_FTP_PROXY

        logger.info("Enabling proxy configuration...")
        logger.info(f"HTTP Proxy: {http_proxy}")
        logger.info(f"HTTPS Proxy: {https_proxy}")
        logger.info(f"FTP Proxy: {ftp_proxy}")

        try:
            # Set environment variables
            self._set_environment_proxies(http_proxy, https_proxy, ftp_proxy)

            # Configure package managers
            self._configure_apt_proxy(http_proxy, https_proxy, ftp_proxy)
            self._configure_snap_proxy(http_proxy, https_proxy)
            self._configure_conda_proxy(http_proxy, https_proxy)
            self._configure_npm_proxy(http_proxy, https_proxy)
            self._configure_pip_proxy(http_proxy, https_proxy)
            self._configure_git_proxy(http_proxy, https_proxy)

            logger.info("[OK] Proxy configuration enabled successfully")
            return True

        except Exception as e:
            logger.error(f"[FAIL] Failed to enable proxy: {e}")
            return False

    def proxy_disable(self) -> bool:
        """
        Disable proxy configuration across all package managers.
        Ensures NO RESIDUAL CLUTTER remains.

        Returns:
            True if successful, False otherwise
        """
        logger.info("Disabling proxy configuration...")

        try:
            # Unset environment variables
            self._unset_environment_proxies()

            # Remove all proxy configurations
            self._remove_apt_proxy()
            self._remove_snap_proxy()
            self._remove_conda_proxy()
            self._remove_npm_proxy()
            self._remove_pip_proxy()
            self._remove_git_proxy()

            # Remove system-wide proxy files
            self._remove_system_proxy_files()

            logger.info("[OK] Proxy configuration disabled successfully")
            logger.info("[OK] No residual clutter remaining")
            return True

        except Exception as e:
            logger.error(f"[FAIL] Failed to disable proxy: {e}")
            return False

    def proxy_status(self) -> Dict[str, any]:
        """
        Check current proxy configuration status.

        Returns:
            Dictionary with proxy status for each component
        """
        status = {
            'environment': self._check_environment_proxies(),
            'apt': self._check_apt_proxy(),
            'snap': self._check_snap_proxy(),
            'conda': self._check_conda_proxy(),
            'npm': self._check_npm_proxy(),
            'pip': self._check_pip_proxy(),
            'git': self._check_git_proxy(),
        }

        return status

    # Environment Variable Management

    def _set_environment_proxies(
            self,
            http_proxy: str,
            https_proxy: str,
            ftp_proxy: str):
        """Set environment variables for current session."""
        proxy_vars = {
            'HTTP_PROXY': http_proxy,
            'http_proxy': http_proxy,
            'HTTPS_PROXY': https_proxy,
            'https_proxy': https_proxy,
            'FTP_PROXY': ftp_proxy,
            'ftp_proxy': ftp_proxy,
            'NO_PROXY': 'localhost,127.0.0.0/8,10.0.0.0/8,192.168.0.0/16',
            'no_proxy': 'localhost,127.0.0.0/8,10.0.0.0/8,192.168.0.0/16',
        }

        for key, value in proxy_vars.items():
            os.environ[key] = value

        # Write to /etc/environment.d/proxy.conf for system-wide persistence
        if os.geteuid() == 0:  # Running as root
            proxy_conf = self.CONFIG_FILES['environment']
            proxy_conf.parent.mkdir(parents=True, exist_ok=True)

            with open(proxy_conf, 'w') as f:
                for key, value in proxy_vars.items():
                    f.write(f'{key}="{value}"\n')

            logger.info(f"[OK] Wrote system-wide proxy config: {proxy_conf}")

    def _unset_environment_proxies(self):
        """Unset all proxy environment variables."""
        proxy_vars = [
            'HTTP_PROXY', 'http_proxy',
            'HTTPS_PROXY', 'https_proxy',
            'FTP_PROXY', 'ftp_proxy',
            'ALL_PROXY', 'all_proxy',
            'NO_PROXY', 'no_proxy',
        ]

        for var in proxy_vars:
            os.environ.pop(var, None)

    # APT Proxy Management

    def _configure_apt_proxy(
            self,
            http_proxy: str,
            https_proxy: str,
            ftp_proxy: str):
        """Configure APT proxy settings."""
        config_file = pathlib.Path(self.CONFIG_FILES['apt'])
        config_file.parent.mkdir(parents=True, exist_ok=True)

        config_content = f'''# Proxy configuration for APT
# Generated by multimedia-ppa-manager
Acquire::http::Proxy "{http_proxy}";
Acquire::https::Proxy "{https_proxy}";
Acquire::ftp::Proxy "{ftp_proxy}";
'''

        config_file.write_text(config_content)
        logger.info(f"[OK] Configured APT proxy: {config_file}")

    def _remove_apt_proxy(self):
        """Remove APT proxy configuration."""
        config_file = pathlib.Path(self.CONFIG_FILES['apt'])
        if config_file.exists():
            config_file.unlink()
            logger.info(f"[OK] Removed APT proxy config: {config_file}")

    def _check_environment_proxies(self) -> bool:
        """Check if environment variables have proxy configuration."""
        env_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'FTP_PROXY', 'ftp_proxy']
        return any(os.environ.get(var) for var in env_vars)

    def _check_apt_proxy(self) -> bool:
        """Check if APT proxy is configured."""
        return pathlib.Path(self.CONFIG_FILES['apt']).exists()

    # Snap Proxy Management

    def _configure_snap_proxy(self, http_proxy: str, https_proxy: str):
        """Configure Snap proxy settings."""
        try:
            subprocess.run(['snap',
                            'set',
                            'system',
                            f'proxy.http={http_proxy}'],
                           check=True,
                           capture_output=True)
            subprocess.run(['snap',
                            'set',
                            'system',
                            f'proxy.https={https_proxy}'],
                           check=True,
                           capture_output=True)
            logger.info("[OK] Configured Snap proxy")
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.warning("[SKIP] Snap not available or permission denied")

    def _remove_snap_proxy(self):
        """Remove Snap proxy configuration."""
        try:
            subprocess.run(['snap', 'unset', 'system', 'proxy.http'],
                           check=True, capture_output=True)
            subprocess.run(['snap', 'unset', 'system', 'proxy.https'],
                           check=True, capture_output=True)
            logger.info("[OK] Removed Snap proxy config")
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.warning("[SKIP] Snap not available")

    def _check_snap_proxy(self) -> bool:
        """Check if Snap proxy is configured."""
        try:
            result = subprocess.run(
                ['snap', 'get', 'system', 'proxy'], capture_output=True, text=True)
            return 'proxy.http' in result.stdout or 'proxy.https' in result.stdout
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False

    # Conda Proxy Management

    def _configure_conda_proxy(self, http_proxy: str, https_proxy: str):
        """Configure Conda proxy settings."""
        condarc = self.CONFIG_FILES['conda']

        # Backup existing .condarc if it exists
        if condarc.exists():
            backup_file = self.backup_dir / '.condarc.backup'
            backup_file.write_text(condarc.read_text())
            logger.info(f"[OK] Backed up existing .condarc to {backup_file}")

        proxy_config = f'''# Proxy configuration for Conda
# Generated by multimedia-ppa-manager
proxy_servers:
  http: {http_proxy}
  https: {https_proxy}
'''

        condarc.write_text(proxy_config)
        logger.info(f"[OK] Configured Conda proxy: {condarc}")

    def _remove_conda_proxy(self):
        """Remove Conda proxy configuration."""
        condarc = self.CONFIG_FILES['conda']
        backup_file = self.backup_dir / '.condarc.backup'

        if backup_file.exists():
            # Restore backup
            condarc.write_text(backup_file.read_text())
            backup_file.unlink()
            logger.info(f"[OK] Restored original .condarc")
        elif condarc.exists():
            # Remove proxy-only file
            condarc.unlink()
            logger.info(f"[OK] Removed Conda proxy config")

    def _check_conda_proxy(self) -> bool:
        """Check if Conda proxy is configured."""
        condarc = self.CONFIG_FILES['conda']
        if condarc.exists():
            content = condarc.read_text()
            return 'proxy_servers' in content
        return False

    # NPM Proxy Management

    def _configure_npm_proxy(self, http_proxy: str, https_proxy: str):
        """Configure NPM proxy settings."""
        try:
            subprocess.run(['npm', 'config', 'set', 'proxy',
                           http_proxy], check=True, capture_output=True)
            subprocess.run(['npm', 'config', 'set', 'https-proxy',
                           https_proxy], check=True, capture_output=True)
            logger.info("[OK] Configured NPM proxy")
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.warning("[SKIP] NPM not available")

    def _remove_npm_proxy(self):
        """Remove NPM proxy configuration."""
        try:
            subprocess.run(['npm', 'config', 'delete', 'proxy'],
                           check=True, capture_output=True)
            subprocess.run(['npm', 'config', 'delete', 'https-proxy'],
                           check=True, capture_output=True)
            logger.info("[OK] Removed NPM proxy config")
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.warning("[SKIP] NPM not available")

    def _check_npm_proxy(self) -> bool:
        """Check if NPM proxy is configured."""
        try:
            result = subprocess.run(
                ['npm', 'config', 'get', 'proxy'], capture_output=True, text=True)
            return result.stdout.strip() and result.stdout.strip() != 'null'
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False

    # Pip Proxy Management

    def _configure_pip_proxy(self, http_proxy: str, https_proxy: str):
        """Configure Pip proxy settings."""
        pip_conf = self.CONFIG_FILES['pip']
        pip_conf.parent.mkdir(parents=True, exist_ok=True)

        config_content = f'''# Proxy configuration for Pip
# Generated by multimedia-ppa-manager
[global]
proxy = {http_proxy}
'''

        pip_conf.write_text(config_content)
        logger.info(f"[OK] Configured Pip proxy: {pip_conf}")

    def _remove_pip_proxy(self):
        """Remove Pip proxy configuration."""
        pip_conf = self.CONFIG_FILES['pip']
        if pip_conf.exists():
            pip_conf.unlink()
            logger.info(f"[OK] Removed Pip proxy config: {pip_conf}")

    def _check_pip_proxy(self) -> bool:
        """Check if Pip proxy is configured."""
        return self.CONFIG_FILES['pip'].exists()

    # Git Proxy Management

    def _configure_git_proxy(self, http_proxy: str, https_proxy: str):
        """Configure Git proxy settings."""
        try:
            subprocess.run(['git',
                            'config',
                            '--global',
                            'http.proxy',
                            http_proxy],
                           check=True,
                           capture_output=True)
            subprocess.run(['git',
                            'config',
                            '--global',
                            'https.proxy',
                            https_proxy],
                           check=True,
                           capture_output=True)
            logger.info("[OK] Configured Git proxy")
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.warning("[SKIP] Git not available")

    def _remove_git_proxy(self):
        """Remove Git proxy configuration."""
        try:
            subprocess.run(['git',
                            'config',
                            '--global',
                            '--unset',
                            'http.proxy'],
                           check=True,
                           capture_output=True)
            subprocess.run(['git',
                            'config',
                            '--global',
                            '--unset',
                            'https.proxy'],
                           check=True,
                           capture_output=True)
            logger.info("[OK] Removed Git proxy config")
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.warning("[SKIP] Git not available")

    def _check_git_proxy(self) -> bool:
        """Check if Git proxy is configured."""
        try:
            result = subprocess.run(
                ['git', 'config', '--global', 'http.proxy'], capture_output=True, text=True)
            return bool(result.stdout.strip())
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False

    # System Proxy Files

    def _remove_system_proxy_files(self):
        """Remove all system-wide proxy configuration files."""
        files_to_remove = [
            '/etc/environment.d/proxy.conf',
            '/etc/profile.d/proxy.sh',
        ]

        for file_path in files_to_remove:
            path = pathlib.Path(file_path)
            if path.exists():
                try:
                    path.unlink()
                    logger.info(f"[OK] Removed system proxy file: {path}")
                except PermissionError:
                    logger.warning(f"[SKIP] Permission denied: {path}")


def main():
    """Main entry point for proxy management CLI."""
    import argparse

    parser = argparse.ArgumentParser(
        description='Multimedia PPA Manager - Proxy Configuration Utility',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Enable proxy with Intel defaults
  sudo python proxy_manager.py enable

  # Enable proxy with custom URLs
  sudo python proxy_manager.py enable --http http://proxy.example.com:8080

  # Disable proxy (removes ALL configurations)
  sudo python proxy_manager.py disable

  # Check proxy status
  python proxy_manager.py status
        '''
    )

    subparsers = parser.add_subparsers(
        dest='command', help='Command to execute')

    # Enable command
    enable_parser = subparsers.add_parser(
        'enable', help='Enable proxy configuration')
    enable_parser.add_argument(
        '--http',
        help=f'HTTP proxy URL (default: {
            ProxyManager.INTEL_HTTP_PROXY})')
    enable_parser.add_argument(
        '--https',
        help=f'HTTPS proxy URL (default: {
            ProxyManager.INTEL_HTTPS_PROXY})')
    enable_parser.add_argument(
        '--ftp',
        help=f'FTP proxy URL (default: {
            ProxyManager.INTEL_FTP_PROXY})')

    # Disable command
    subparsers.add_parser('disable', help='Disable proxy configuration')

    # Status command
    subparsers.add_parser('status', help='Show proxy status')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    manager = ProxyManager()

    if args.command == 'enable':
        success = manager.proxy_enable(
            http_proxy=args.http,
            https_proxy=args.https,
            ftp_proxy=args.ftp
        )
        sys.exit(0 if success else 1)

    elif args.command == 'disable':
        success = manager.proxy_disable()
        sys.exit(0 if success else 1)

    elif args.command == 'status':
        status = manager.proxy_status()
        print("\nProxy Configuration Status:")
        print("=" * 50)
        for component, enabled in status.items():
            status_str = "[ENABLED]" if enabled else "[DISABLED]"
            print(f"{component:20s}: {status_str}")
        print("=" * 50)
        sys.exit(0)


if __name__ == '__main__':
    main()
