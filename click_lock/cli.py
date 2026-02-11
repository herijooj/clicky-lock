"""Command-line interface for Clicky Lock."""

import argparse
import sys
from pathlib import Path
from .config import Config
from .core import ClickLock


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Lock/unlock your computer with Bluetooth clicker buttons"
    )
    parser.add_argument(
        "-c", "--config",
        type=str,
        default=None,
        help="Path to config file (default: ~/.config/clicky-lock/config.yaml)"
    )
    parser.add_argument(
        "--device-mac",
        type=str,
        help="Bluetooth device MAC address"
    )
    parser.add_argument(
        "--lock-command",
        type=str,
        help="Command to lock screen"
    )
    parser.add_argument(
        "--unlock-command",
        type=str,
        help="Command to unlock screen"
    )
    parser.add_argument(
        "--sound-lock",
        type=str,
        help="Sound file to play on lock"
    )
    parser.add_argument(
        "--sound-unlock",
        type=str,
        help="Sound file to play on unlock"
    )
    parser.add_argument(
        "--no-sound",
        action="store_true",
        help="Disable sound"
    )
    parser.add_argument(
        "--no-auto-connect",
        action="store_true",
        help="Disable auto-connect"
    )
    
    args = parser.parse_args()
    
    # Determine config path
    config_path = args.config or Path.home() / ".config" / "clicky-lock" / "config.yaml"
    
    # Load configuration
    config = Config.load(config_path)
    
    # Override with CLI arguments
    if args.device_mac:
        config.device_mac = args.device_mac
    if args.lock_command:
        config.lock_command = args.lock_command
    if args.unlock_command:
        config.unlock_command = args.unlock_command
    if args.sound_lock:
        config.sound_lock_file = args.sound_lock
    if args.sound_unlock:
        config.sound_unlock_file = args.sound_unlock
    if args.no_sound:
        config.play_sound = False
    if args.no_auto_connect:
        config.auto_connect = False
    
    # Validate device MAC
    if config.device_mac == "00:00:00:00:00:00":
        print("Error: No device MAC address configured!")
        print("Set it via:")
        print("  1. Config file: ~/.config/clicky-lock/config.yaml")
        print("  2. Environment: CLICKY_LOCK_MAC=XX:XX:XX:XX:XX:XX")
        print("  3. Command line: --device-mac XX:XX:XX:XX:XX:XX")
        sys.exit(1)
    
    # Run the application
    app = ClickLock(config)
    app.run()


if __name__ == "__main__":
    main()
