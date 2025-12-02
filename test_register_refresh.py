#!/usr/bin/env python3
"""
Test script to verify register refresh functionality
"""

import sys
import os
import time

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_register_values():
    """Test reading and writing register values"""
    try:
        print("Testing register value read/write functionality...")
        
        from modbus.server import ModbusServer
        from pymodbus.client.tcp import ModbusTcpClient
        
        # Start server with default configuration
        print("Starting Modbus server...")
        server = ModbusServer(host='localhost', port=5025)
        server.start_server()
        time.sleep(2)
        
        # Connect client
        print("Connecting client...")
        client = ModbusTcpClient('localhost', port=5025)
        connection = client.connect()
        
        if not connection:
            print("❌ Failed to connect client")
            return False
        
        print("✅ Client connected successfully")
        
        # Test 1: Read initial values (should be 0)
        print("\n1. Testing initial values...")
        result = client.read_holding_registers(0, 5, unit=1)
        if not result.isError():
            print(f"Initial holding registers (0-4): {result.registers}")
        else:
            print(f"❌ Error reading initial values: {result}")
        
        # Test 2: Write some values
        print("\n2. Writing test values...")
        write_values = [100, 200, 300, 400, 500]
        for i, value in enumerate(write_values):
            result = client.write_register(i, value, unit=1)
            if result.isError():
                print(f"❌ Error writing register {i}: {result}")
            else:
                print(f"✅ Wrote {value} to register {i}")
        
        # Test 3: Read back the values
        print("\n3. Reading back updated values...")
        result = client.read_holding_registers(0, 5, unit=1)
        if not result.isError():
            print(f"Updated holding registers (0-4): {result.registers}")
            if result.registers == write_values:
                print("✅ Values match! Refresh should show these values.")
            else:
                print("❌ Values don't match!")
        else:
            print(f"❌ Error reading updated values: {result}")
        
        # Test 4: Test coils
        print("\n4. Testing coils...")
        coil_values = [True, False, True, False, True]
        for i, value in enumerate(coil_values):
            result = client.write_coil(i, value, unit=1)
            if result.isError():
                print(f"❌ Error writing coil {i}: {result}")
            else:
                print(f"✅ Wrote {value} to coil {i}")
        
        # Read back coils
        result = client.read_coils(0, 5, unit=1)
        if not result.isError():
            print(f"Updated coils (0-4): {result.bits[:5]}")
        
        print("\n" + "="*50)
        print("Register update test completed!")
        print("Now start the GUI and click 'Refresh' to see these values:")
        print("- Holding Registers 0-4: [100, 200, 300, 400, 500]")
        print("- Coils 0-4: [True, False, True, False, True]")
        print("="*50)
        
        # Keep server running for GUI testing
        print("\nServer will keep running for 60 seconds for GUI testing...")
        print("Start the GUI now and test the refresh button!")
        
        for i in range(60, 0, -1):
            print(f"\rTime remaining: {i} seconds", end="", flush=True)
            time.sleep(1)
        
        print("\nStopping server...")
        client.close()
        server.stop_server()
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Register Refresh Functionality Test")
    print("=" * 60)
    
    success = test_register_values()
    
    if success:
        print("\n✅ Test completed successfully!")
    else:
        print("\n❌ Test failed!")