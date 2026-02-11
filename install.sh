#!/bin/bash
# Click Lock Installer

set -e

INSTALL_DIR="${HOME}/.local/bin"
CONFIG_DIR="${HOME}/.config/click-lock"
SERVICE_DIR="${HOME}/.config/systemd/user"

echo "Installing Click Lock..."

# Create directories
mkdir -p "$INSTALL_DIR"
mkdir -p "$CONFIG_DIR"
mkdir -p "$SERVICE_DIR"

# Install Python package
echo "Installing Python package..."
pip install -e . --user

# Install systemd service
echo "Installing systemd service..."
cp systemd/click-lock.service "$SERVICE_DIR/"
systemctl --user daemon-reload
systemctl --user enable click-lock

# Create config file if it doesn't exist
if [ ! -f "$CONFIG_DIR/config.yaml" ]; then
    echo "Creating default config file..."
    cp config/click-lock.yaml.example "$CONFIG_DIR/config.yaml"
    echo "Config file created at $CONFIG_DIR/config.yaml"
    echo "Please edit it with your device MAC address."
fi

echo ""
echo "Installation complete!"
echo ""
echo "Next steps:"
echo "1. Edit config: $CONFIG_DIR/config.yaml"
echo "2. Set device_mac to your Bluetooth device MAC address"
echo "3. Start service: systemctl --user start click-lock"
echo "4. Check status: systemctl --user status click-lock"
