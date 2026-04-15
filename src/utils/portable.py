#!/usr/bin/env python3
"""
Cross-Platform Utilities
Platform detection, path handling, and signal management
"""

import os
import sys
import signal
import platform
import tempfile
import logging
from pathlib import Path
from typing import Dict, Any, Optional, List
import subprocess
import shutil
import threading
import atexit

logger = logging.getLogger(__name__)


class PlatformInfo:
    """Platform information and detection"""

    def __init__(self):
    self.system = platform.system().lower()
    self.release = platform.release()
    self.machine = platform.machine()
    self.python_version = platform.python_version()
    self.is_windows = self.system == "windows"
    self.is_linux = self.system == "linux"
    self.is_macos = self.system == "darwin"
    self.is_wsl = self._detect_wsl()
    self.is_admin = self._check_admin_privileges()

    def _detect_wsl(self) -> bool:
    """Detect if running in Windows Subsystem for Linux"""
    if not self.is_linux:
    return False

    try:
    with open('/proc/version', 'r') as f:
    return 'microsoft' in f.read().lower()
    except BaseException:
    return False

    def _check_admin_privileges(self) -> bool:
    """Check if running with administrator/root privileges"""
    if self.is_windows:
    try:
    import ctypes
    return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except BaseException:
    return False
    else:
    return os.geteuid() == 0

    def get_info_dict(self) -> Dict[str, Any]:
    """Get platform information as dictionary"""
    return {
        "system": self.system,
        "release": self.release,
        "machine": self.machine,
        "python_version": self.python_version,
        "is_windows": self.is_windows,
        "is_linux": self.is_linux,
        "is_macos": self.is_macos,
        "is_wsl": self.is_wsl,
        "is_admin": self.is_admin
    }


class CrossPlatformPaths:
    """Cross-platform path management"""

    def __init__(self, platform_info: PlatformInfo):
    self.platform = platform_info

    def get_user_home(self) -> Path:
    """Get user home directory"""
    return Path.home()

    def get_app_data_dir(self, app_name: str) -> Path:
    """Get application data directory"""
    if self.platform.is_windows:
    base = Path(os.environ.get('APPDATA', Path.home() / 'AppData' / 'Roaming'))
    elif self.platform.is_macos:
    base = Path.home() / 'Library' / 'Application Support'
    else:  # Linux and others
    base = Path(
        os.environ.get(
            'XDG_DATA_HOME',
            Path.home() /
            '.local' /
            'share'))

    app_dir = base / app_name
    app_dir.mkdir(parents=True, exist_ok=True)
    return app_dir

    def get_config_dir(self, app_name: str) -> Path:
    """Get configuration directory"""
    if self.platform.is_windows:
    base = Path(os.environ.get('APPDATA', Path.home() / 'AppData' / 'Roaming'))
    elif self.platform.is_macos:
    base = Path.home() / 'Library' / 'Preferences'
    else:  # Linux and others
    base = Path(os.environ.get('XDG_CONFIG_HOME', Path.home() / '.config'))

    config_dir = base / app_name
    config_dir.mkdir(parents=True, exist_ok=True)
    return config_dir

    def get_cache_dir(self, app_name: str) -> Path:
    """Get cache directory"""
    if self.platform.is_windows:
    base = Path(
        os.environ.get(
            'LOCALAPPDATA',
            Path.home() /
            'AppData' /
            'Local'))
    elif self.platform.is_macos:
    base = Path.home() / 'Library' / 'Caches'
    else:  # Linux and others
    base = Path(os.environ.get('XDG_CACHE_HOME', Path.home() / '.cache'))

    cache_dir = base / app_name
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir

    def get_temp_dir(self, app_name: str = None) -> Path:
    """Get temporary directory"""
    if app_name:
    temp_dir = Path(tempfile.gettempdir()) / app_name
    temp_dir.mkdir(parents=True, exist_ok=True)
    return temp_dir
    return Path(tempfile.gettempdir())

    def get_logs_dir(self, app_name: str) -> Path:
    """Get logs directory"""
    if self.platform.is_windows:
    base = Path(
        os.environ.get(
            'LOCALAPPDATA',
            Path.home() /
            'AppData' /
            'Local'))
    logs_dir = base / app_name / 'logs'
    elif self.platform.is_macos:
    logs_dir = Path.home() / 'Library' / 'Logs' / app_name
    else:  # Linux and others
    logs_dir = Path.home() / '.local' / 'share' / app_name / 'logs'

    logs_dir.mkdir(parents=True, exist_ok=True)
    return logs_dir


class SignalHandler:
    """Cross-platform signal handling for graceful shutdown"""

    def __init__(self):
    self.shutdown_event = threading.Event()
    self.cleanup_functions = []
    self._setup_signal_handlers()
    atexit.register(self._cleanup_on_exit)

    def _setup_signal_handlers(self):
    """Setup signal handlers for graceful shutdown"""
    try:
        # Handle SIGINT (Ctrl+C)
    signal.signal(signal.SIGINT, self._signal_handler)

    # Handle SIGTERM (termination request)
    signal.signal(signal.SIGTERM, self._signal_handler)

    # Windows-specific signals
    if hasattr(signal, 'SIGBREAK'):
    signal.signal(signal.SIGBREAK, self._signal_handler)

    logger.info("Signal handlers registered successfully")

    except Exception as e:
    logger.warning(f"Failed to register some signal handlers: {e}")

    def _signal_handler(self, signum, frame):
    """Handle shutdown signals"""
    signal_name = signal.Signals(signum).name if hasattr(
        signal, 'Signals') else str(signum)
    logger.info(
        f"Received signal {signal_name}, initiating graceful shutdown...")

    self.shutdown_event.set()
    self._run_cleanup_functions()

    def register_cleanup_function(self, func, *args, **kwargs):
    """Register a function to be called during cleanup"""
    self.cleanup_functions.append((func, args, kwargs))

    def _run_cleanup_functions(self):
    """Run all registered cleanup functions"""
    for func, args, kwargs in self.cleanup_functions:
    try:
    func(*args, **kwargs)
    except Exception as e:
    logger.error(f"Error during cleanup: {e}")

    def _cleanup_on_exit(self):
    """Cleanup function called on normal exit"""
    if not self.shutdown_event.is_set():
    self._run_cleanup_functions()

    def is_shutdown_requested(self) -> bool:
    """Check if shutdown has been requested"""
    return self.shutdown_event.is_set()

    def wait_for_shutdown(self, timeout: Optional[float] = None) -> bool:
    """Wait for shutdown signal"""
    return self.shutdown_event.wait(timeout)


class ProcessManager:
    """Cross-platform process management"""

    @staticmethod
    def run_command(cmd: List[str],
                    timeout: int = 30,
                    capture_output: bool = True,
                    shell: bool = False,
                    cwd: Optional[Path] = None,
                    env: Optional[Dict[str,
                                       str]] = None) -> subprocess.CompletedProcess:
    """Run command with cross-platform compatibility"""
    try:
        # Prepare environment
    if env is None:
    env = os.environ.copy()

    # Windows-specific handling
    if platform.system().lower() == "windows" and not shell:
        # Ensure Windows system paths are in PATH
    if env is None:
    env = os.environ.copy()

    # Add common Windows paths if missing
    windows_paths = [
        r"C:\Windows\System32",
        r"C:\Windows",
        r"C:\Windows\System32\WindowsPowerShell\v1.0"
    ]
    current_path = env.get('PATH', '')
    for win_path in windows_paths:
    if win_path not in current_path:
    env['PATH'] = f"{win_path};{current_path}"
    current_path = env['PATH']

    # Try command with enhanced PATH (no shell=True)
    result = subprocess.run(
        cmd,
        capture_output=capture_output,
        text=True,
        timeout=timeout,
        cwd=cwd,
        env=env,
        check=False
    )
    else:
    result = subprocess.run(
        cmd,
        capture_output=capture_output,
        text=True,
        timeout=timeout,
        shell=shell,
        cwd=cwd,
        env=env,
        check=False
    )

    return result

    except subprocess.TimeoutExpired as e:
    logger.error(f"Command timed out after {timeout}s: {' '.join(cmd)}")
    raise
    except Exception as e:
    logger.error(f"Command failed: {' '.join(cmd)}, Error: {e}")
    raise

    @staticmethod
    def check_command_exists(command: str) -> bool:
    """Check if command exists in PATH"""
    return shutil.which(command) is not None

    @staticmethod
    def run_command_safely(cmd: List[str],
                           timeout: int = 30,
                           cwd: Optional[Path] = None) -> Dict[str, Any]:
    """Run command safely and return result dictionary"""
    try:
    result = ProcessManager.run_command(cmd, timeout=timeout, cwd=cwd)
    return {
        'success': result.returncode == 0,
        'output': result.stdout or '',
        'error': result.stderr or '',
        'returncode': result.returncode
    }
    except subprocess.TimeoutExpired:
    return {
        'success': False,
        'output': '',
        'error': f'Command timed out after {timeout}s',
        'returncode': -1
    }
    except Exception as e:
    return {
        'success': False,
        'output': '',
        'error': str(e),
        'returncode': -1
    }

    @staticmethod
    def get_process_info() -> Dict[str, Any]:
    """Get current process information"""
    try:
    import psutil
    process = psutil.Process()
    return {
        "pid": process.pid,
        "memory_mb": round(process.memory_info().rss / 1024 / 1024, 2),
        "cpu_percent": process.cpu_percent(),
        "create_time": process.create_time(),
        "num_threads": process.num_threads()
    }
    except ImportError:
    return {
        "pid": os.getpid(),
        "memory_mb": "unknown",
        "cpu_percent": "unknown",
        "create_time": "unknown",
        "num_threads": "unknown"
    }


class FileSystemUtils:
    """Cross-platform file system utilities"""

    @staticmethod
    def safe_path_join(*parts) -> Path:
    """Safely join path parts across platforms"""
    return Path(*parts)

    @staticmethod
    def ensure_directory(directory: Path, mode: int = 0o755) -> Path:
    """Ensure directory exists with proper permissions"""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True, mode=mode)
    return directory

    @staticmethod
    def safe_remove(path: Path) -> bool:
    """Safely remove file or directory"""
    try:
    path = Path(path)
    if path.is_file():
    path.unlink()
    elif path.is_dir():
    shutil.rmtree(path)
    return True
    except Exception as e:
    logger.error(f"Failed to remove {path}: {e}")
    return False

    @staticmethod
    def copy_with_progress(
            src: Path,
            dst: Path,
            progress_callback=None) -> bool:
    """Copy file with optional progress callback"""
    try:
    src, dst = Path(src), Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)

    if progress_callback:
        # Implement progress tracking for large files
    src_size = src.stat().st_size
    copied = 0

    with open(src, 'rb') as fsrc, open(dst, 'wb') as fdst:
    while True:
    chunk = fsrc.read(64 * 1024)  # 64KB chunks
    if not chunk:
    break
    fdst.write(chunk)
    copied += len(chunk)
    progress_callback(copied, src_size)
    else:
    shutil.copy2(src, dst)

    return True
    except Exception as e:
    logger.error(f"Failed to copy {src} to {dst}: {e}")
    return False


# Global instances
platform_info = PlatformInfo()
signal_handler = SignalHandler()
cross_platform_paths = CrossPlatformPaths(platform_info)


def get_platform_info() -> PlatformInfo:
    """Get platform information"""
    return platform_info


def get_signal_handler() -> SignalHandler:
    """Get signal handler"""
    return signal_handler


def get_paths() -> CrossPlatformPaths:
    """Get cross-platform paths helper"""
    return cross_platform_paths


if __name__ == "__main__":
    # Test platform utilities
    print("Platform Information:")
    print(platform_info.get_info_dict())

    print("\nPaths:")
    print(f"Home: {cross_platform_paths.get_user_home()}")
    print(f"App Data: {cross_platform_paths.get_app_data_dir('test-app')}")
    print(f"Config: {cross_platform_paths.get_config_dir('test-app')}")
    print(f"Cache: {cross_platform_paths.get_cache_dir('test-app')}")
    print(f"Logs: {cross_platform_paths.get_logs_dir('test-app')}")

    print("\nProcess Info:")
    print(ProcessManager.get_process_info())
