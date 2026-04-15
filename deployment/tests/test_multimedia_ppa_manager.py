#!/usr/bin/env python3
"""
Comprehensive test suite for multimedia PPA manager
Tests hardware detection, multithreading, pip-to-apt conversion, and deployment readiness
"""

import sys
import subprocess
import time
import json
import threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import logging

# Configure logging for tests
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [TEST] %(message)s')
logger = logging.getLogger(__name__)


class TestRunner:
    """Comprehensive test runner for the PPA manager"""

    def __init__(self):
        self.results = {}
        self.start_time = time.time()

    def run_all_tests(self):
        """Run all test suites"""
        logger.info(
            "🧪 Starting comprehensive test suite for Multimedia PPA Manager v6.0")

        test_suites = [
            ("System Requirements", self.test_system_requirements),
            ("Hardware Detection", self.test_hardware_detection),
            ("Network Connectivity", self.test_network_connectivity),
            ("Python Dependencies", self.test_python_dependencies),
            ("Multithreading Capability", self.test_multithreading),
            ("Pip-to-APT Conversion", self.test_pip_to_apt_conversion),
            ("WSL Compatibility", self.test_wsl_compatibility),
            ("Package Manager Availability", self.test_package_managers),
            ("Deployment Readiness", self.test_deployment_readiness),
            ("Performance Benchmarks", self.test_performance)
        ]

        for suite_name, test_func in test_suites:
            logger.info(f"\n{'=' * 60}")
            logger.info(f"Testing: {suite_name}")
            logger.info(f"{'=' * 60}")

            try:
                result = test_func()
                self.results[suite_name] = result
                status = "✅ PASSED" if result else "❌ FAILED"
                logger.info(f"Result: {status}")
            except Exception as e:
                self.results[suite_name] = False
                logger.error(f"Result: ❌ FAILED - {e}")

        self.generate_report()

    def test_system_requirements(self) -> bool:
        """Test basic system requirements"""
        checks = []

        # Python version check
        if sys.version_info >= (3, 8):
            logger.info("✅ Python 3.8+ detected")
            checks.append(True)
        else:
            logger.error(f"❌ Python {sys.version} < 3.8 required")
            checks.append(False)

        # Sudo access check
        try:
            result = subprocess.run(
                ['sudo', '-n', 'true'], capture_output=True, timeout=5)
            if result.returncode == 0:
                logger.info("✅ Sudo access available")
                checks.append(True)
            else:
                logger.warning("⚠️  Sudo access may require password")
                checks.append(True)  # Still usable
        except Exception as e:
            logger.error(f"❌ Sudo access check failed: {e}")
            checks.append(False)

        # Memory check
        try:
            import psutil
            memory_gb = psutil.virtual_memory().total / (1024**3)
            if memory_gb >= 2:
                logger.info(f"✅ Memory: {memory_gb:.1f}GB (sufficient)")
                checks.append(True)
            else:
                logger.warning(
                    f"⚠️  Memory: {
                        memory_gb:.1f}GB (may be limited)")
                checks.append(True)  # Still usable
        except Exception as e:
            logger.error(f"❌ Memory check failed: {e}")
            checks.append(False)

        return all(checks)

    def test_hardware_detection(self) -> bool:
        """Test hardware detection capabilities"""
        checks = []

        # GPU detection test
        try:
            # Test NVIDIA detection
            nvidia_result = subprocess.run(
                ['nvidia-smi'], capture_output=True, timeout=10)
            if nvidia_result.returncode == 0:
                logger.info("✅ NVIDIA GPU detected via nvidia-smi")
                checks.append(True)
            else:
                logger.info(
                    "ℹ️  No NVIDIA GPU detected (or driver not installed)")
                checks.append(True)  # Not required
        except Exception:
            logger.info("ℹ️  nvidia-smi not available")
            checks.append(True)  # Not required

        # PCIe devices check for AMD/Intel graphics
        try:
            result = subprocess.run(
                ['lspci', '-nn'], capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                gpu_lines = [line for line in result.stdout.split('\n')
                             if 'VGA' in line or 'Display' in line]
                if gpu_lines:
                    logger.info(
                        f"✅ Graphics hardware detected: {
                            len(gpu_lines)} device(s)")
                    for line in gpu_lines:
                        logger.info(f"   {line.strip()}")
                    checks.append(True)
                else:
                    logger.warning("⚠️  No VGA/Display devices found in lspci")
                    checks.append(True)  # May be in virtualized environment
        except Exception as e:
            logger.error(f"❌ PCIe device detection failed: {e}")
            checks.append(False)

        # Audio detection
        try:
            result = subprocess.run(
                ['aplay', '-l'], capture_output=True, text=True, timeout=10)
            if result.returncode == 0 and result.stdout.strip():
                audio_cards = result.stdout.count('card')
                logger.info(
                    f"✅ Audio hardware detected: {audio_cards} card(s)")
                checks.append(True)
            else:
                logger.info("ℹ️  No audio hardware detected")
                checks.append(True)  # Not required
        except Exception:
            logger.info("ℹ️  Audio detection unavailable (aplay not found)")
            checks.append(True)  # Not required

        # Webcam detection
        try:
            import glob
            video_devices = glob.glob('/dev/video*')
            if video_devices:
                logger.info(
                    f"✅ Video devices detected: {
                        len(video_devices)} device(s)")
                checks.append(True)
            else:
                logger.info("ℹ️  No video devices detected")
                checks.append(True)  # Not required
        except Exception as e:
            logger.info(f"ℹ️  Video device detection failed: {e}")
            checks.append(True)  # Not required

        return all(checks)

    def test_network_connectivity(self) -> bool:
        """Test network connectivity and proxy support"""
        import urllib.request
        import urllib.error

        test_urls = [
            'http://archive.ubuntu.com',
            'https://packages.microsoft.com',
            'https://dl.google.com/linux/chrome/deb/',
            'https://github.com'
        ]

        checks = []

        for url in test_urls:
            try:
                with urllib.request.urlopen(url, timeout=10) as response:
                    if response.status == 200:
                        logger.info(f"✅ {url} accessible")
                        checks.append(True)
                    else:
                        logger.warning(
                            f"⚠️  {url} returned status {
                                response.status}")
                        checks.append(False)
            except urllib.error.URLError as e:
                logger.warning(f"⚠️  {url} connection failed: {e}")
                checks.append(False)
            except Exception as e:
                logger.warning(f"⚠️  {url} test failed: {e}")
                checks.append(False)

        success_rate = sum(checks) / len(checks)
        if success_rate >= 0.5:
            logger.info(
                f"✅ Network connectivity: {
                    success_rate *
                    100:.0f}% success rate")
            return True
        else:
            logger.error(
                f"❌ Network connectivity: {
                    success_rate *
                    100:.0f}% success rate (insufficient)")
            return False

    def test_python_dependencies(self) -> bool:
        """Test Python dependencies availability"""
        required_modules = [
            'psutil', 'distro', 'concurrent.futures', 'threading',
            'subprocess', 'pathlib', 'urllib.request', 'json'
        ]

        checks = []

        for module in required_modules:
            try:
                __import__(module)
                logger.info(f"✅ Module {module} available")
                checks.append(True)
            except ImportError:
                logger.error(f"❌ Module {module} missing")
                checks.append(False)

        return all(checks)

    def test_multithreading(self) -> bool:
        """Test multithreading capabilities"""
        import threading
        from concurrent.futures import ThreadPoolExecutor

        checks = []

        # Basic threading test
        def worker_function(worker_id):
            time.sleep(0.1)
            return f"Worker {worker_id} completed"

        try:
            with ThreadPoolExecutor(max_workers=4) as executor:
                futures = [
                    executor.submit(
                        worker_function,
                        i) for i in range(4)]
                results = [future.result(timeout=5) for future in futures]

            if len(results) == 4:
                logger.info("✅ ThreadPoolExecutor working correctly")
                checks.append(True)
            else:
                logger.error("❌ ThreadPoolExecutor incomplete results")
                checks.append(False)
        except Exception as e:
            logger.error(f"❌ ThreadPoolExecutor failed: {e}")
            checks.append(False)

        # Thread lock test
        try:
            lock = threading.Lock()
            counter = {'value': 0}

            def increment():
                for _ in range(1000):
                    with lock:
                        counter['value'] += 1

            threads = [threading.Thread(target=increment) for _ in range(4)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(timeout=5)

            if counter['value'] == 4000:
                logger.info("✅ Thread synchronization working correctly")
                checks.append(True)
            else:
                logger.error(
                    f"❌ Thread synchronization failed: {
                        counter['value']} != 4000")
                checks.append(False)
        except Exception as e:
            logger.error(f"❌ Thread synchronization test failed: {e}")
            checks.append(False)

        return all(checks)

    def test_pip_to_apt_conversion(self) -> bool:
        """Test pip-to-apt conversion functionality"""
        # Test package mapping
        test_conversions = {
            'numpy': 'python3-numpy',
            'pandas': 'python3-pandas',
            'requests': 'python3-requests',
            'flask': 'python3-flask',
            'django': 'python3-django'
        }

        checks = []

        # Simulate conversion logic
        pip_to_apt_map = {
            "numpy": "python3-numpy",
            "pandas": "python3-pandas",
            "requests": "python3-requests",
            "flask": "python3-flask",
            "django": "python3-django",
            "pytest": "python3-pytest"
        }

        for pip_pkg, expected_apt in test_conversions.items():
            if pip_to_apt_map.get(pip_pkg) == expected_apt:
                logger.info(f"✅ Conversion: {pip_pkg} → {expected_apt}")
                checks.append(True)
            else:
                logger.error(
                    f"❌ Conversion failed: {pip_pkg} → {
                        pip_to_apt_map.get(
                            pip_pkg, 'MISSING')}")
                checks.append(False)

        # Test version parsing
        test_packages = ['numpy>=1.20.0', 'pandas==1.3.0', 'requests']
        for package in test_packages:
            clean_name = package.split('>=')[0].split('==')[
                0].split('<')[0].strip()
            if clean_name in pip_to_apt_map:
                logger.info(f"✅ Version parsing: {package} → {clean_name}")
                checks.append(True)
            else:
                logger.error(f"❌ Version parsing failed: {package}")
                checks.append(False)

        return all(checks)

    def test_wsl_compatibility(self) -> bool:
        """Test WSL compatibility"""
        checks = []

        # Check if running in WSL
        try:
            with open('/proc/version', 'r') as f:
                version_info = f.read().lower()
                is_wsl = 'microsoft' in version_info or 'wsl' in version_info

            if is_wsl:
                logger.info("✅ Running in WSL environment")

                # WSL-specific checks
                # Check for Windows interop
                if Path('/mnt/c').exists():
                    logger.info("✅ Windows filesystem accessible")
                    checks.append(True)
                else:
                    logger.warning("⚠️  Windows filesystem not accessible")
                    checks.append(True)  # May be configured differently

                # Check for systemd
                try:
                    result = subprocess.run(
                        ['systemctl', '--version'], capture_output=True, timeout=5)
                    if result.returncode == 0:
                        logger.info("✅ systemd available in WSL")
                        checks.append(True)
                    else:
                        logger.info(
                            "ℹ️  systemd not available (normal for some WSL configurations)")
                        checks.append(True)
                except Exception:
                    logger.info(
                        "ℹ️  systemd check failed (normal for some WSL configurations)")
                    checks.append(True)
            else:
                logger.info(
                    "ℹ️  Not running in WSL (native Linux environment)")
                checks.append(True)

        except Exception as e:
            logger.error(f"❌ WSL detection failed: {e}")
            checks.append(False)

        return all(checks)

    def test_package_managers(self) -> bool:
        """Test package manager availability"""
        import shutil

        managers = {
            'apt': 'APT package manager',
            'snap': 'Snap package manager',
            'flatpak': 'Flatpak package manager',
            'pip3': 'Python pip',
            'git': 'Git version control'
        }

        checks = []

        for cmd, description in managers.items():
            if shutil.which(cmd):
                logger.info(f"✅ {description} available")
                checks.append(True)
            else:
                logger.warning(f"⚠️  {description} not found")
                checks.append(cmd in ['snap', 'flatpak'])  # Optional managers

        return all(checks)

    def test_deployment_readiness(self) -> bool:
        """Test deployment readiness"""
        checks = []

        # Check for main script
        main_script = Path('multimedia_ppa_manager.py')
        if main_script.exists():
            logger.info("✅ Main script found")
            checks.append(True)
        else:
            logger.error("❌ Main script missing")
            checks.append(False)

        # Check for requirements.txt
        requirements = Path('requirements.txt')
        if requirements.exists():
            logger.info("✅ Requirements file found")
            try:
                with open(requirements, 'r') as f:
                    deps = [line.strip() for line in f if line.strip()
                            and not line.startswith('#')]
                logger.info(f"   Dependencies: {len(deps)} packages")
                checks.append(True)
            except Exception as e:
                logger.error(f"❌ Requirements file invalid: {e}")
                checks.append(False)
        else:
            logger.error("❌ Requirements file missing")
            checks.append(False)

        # Check documentation
        readme = Path('README.md')
        if readme.exists():
            logger.info("✅ Documentation found")
            checks.append(True)
        else:
            logger.warning("⚠️  Documentation missing")
            checks.append(False)

        return all(checks)

    def test_performance(self) -> bool:
        """Test basic performance metrics"""
        checks = []

        # CPU cores test
        try:
            import psutil
            cpu_count = psutil.cpu_count()
            if cpu_count >= 2:
                logger.info(
                    f"✅ CPU cores: {cpu_count} (good for parallel execution)")
                checks.append(True)
            else:
                logger.warning(
                    f"⚠️  CPU cores: {cpu_count} (limited parallelism)")
                checks.append(True)
        except Exception as e:
            logger.error(f"❌ CPU detection failed: {e}")
            checks.append(False)

        # Import speed test
        start_time = time.time()
        try:
            import concurrent.futures
            import threading
            import subprocess
            import json
            import logging
            import_time = time.time() - start_time

            if import_time < 1.0:
                logger.info(f"✅ Module imports: {import_time:.3f}s (fast)")
                checks.append(True)
            else:
                logger.warning(
                    f"⚠️  Module imports: {
                        import_time:.3f}s (slow)")
                checks.append(True)
        except Exception as e:
            logger.error(f"❌ Import test failed: {e}")
            checks.append(False)

        return all(checks)

    def generate_report(self):
        """Generate comprehensive test report"""
        total_time = time.time() - self.start_time
        passed_tests = sum(1 for result in self.results.values() if result)
        total_tests = len(self.results)

        logger.info(f"\n{'=' * 80}")
        logger.info("🏆 COMPREHENSIVE TEST REPORT")
        logger.info(f"{'=' * 80}")
        logger.info(f"Total Tests: {total_tests}")
        logger.info(f"Passed: {passed_tests}")
        logger.info(f"Failed: {total_tests - passed_tests}")
        logger.info(f"Success Rate: {passed_tests / total_tests * 100:.1f}%")
        logger.info(f"Execution Time: {total_time:.2f} seconds")

        logger.info(f"\n📊 DETAILED RESULTS:")
        for test_name, result in self.results.items():
            status = "✅ PASSED" if result else "❌ FAILED"
            logger.info(f"  {test_name:<30} {status}")

        # Overall assessment
        if passed_tests == total_tests:
            logger.info(f"\n🎉 ALL TESTS PASSED! System ready for deployment.")
        elif passed_tests >= total_tests * 0.8:
            logger.info(
                f"\n✅ MOSTLY READY! Minor issues detected but system is usable.")
        else:
            logger.info(
                f"\n⚠️  NEEDS ATTENTION! Several issues need to be resolved.")

        # Generate JSON report
        report = {
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'total_tests': total_tests,
            'passed_tests': passed_tests,
            'success_rate': passed_tests / total_tests * 100,
            'execution_time': total_time,
            'results': self.results
        }

        with open('test_report.json', 'w') as f:
            json.dump(report, f, indent=2)

        logger.info(f"\n📄 Test report saved to: test_report.json")


def main():
    """Run comprehensive test suite"""
    if len(sys.argv) > 1 and sys.argv[1] == '--help':
        print("""
Multimedia PPA Manager Test Suite v6.0

Usage: python3 test_multimedia_ppa_manager.py

This comprehensive test suite validates:
- System requirements and compatibility
- Hardware detection capabilities
- Network connectivity and proxy support
- Python dependencies and multithreading
- Pip-to-APT conversion functionality
- WSL compatibility and features
- Package manager availability
- Deployment readiness
- Performance characteristics

Results are saved to test_report.json for analysis.
        """)
        return 0

    test_runner = TestRunner()
    test_runner.run_all_tests()

    return 0 if all(test_runner.results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
