#!/usr/bin/env python3
"""
Configuration Management System
Hierarchical YAML configuration with environment variable substitution
"""

import os
import sys
import re
import logging
from pathlib import Path
from typing import Dict, Any, Optional, Union
import yaml
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class ConfigurationSchema:
    """Configuration validation schema"""
    required_keys: list = field(default_factory=list)
    optional_keys: list = field(default_factory=list)
    type_constraints: dict = field(default_factory=dict)


class ConfigurationError(Exception):
    """Configuration-related errors"""
    pass


class ConfigurationManager:
    """Hierarchical configuration management with environment variable substitution"""

    def __init__(self, config_dir: Optional[Path] = None):
        self.config_dir = config_dir or Path(
            __file__).parent.parent / "config"
        self.config = {}
        self.loaded_files = []

        # Configuration hierarchy (highest to lowest priority)
        self.hierarchy = [
            "command_line_args",  # Will be set by CLI
            "environment_variables",
            "user_config",
            "system_config",
            "default_config"
        ]

        self._load_default_configuration()

    def _load_default_configuration(self):
        """Load default configuration"""
        try:
            default_path = self.config_dir / "default.yaml"
            if default_path.exists():
                with open(default_path, 'r', encoding='utf-8') as f:
                    self.config = yaml.safe_load(f)
                    self.loaded_files.append(str(default_path))
                    logger.info(
                        f"Loaded default configuration from {default_path}")
            else:
                logger.warning(
                    f"Default configuration file not found: {default_path}")
                self.config = self._get_fallback_config()
        except Exception as e:
            logger.error(f"Error loading default configuration: {e}")
            self.config = self._get_fallback_config()

    def _get_fallback_config(self) -> Dict[str, Any]:
        """Fallback configuration if files cannot be loaded"""
        return {
            "application": {
                "name": "Multimedia PPA Manager",
                "version": "7.0.0",
            "environment": "development"
        },
        "logging": {
            "level": "INFO",
            "console_output": True
        },
        "performance": {
            "max_workers": 4,
            "timeout": 30
        },
        "security": {
            "user_space": True,
            "privilege_escalation": "selective"
        }
    }

    def load_environment_config(self, environment: str):
        """Load environment-specific configuration"""
        env_path = self.config_dir / f"{environment}.yaml"
        if env_path.exists():
            try:
                with open(env_path, 'r', encoding='utf-8') as f:
                    env_config = yaml.safe_load(f)
                    self._merge_config(env_config)
                    self.loaded_files.append(str(env_path))
                    logger.info(f"Loaded {environment} configuration from {env_path}")
            except Exception as e:
                logger.error(f"Error loading {environment} configuration: {e}")
        else:
            logger.warning(f"Environment configuration not found: {env_path}")

    def load_user_config(self, user_config_path: Optional[Path] = None):
        """Load user-specific configuration"""
        if user_config_path is None:
            user_config_path = Path.home() / ".multimedia-ppa-manager.yaml"

        if user_config_path.exists():
            try:
                with open(user_config_path, 'r', encoding='utf-8') as f:
                    user_config = yaml.safe_load(f)
                    self._merge_config(user_config)
                    self.loaded_files.append(str(user_config_path))
                    logger.info(f"Loaded user configuration from {user_config_path}")
            except Exception as e:
                logger.error(f"Error loading user configuration: {e}")

    def _merge_config(self, new_config: Dict[str, Any]):
        """Merge new configuration into existing configuration"""
        def deep_merge(base: dict, update: dict):
            for key, value in update.items():
                if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                    deep_merge(base[key], value)
                else:
                    base[key] = value

        deep_merge(self.config, new_config)

    def substitute_environment_variables(self):
        """Substitute environment variables in configuration values"""
        def substitute_recursive(obj):
            if isinstance(obj, dict):
                return {k: substitute_recursive(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [substitute_recursive(item) for item in obj]
            elif isinstance(obj, str):
                return self._substitute_env_vars(obj)
            else:
                return obj

        self.config = substitute_recursive(self.config)

    def _substitute_env_vars(self, value: str) -> str:
        """Substitute environment variables in a string"""
        # Pattern: ${VAR_NAME:default_value}
        pattern = r'\$\{([^}:]+)(?::([^}]*))?\}'

        def replace_var(match):
            var_name = match.group(1)
            default_value = match.group(2) if match.group(2) is not None else ""
            return os.environ.get(var_name, default_value)

        return re.sub(pattern, replace_var, value)

    def get(self, key_path: str, default: Any = None) -> Any:
        """Get configuration value using dot notation"""
        keys = key_path.split('.')
        value = self.config

        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default

    def set(self, key_path: str, value: Any):
        """Set configuration value using dot notation"""
        keys = key_path.split('.')
        config = self.config

        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]

        config[keys[-1]] = value

    def validate_configuration(
            self, schema: Optional[ConfigurationSchema] = None):
        """Validate configuration against schema"""
        if schema is None:
            schema = self._get_default_schema()

        errors = []

        # Check required keys
        for key in schema.required_keys:
            if self.get(key) is None:
                errors.append(f"Required configuration key missing: {key}")

        # Check type constraints
        for key, expected_type in schema.type_constraints.items():
            value = self.get(key)
            if value is not None and not isinstance(value, expected_type):
                errors.append(
                    f"Configuration key '{key}' should be {
                        expected_type.__name__}, got {
                        type(value).__name__}")

        if errors:
            raise ConfigurationError(
                f"Configuration validation failed: {
                    '; '.join(errors)}")

        logger.info("Configuration validation passed")

    def _get_default_schema(self) -> ConfigurationSchema:
        """Get default configuration schema"""
        return ConfigurationSchema(
            required_keys=[
                "application.name",
                "application.version",
                "logging.level",
                "performance.max_workers"
            ],
            type_constraints={
                "performance.max_workers": int,
                "performance.timeout": int,
                "security.user_space": bool,
                "logging.console_output": bool
            }
        )

    def save_user_config(self, user_config_path: Optional[Path] = None):
        """Save current configuration to user config file"""
        if user_config_path is None:
            user_config_path = Path.home() / ".multimedia-ppa-manager.yaml"

        try:
            user_config_path.parent.mkdir(exist_ok=True)
            with open(user_config_path, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, default_flow_style=False, indent=2)
            logger.info(f"Saved user configuration to {user_config_path}")
        except Exception as e:
            logger.error(f"Error saving user configuration: {e}")
            raise ConfigurationError(f"Failed to save user configuration: {e}")

    def get_summary(self) -> Dict[str, Any]:
        """Get configuration summary for debugging"""
        return {
            "loaded_files": self.loaded_files,
            "application": self.get("application", {}),
            "environment": self.get("application.environment", "unknown"),
            "total_keys": len(str(self.config).split())
        }

    def initialize_full_config(
            self,
            environment: str = None,
            user_config_path: Path = None):
        """Initialize complete configuration with all sources"""
        try:
            # 1. Load environment-specific config
            if environment:
                self.load_environment_config(environment)
            else:
                env = self.get("application.environment", "development")
                self.load_environment_config(env)

            # 2. Load user config
            self.load_user_config(user_config_path)

            # 3. Substitute environment variables
            self.substitute_environment_variables()

            # 4. Validate configuration
            self.validate_configuration()

            logger.info("Configuration system initialized successfully")

        except Exception as e:
            logger.error(f"Configuration initialization failed: {e}")
            raise ConfigurationError(f"Failed to initialize configuration: {e}")


# Global configuration manager instance
_config_manager = None


def get_config_manager() -> ConfigurationManager:
    """Get the global configuration manager instance"""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigurationManager()
    return _config_manager


def initialize_configuration(
        environment: str = None,
        config_dir: Path = None,
        user_config_path: Path = None) -> ConfigurationManager:
    """Initialize the global configuration system"""
    global _config_manager
    _config_manager = ConfigurationManager(config_dir)
    _config_manager.initialize_full_config(environment, user_config_path)
    return _config_manager


def get_config(key_path: str, default: Any = None) -> Any:
    """Convenience function to get configuration value"""
    return get_config_manager().get(key_path, default)


def set_config(key_path: str, value: Any):
    """Convenience function to set configuration value"""
    return get_config_manager().set(key_path, value)


if __name__ == "__main__":
    # Test configuration system
    try:
        config_mgr = initialize_configuration("development")
        print("Configuration loaded successfully!")
        print("Summary:", config_mgr.get_summary())
        print("App name:", get_config("application.name"))
        print("Max workers:", get_config("performance.max_workers"))
    except Exception as e:
        print(f"Configuration test failed: {e}")
