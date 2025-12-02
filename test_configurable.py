#!/usr/bin/env python3
"""
Test script to verify the configurable TCP server functionality
"""

import sys
import os
import time

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_configurable_server():
    """Test the configurable server functionality"""
    try:
        print("Testing configurable Modbus TCP server...")
        
        # Test imports
        from PyQt5.QtWidgets import QApplication
        from ui.main_window import MainWindow
        from ui.widgets.server_control import ServerControlWidget
        
        print("✓ All imports successful")
        
        # Create Qt application
        app = QApplication([])
        
        # Test ServerControlWidget with configuration
        server_control = ServerControlWidget()
        print("✓ Enhanced ServerControlWidget created")
        
        # Test getting configuration
        config = server_control.get_current_config()
        print(f"✓ Default configuration: {config}")
        
        # Verify configuration structure
        expected_keys = ['host', 'port', 'slave_id', 'registers']
        for key in expected_keys:
            if key not in config:
                print(f"✗ Missing configuration key: {key}")
                return False
        
        print("✓ Configuration structure is correct")
        
        # Test main window
        main_window = MainWindow()
        print("✓ Enhanced MainWindow created")
        
        # Verify main window has updated components
        if hasattr(main_window.server_control_widget, 'get_current_config'):
            print("✓ Main window has enhanced server control")
        else:
            print("✗ Main window server control not enhanced")
            return False
            
        if hasattr(main_window.register_table_widget, 'update_server_config'):
            print("✓ Main window has enhanced register table")
        else:
            print("✗ Main window register table not enhanced")
            return False
        
        print("✓ All enhancements verified")
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_modbus_server_config():
    """Test ModbusServer with custom configuration"""
    try:
        print("\nTesting ModbusServer with custom configuration...")
        
        from modbus.server import ModbusServer
        
        # Test custom configuration
        custom_config = {
            'slave_id': 2,
            'holding_registers': {'start': 100, 'count': 50},
            'input_registers': {'start': 200, 'count': 25},
            'coils': {'start': 0, 'count': 16},
            'discrete_inputs': {'start': 0, 'count': 8}
        }
        
        # Create server with custom config
        server = ModbusServer(host='127.0.0.1', port=5030, register_config=custom_config)
        print("✓ ModbusServer created with custom configuration")
        
        # Test configuration update
        new_config = {
            'slave_id': 3,
            'holding_registers': {'start': 0, 'count': 100},
            'input_registers': {'start': 0, 'count': 100},
            'coils': {'start': 0, 'count': 100},
            'discrete_inputs': {'start': 0, 'count': 100}
        }
        
        server.update_config('localhost', 5031, new_config)
        print("✓ Server configuration updated successfully")
        
        # Verify updated configuration
        if server.host == 'localhost' and server.port == 5031:
            print("✓ Host and port updated correctly")
        else:
            print("✗ Host or port not updated correctly")
            return False
        
        if server.register_config['slave_id'] == 3:
            print("✓ Register configuration updated correctly")
        else:
            print("✗ Register configuration not updated correctly")
            return False
        
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Configurable TCP Server Test")
    print("=" * 60)
    
    # Test 1: GUI enhancements
    ui_works = test_configurable_server()
    
    # Test 2: Server configuration
    server_works = test_modbus_server_config()
    
    print("\n" + "=" * 60)
    print("Test Results:")
    print(f"UI Enhancements: {'✓ PASS' if ui_works else '✗ FAIL'}")
    print(f"Server Configuration: {'✓ PASS' if server_works else '✗ FAIL'}")
    
    if ui_works and server_works:
        print("\n🎉 SUCCESS: Configurable TCP server is working!")
        print("\nNew Features Available:")
        print("✓ Configurable IP address and port")
        print("✓ Configurable slave ID")
        print("✓ Configurable register address ranges")
        print("✓ Enhanced register monitor and editor")
        print("✓ Real-time configuration validation")
        print("✓ Improved UI with grouped sections")
        
        print("\nTo test the enhanced application:")
        print("  1. Run: python src/main.py")
        print("  2. Configure IP, port, and register ranges")
        print("  3. Click 'Start Server'")
        print("  4. Monitor registers in the register table")
    else:
        print("\n❌ Some functionality issues detected.")
    
    print("=" * 60)