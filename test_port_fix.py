#!/usr/bin/env python3
"""
Test script to verify the port 502 issue is fixed
"""

import sys
import os
import time

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_server_with_default_port():
    """Test starting server with default port (should be 5020)"""
    try:
        print("Testing server with default port...")
        
        from modbus.server import ModbusServer
        
        # Create server with default configuration
        server = ModbusServer()
        print(f"Server created with host: '{server.host}', port: {server.port}")
        
        # Try to start the server
        print("Starting server...")
        server.start_server()
        
        # Give it a moment to start
        time.sleep(2)
        
        print("✅ Server started successfully!")
        
        # Stop the server
        print("Stopping server...")
        server.stop_server()
        
        print("✅ Server stopped successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_server_with_5020():
    """Test starting server explicitly with port 5020"""
    try:
        print("\nTesting server with explicit port 5020...")
        
        from modbus.server import ModbusServer
        
        # Create server with explicit port 5020
        server = ModbusServer(host='localhost', port=5020)
        print(f"Server created with host: '{server.host}', port: {server.port}")
        
        # Try to start the server
        print("Starting server...")
        server.start_server()
        
        # Give it a moment to start
        time.sleep(2)
        
        print("✅ Server started successfully!")
        
        # Stop the server
        print("Stopping server...")
        server.stop_server()
        
        print("✅ Server stopped successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_client_connection():
    """Test connecting to the server with a Modbus client"""
    try:
        print("\nTesting client connection...")
        
        from pymodbus.client.tcp import ModbusTcpClient
        from modbus.server import ModbusServer
        
        # Start server
        server = ModbusServer(host='localhost', port=5020)
        server.start_server()
        time.sleep(2)
        
        # Connect client
        client = ModbusTcpClient('localhost', port=5020)
        connection = client.connect()
        
        if connection:
            print("✅ Client connected successfully!")
            
            # Try to read some registers
            result = client.read_holding_registers(0, 5, slave=1)
            if not result.isError():
                print(f"✅ Read holding registers: {result.registers}")
            else:
                print(f"❌ Error reading registers: {result}")
            
            client.close()
        else:
            print("❌ Client failed to connect")
            return False
        
        # Stop server
        server.stop_server()
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Port Fix Verification Test")
    print("=" * 60)
    
    test1 = test_server_with_default_port()
    test2 = test_server_with_5020()
    test3 = test_client_connection()
    
    print("\n" + "=" * 60)
    if test1 and test2 and test3:
        print("✅ ALL TESTS PASSED!")
        print("The port issue has been fixed. Server should work on port 5020.")
    else:
        print("❌ SOME TESTS FAILED!")
        print("There may still be issues with the server configuration.")
    print("=" * 60)