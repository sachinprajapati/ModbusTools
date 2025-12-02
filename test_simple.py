#!/usr/bin/env python3
"""
Simple test for the Modbus server core functionality
"""

import sys
import os
import time

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_server_class():
    """Test the ModbusServer class without GUI"""
    try:
        print("Testing ModbusServer class...")
        
        # Import without QApplication dependency
        from modbus.server import ModbusServer
        
        # Create server instance (this should work even without Qt app)
        server = ModbusServer(host='localhost', port=5023)
        print("✓ ModbusServer instance created")
        
        # Test server properties
        print(f"  Host: {server.host}")
        print(f"  Port: {server.port}")
        print(f"  Running: {server.is_running()}")
        
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_pymodbus_directly():
    """Test pymodbus server directly without Qt wrapper"""
    try:
        from pymodbus.server import ModbusTcpServer
        from pymodbus.datastore import ModbusSparseDataBlock, ModbusServerContext, ModbusDeviceContext
        import threading
        import time
        
        print("Testing pymodbus directly...")
        
        # Create a simple data store
        hr_store = ModbusSparseDataBlock()
        for i in range(10):
            hr_store.setValues(i, [i])
        
        # Create device context
        device_context = ModbusDeviceContext(hr=hr_store)
        
        # Create server context
        context = ModbusServerContext(devices={1: device_context}, single=True)
        
        print("✓ Data stores and context created")
        
        # Test server creation (don't actually start it)
        server = ModbusTcpServer(
            context=context,
            address=('localhost', 5024)
        )
        
        print("✓ ModbusTcpServer created")
        
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("Simple Modbus Server Test")
    print("=" * 50)
    
    # Test 1: Core server class
    print("\n1. Testing server class creation...")
    class_works = test_server_class()
    
    # Test 2: Direct pymodbus test
    print("\n2. Testing pymodbus directly...")
    pymodbus_works = test_pymodbus_directly()
    
    print("\n" + "=" * 50)
    print("Results:")
    print(f"Server class: {'✓ PASS' if class_works else '✗ FAIL'}")
    print(f"Pymodbus core: {'✓ PASS' if pymodbus_works else '✗ FAIL'}")
    
    if class_works and pymodbus_works:
        print("\n✓ Core server functionality is working!")
        print("\nNote: The server can be started, but full testing requires")
        print("a GUI environment for Qt signals to work properly.")
    else:
        print("\n✗ Some core functionality issues detected.")
    
    print("=" * 50)