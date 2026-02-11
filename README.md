# Clicky Lock

Lock/unlock your computer with a Bluetooth camera clicker (or any Bluetooth remote).

## Features

- **Lock screen** with Volume Up button
- **Unlock screen** with Volume Down button (if supported by your system)
- **Auto-connect** to Bluetooth device if not connected
- **Auto-reconnect** when device disconnects
- **Configurable** via config file or environment variables
- **Systemd service** for automatic startup
- Play different sound effects for lock and unlock

## Button Mapping

| Button | Action |
|--------|--------|
| Volume Up | Lock screen |
| Volume Down | Unlock screen* |

*Note: Programmatic unlock may be restricted for security reasons on some systems.

## Installation

### Option 1: Install with pip (Recommended)

```bash
# Clone the repository
git clone https://github.com/herijooj/clicky-lock.git
cd clicky-lock

# Install
./install.sh
```

The installer will:
- Install the Python package
- Set up the systemd user service
- Create a default config file

### Option 2: Manual Installation

```bash
# Install Python package
pip install -e .

# Create config directory
mkdir -p ~/.config/clicky-lock

# Copy example config
cp config/click-lock.yaml.example ~/.config/clicky-lock/config.yaml

# Edit config with your device MAC
nano ~/.config/clicky-lock/config.yaml

# Install systemd service (optional)
cp systemd/click-lock.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now clicky-lock
```

## Configuration

Edit `~/.config/clicky-lock/config.yaml`:

```yaml
device_mac: "00:11:22:33:44:55"  # Your device's MAC
lock_command: "loginctl lock-session"
unlock_command: "loginctl unlock-session"
sound_lock_file: "/path/to/lock.mp3"
sound_unlock_file: "/path/to/unlock.mp3"
play_sound: true
auto_connect: true
scan_on_connect_failure: true
max_connect_retries: 5
connect_retry_delay: 2
```

### Finding your device MAC

```bash
# Pair your device first, then:
bluetoothctl devices

# Or check input devices:
cat /proc/bus/input/devices | grep -A5 "AB Shutter"
```

## Usage

### Start service

```bash
systemctl --user start clicky-lock
systemctl --user enable clicky-lock  # Start at login
```

### Run manually (for testing)

```bash
clicky-lock
```

### Command-line options

```bash
clicky-lock --help
clicky-lock --device-mac AA:BB:CC:DD:EE:FF
clicky-lock --config /path/to/config.yaml
clicky-lock --no-sound --no-auto-connect
```

### Environment variables

```bash
export CLICKY_LOCK_MAC="00:11:22:33:44:55"
export CLICKY_LOCK_COMMAND="loginctl lock-session"
export CLICKY_UNLOCK_COMMAND="loginctl unlock-session"
export CLICKY_LOCK_SOUND="/path/to/lock.mp3"
export CLICKY_PLAY_SOUND="true"
export CLICKY_AUTO_CONNECT="true"
clicky-lock
```

## Troubleshooting

### Permission denied when accessing device
You need to be in the `input` group:
```bash
sudo usermod -a -G input $USER
```
Then log out and back in.

### Device not found
Make sure your Bluetooth clicker is connected and the MAC address matches.

### Sound not playing
- Ensure `mpv` is installed
- Check the path to your sound file is correct

### Service not starting
Check logs:
```bash
journalctl --user -u clicky-lock -f
```

## Requirements

- Linux with `evdev`
- Python 3.8+
- `bluetoothctl` (part of bluez)
- `mpv` (optional, for sound)

## Development

```bash
# Install in development mode
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black click_lock/

# Lint
flake8 click_lock/
```

## License

MIT
