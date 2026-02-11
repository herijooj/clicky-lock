"""Core Clicky Lock functionality."""

import sys
import subprocess
import threading
import time
from evdev import InputDevice, list_devices, ecodes
from .config import Config


class BluetoothManager:
    """Manages Bluetooth device connection."""
    
    def __init__(self, config: Config):
        self.config = config
    
    def is_connected(self) -> bool:
        """Check if Bluetooth device is connected."""
        try:
            result = subprocess.run(
                ["bluetoothctl", "info", self.config.device_mac],
                capture_output=True,
                text=True
            )
            return "Connected: yes" in result.stdout
        except Exception:
            return False
    
    def scan_devices(self, timeout: int = 5) -> bool:
        """Scan for available Bluetooth devices."""
        try:
            print("Scanning for Bluetooth devices...")
            subprocess.Popen(["pkill", "-f", "bluetoothctl"], stderr=subprocess.DEVNULL)
            time.sleep(0.5)
            
            scan_process = subprocess.Popen(
                ["bluetoothctl", "scan", "on"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            time.sleep(timeout)
            scan_process.terminate()
            
            result = subprocess.run(
                ["bluetoothctl", "devices"],
                capture_output=True,
                text=True
            )
            return self.config.device_mac.lower() in result.stdout.lower()
        except Exception as e:
            print(f"Error scanning: {e}")
            return False
    
    def connect_with_retry(self) -> bool:
        """Connect to Bluetooth device with retry logic."""
        for attempt in range(self.config.max_connect_retries):
            try:
                print(f"Connection attempt {attempt + 1}/{self.config.max_connect_retries}...")
                result = subprocess.run(
                    ["bluetoothctl", "connect", self.config.device_mac],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                if result.returncode == 0:
                    print("Connected successfully!")
                    return True
                else:
                    print(f"Failed to connect: {result.stderr.strip()}")
                    if attempt < self.config.max_connect_retries - 1:
                        if (self.config.scan_on_connect_failure and 
                            "not available" in result.stderr.lower()):
                            self.scan_devices()
                        delay = self.config.connect_retry_delay * (2 ** attempt)
                        print(f"Retrying in {delay} seconds...")
                        time.sleep(delay)
            except subprocess.TimeoutExpired:
                print("Connection attempt timed out")
            except FileNotFoundError:
                print("Error: bluetoothctl not found. Cannot auto-connect.")
                return False
            except Exception as e:
                print(f"Error connecting: {e}")
            if attempt < self.config.max_connect_retries - 1:
                time.sleep(self.config.connect_retry_delay)
        return False
    
    def connect(self) -> bool:
        """Connect to Bluetooth device."""
        try:
            print(f"Connecting to {self.config.device_mac}...")
            result = subprocess.run(
                ["bluetoothctl", "connect", self.config.device_mac],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                print("Connected successfully!")
                return True
            else:
                print(f"Failed to connect: {result.stderr}")
                return False
        except subprocess.TimeoutExpired:
            print("Connection timed out")
            return False
        except FileNotFoundError:
            print("Error: bluetoothctl not found. Cannot auto-connect.")
            return False
        except Exception as e:
            print(f"Error connecting: {e}")
            return False


class DeviceMonitor:
    """Background thread to monitor and auto-reconnect Bluetooth device."""
    
    def __init__(self, bluetooth_manager: BluetoothManager, config: Config):
        self.bluetooth = bluetooth_manager
        self.config = config
        self.running = False
        self.thread = None
        self.devices_changed = threading.Event()
        
    def start(self):
        """Start the monitoring thread."""
        self.running = True
        self.thread = threading.Thread(target=self._monitor, daemon=True)
        self.thread.start()
        
    def stop(self):
        """Stop the monitoring thread."""
        self.running = False
        self.devices_changed.set()
        if self.thread:
            self.thread.join(timeout=2)
            
    def _monitor(self):
        """Monitor device connection and auto-reconnect."""
        while self.running:
            if not self.bluetooth.is_connected():
                print("Device disconnected! Attempting to reconnect...")
                if self.bluetooth.connect_with_retry():
                    print("Device reconnected!")
                    time.sleep(3)
                    self.devices_changed.set()
            time.sleep(5)


class ClickLock:
    """Main Clicky Lock application."""
    
    def __init__(self, config: Config):
        self.config = config
        self.bluetooth = BluetoothManager(config)
        self.device_monitor = None
        self.devices = []
    
    def find_devices(self) -> list[InputDevice]:
        """Find all input devices matching MAC address."""
        devices = []
        all_devices = [InputDevice(path) for path in list_devices()]
        for dev in all_devices:
            try:
                if (hasattr(dev, 'uniq') and dev.uniq and 
                    dev.uniq.lower() == self.config.device_mac.lower()):
                    print(f"Found device: {dev.name} at {dev.path}")
                    devices.append(dev)
            except Exception:
                continue
        return devices
    
    def play_sound(self, sound_file: str) -> None:
        """Play a sound."""
        if not self.config.play_sound or not sound_file:
            return
        try:
            subprocess.Popen(
                ["mpv", "--volume=100", "--no-video", sound_file],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
        except FileNotFoundError:
            print("Warning: mpv not found, skipping sound")
    
    def lock_screen(self) -> None:
        """Lock the screen."""
        try:
            subprocess.run(self.config.lock_command.split(), check=False)
            print("Screen locked!")
        except Exception as e:
            print(f"Error locking screen: {e}")
    
    def unlock_screen(self) -> None:
        """Unlock the screen (may not work on all systems)."""
        try:
            subprocess.run(self.config.unlock_command.split(), check=False)
            print("Unlock command sent (may not work on all systems)")
        except Exception as e:
            print(f"Error unlocking screen: {e}")
            print("Note: Programmatic unlock may be restricted for security")
            print("Try moving the mouse or pressing a key to wake up the screen")
    
    def initialize_devices(self) -> bool:
        """Initialize devices, with auto-connect if needed."""
        self.devices = self.find_devices()
        
        if not self.devices:
            if self.config.auto_connect:
                if self.bluetooth.is_connected():
                    print("Bluetooth device is connected but input device not found. Waiting...")
                    return False
                else:
                    print("Bluetooth device not connected. Attempting to connect...")
                    if self.bluetooth.connect_with_retry():
                        time.sleep(3)
                        self.devices = self.find_devices()
                        if not self.devices:
                            print("Device connected but input device not available yet.")
                            return False
            return False
        return True
    
    def run(self) -> None:
        """Run the Clicky Lock application."""
        print("Clicky Lock - Press Ctrl+C to stop")
        print(f"Looking for device with MAC: {self.config.device_mac}")
        print("\nButton mapping:")
        print("  Volume Up → Lock screen")
        print("  Volume Down → Unlock screen (if supported)")
        print()
        
        while not self.initialize_devices():
            if self.config.auto_connect:
                print("Waiting for device... (Ctrl+C to stop)")
                time.sleep(5)
            else:
                print("Device not found and AUTO_CONNECT is disabled.")
                sys.exit(1)
        
        if self.config.auto_connect:
            self.device_monitor = DeviceMonitor(self.bluetooth, self.config)
            self.device_monitor.start()
        
        for device in self.devices:
            device.grab()
            print(f"Grabbed {device.name}")
        
        print("Monitoring for button presses...")
        
        from select import select
        
        try:
            while True:
                device_fds = {dev.fileno(): dev for dev in self.devices}
                r, _, _ = select(device_fds.keys(), [], [], 1.0)
                
                if (self.device_monitor and 
                    self.device_monitor.devices_changed.is_set()):
                    print("Device connection changed, reinitializing...")
                    for dev in self.devices:
                        try:
                            dev.ungrab()
                        except:
                            pass
                    
                    if self.initialize_devices():
                        for device in self.devices:
                            device.grab()
                            print(f"Grabbed {device.name}")
                        print("Monitoring resumed.")
                    self.device_monitor.devices_changed.clear()
                    continue
                
                for fd in r:
                    device = device_fds[fd]
                    for event in device.read():
                        if event.type == ecodes.EV_KEY:
                            key_name = ecodes.KEY.get(event.code, f"UNKNOWN_{event.code}")
                            
                            if event.value == 1:  # Key press down
                                if key_name == 'KEY_VOLUMEUP':
                                    print("Button pressed: Volume Up (Lock)")
                                    self.play_sound(self.config.sound_lock_file)
                                    self.lock_screen()
                                elif key_name == 'KEY_VOLUMEDOWN':
                                    print("Button pressed: Volume Down (Unlock)")
                                    self.play_sound(self.config.sound_unlock_file)
                                    self.unlock_screen()
        except KeyboardInterrupt:
            print("\nStopping...")
        except Exception as e:
            print(f"Error: {e}")
        finally:
            if self.device_monitor:
                self.device_monitor.stop()
            for device in self.devices:
                try:
                    device.ungrab()
                except:
                    pass
