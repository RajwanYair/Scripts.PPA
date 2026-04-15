#!/usr/bin/env python3
"""
Intel Network Detection & Proxy Auto-Configuration
Automatically detects if running inside Intel corporate network
and configures proxies accordingly.
"""

import os
import socket
import subprocess
import sys
from typing import Dict, Tuple

# Intel Corporate Proxy Settings
INTEL_PROXY_HTTP = "http://proxy-dmz.intel.com:911"
INTEL_PROXY_HTTPS = "http://proxy-dmz.intel.com:912"
INTEL_PROXY_FTP = "ftp://proxy-dmz.intel.com:21"
INTEL_NO_PROXY = "localhost,127.0.0.1,.intel.com"


def check_intel_network() -> Tuple[bool, str]:
    """
    Detect if running inside Intel corporate network.
    
    Returns:
        Tuple[bool, str]: (is_intel_network, detection_method)
    """
    # Method 1: Check hostname for Intel domain
    try:
        hostname = socket.gethostname()
        fqdn = socket.getfqdn()
        if '.intel.com' in fqdn.lower() or '.intel.com' in hostname.lower():
            return True, f"hostname ({hostname})"
    except Exception:
        pass
    
    # Method 2: Check if Intel proxy is reachable
    try:
        result = subprocess.run(
            ['ping', '-c', '1', '-W', '2', 'proxy-dmz.intel.com'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=3
        )
        if result.returncode == 0:
            return True, "proxy-dmz.intel.com reachable"
    except Exception:
        pass
    
    # Method 3: Check environment variables
    env_vars = ['INTEL_LICENSE_FILE', 'INTEL_MKL_HOME', 'INTEL_COMPILER_HOME']
    for var in env_vars:
        if os.environ.get(var):
            return True, f"environment variable ({var})"
    
    # Method 4: Check for Intel-specific paths
    intel_paths = [
        '/opt/intel',
        '/usr/local/intel',
        'C:\\Program Files (x86)\\Intel',
        'C:\\Program Files\\Intel'
    ]
    for path in intel_paths:
        if os.path.exists(path):
            return True, f"Intel software detected ({path})"
    
    # Method 5: Check DNS resolution for Intel domains
    try:
        socket.gethostbyname('intel.com')
        # If we can resolve intel.com but not external sites, might be Intel network
        try:
            socket.gethostbyname('proxy-dmz.intel.com')
            return True, "Intel DNS resolution successful"
        except Exception:
            pass
    except Exception:
        pass
    
    return False, "external network"


def get_proxy_config(force_intel: bool = False, force_external: bool = False) -> Dict[str, str]:
    """
    Get proxy configuration based on network detection.
    
    Args:
        force_intel: Force Intel proxy configuration
        force_external: Force no proxy configuration
    
    Returns:
        Dict with proxy settings
    """
    if force_external:
        return {
            'http_proxy': '',
            'https_proxy': '',
            'ftp_proxy': '',
            'no_proxy': '',
            'network': 'external (forced)'
        }
    
    is_intel, method = check_intel_network()
    
    if force_intel or is_intel:
        return {
            'http_proxy': INTEL_PROXY_HTTP,
            'https_proxy': INTEL_PROXY_HTTPS,
            'ftp_proxy': INTEL_PROXY_FTP,
            'no_proxy': INTEL_NO_PROXY,
            'network': f'intel ({method})'
        }
    else:
        return {
            'http_proxy': '',
            'https_proxy': '',
            'ftp_proxy': '',
            'no_proxy': 'localhost,127.0.0.1',
            'network': f'external ({method})'
        }


def apply_proxy_to_environment(proxy_config: Dict[str, str]) -> None:
    """Apply proxy configuration to current environment."""
    for key in ['http_proxy', 'https_proxy', 'ftp_proxy', 'no_proxy']:
        value = proxy_config.get(key, '')
        if value:
            os.environ[key] = value
            os.environ[key.upper()] = value
        else:
            # Remove proxy vars if empty
            os.environ.pop(key, None)
            os.environ.pop(key.upper(), None)


def print_proxy_status(proxy_config: Dict[str, str]) -> None:
    """Print current proxy configuration."""
    network = proxy_config.get('network', 'unknown')
    
    print("╔════════════════════════════════════════════════════════════╗")
    print("║          NETWORK & PROXY AUTO-DETECTION                   ║")
    print("╚════════════════════════════════════════════════════════════╝")
    print(f"\n🌐 Network: {network}")
    
    if proxy_config.get('http_proxy'):
        print("\n✅ PROXY ENABLED (Intel Corporate Network)")
        print(f"   HTTP:  {proxy_config['http_proxy']}")
        print(f"   HTTPS: {proxy_config['https_proxy']}")
        print(f"   FTP:   {proxy_config['ftp_proxy']}")
        print(f"   NO_PROXY: {proxy_config['no_proxy']}")
    else:
        print("\n🌍 NO PROXY (External Network)")
        print("   Direct internet connection")
    
    print()


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Intel Network Detection & Proxy Auto-Configuration'
    )
    parser.add_argument(
        '--force-intel',
        action='store_true',
        help='Force Intel proxy configuration'
    )
    parser.add_argument(
        '--force-external',
        action='store_true',
        help='Force external (no proxy) configuration'
    )
    parser.add_argument(
        '--export',
        action='store_true',
        help='Export as shell commands for eval'
    )
    parser.add_argument(
        '--quiet',
        action='store_true',
        help='Suppress output, only set environment'
    )
    
    args = parser.parse_args()
    
    # Get proxy configuration
    proxy_config = get_proxy_config(
        force_intel=args.force_intel,
        force_external=args.force_external
    )
    
    # Apply to environment
    apply_proxy_to_environment(proxy_config)
    
    # Print status
    if not args.quiet:
        print_proxy_status(proxy_config)
    
    # Export for shell eval
    if args.export:
        print("\n# Add to your shell with: eval $(python3 detect_intel_network.py --export)")
        for key in ['http_proxy', 'https_proxy', 'ftp_proxy', 'no_proxy']:
            value = proxy_config.get(key, '')
            if value:
                print(f"export {key}='{value}'")
                print(f"export {key.upper()}='{value}'")
            else:
                print(f"unset {key} {key.upper()}")
    
    return 0 if proxy_config.get('http_proxy') else 1


if __name__ == '__main__':
    sys.exit(main())
