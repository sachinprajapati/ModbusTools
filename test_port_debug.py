#!/usr/bin/env python3
"""
Test script to debug the port 502 issue
"""

import sys
import os

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_server_defaults():
    """Test the default port settings"""
    try:
        print("Testing server defaults...")
        
        # Test ServerControlWidget defaults
        from ui.widgets.server_control import ServerControlWidget
        from PyQt5.QtWidgets import QApplication
        
        app = QApplication([])
        
        control_widget = ServerControlWidget()
        config = control_widget.get_current_config()
        
        print(f"ServerControlWidget default port: {config['port']}")
        print(f"ServerControlWidget default host: {config['host']}")
        
        # Test ModbusServer defaults
        from modbus.server import ModbusServer
        
        server = ModbusServer()
        print(f"ModbusServer default host: '{server.host}'")
        print(f"ModbusServer default port: {server.port}")
        
        # Test with explicit parameters
        server2 = ModbusServer(host='localhost', port=5020)
        print(f"ModbusServer explicit host: '{server2.host}'")
        print(f"ModbusServer explicit port: {server2.port}")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_config_file():
    """Test the config file values"""
    try:
        print("\nTesting config file...")
        
        from utils.config import SERVER_SETTINGS
        print(f"Config file host: '{SERVER_SETTINGS['host']}'")
        print(f"Config file port: {SERVER_SETTINGS['port']}")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("Port 502 Debug Test")
    print("=" * 50)
    
    test1 = test_server_defaults()
    test2 = test_config_file()
    
    print("\n" + "=" * 50)
    if test1 and test2:
        print("✅ All defaults should be using port 5020, not 502")
        print("If you're still seeing port 502, there might be:")
        print("1. Cached/old configuration being loaded")
        print("2. Another instance still running")
        print("3. A different code path being used")
    else:
        print("❌ Issues found with default configuration")
    print("=" * 50)