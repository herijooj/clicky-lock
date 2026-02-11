"""Configuration management for Clicky Lock."""

import os
import yaml
from pathlib import Path
from dataclasses import dataclass, field


def _get_default_sound_file() -> str:
    """Get default sound file path."""
    candidates = [
        Path(__file__).parent.parent.parent.parent.parent / "share" / "clicky-lock" / "sounds" / "lock.mp3",
        Path(__file__).parent.parent / "share" / "clicky-lock" / "sounds" / "lock.mp3",
        Path("/nix/var/nix/profiles/default/share/clicky-lock/sounds/lock.mp3"),
        Path("/run/current-system/sw/share/clicky-lock/sounds/lock.mp3"),
        Path.home() / ".nix-profile/share/clicky-lock/sounds/lock.mp3",
        Path(__file__).parent.parent / "sounds" / "lock.mp3",
    ]
    for path in candidates:
        if path.exists():
            return str(path)
    return ""


@dataclass
class Config:
    """Configuration for Clicky Lock."""

    device_mac: str = "00:00:00:00:00:00"
    lock_command: str = "loginctl lock-session"
    unlock_command: str = "loginctl unlock-session"
    sound_lock_file: str = ""
    sound_unlock_file: str = ""
    play_sound: bool = True
    auto_connect: bool = True
    scan_on_connect_failure: bool = True
    max_connect_retries: int = 5
    connect_retry_delay: int = 2

    def __post_init__(self):
        """Initialize default sound file if not set."""
        if not self.sound_lock_file:
            self.sound_lock_file = _get_default_sound_file()

    @classmethod
    def from_file(cls, path: str | Path) -> "Config":
        """Load configuration from YAML file."""
        with open(path, "r") as f:
            data = yaml.safe_load(f) or {}
        # Remove empty strings so defaults are used
        data = {k: v for k, v in data.items() if v != ""}
        return cls(**data)

    @classmethod
    def from_env(cls) -> "Config":
        """Load configuration from environment variables."""
        return cls(
            device_mac=os.getenv("CLICKY_LOCK_MAC", cls.device_mac),
            lock_command=os.getenv("CLICKY_LOCK_COMMAND", cls.lock_command),
            unlock_command=os.getenv("CLICKY_UNLOCK_COMMAND", cls.unlock_command),
            sound_lock_file=os.getenv("CLICKY_LOCK_SOUND", cls.sound_lock_file),
            sound_unlock_file=os.getenv("CLICKY_UNLOCK_SOUND", cls.sound_unlock_file),
            play_sound=os.getenv("CLICKY_PLAY_SOUND", "true").lower() == "true",
            auto_connect=os.getenv("CLICKY_AUTO_CONNECT", "true").lower() == "true",
            scan_on_connect_failure=os.getenv("CLICKY_SCAN_ON_FAILURE", "true").lower() == "true",
            max_connect_retries=int(os.getenv("CLICKY_MAX_RETRIES", cls.max_connect_retries)),
            connect_retry_delay=int(os.getenv("CLICKY_RETRY_DELAY", cls.connect_retry_delay)),
        )

    @classmethod
    def load(cls, path: str | Path | None = None) -> "Config":
        """Load configuration from file or environment."""
        if path and Path(path).exists():
            return cls.from_file(path)
        return cls.from_env()

    def save(self, path: str | Path) -> None:
        """Save configuration to YAML file."""
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            yaml.dump(self.__dict__, f, default_flow_style=False)
