#!/usr/bin/env python3
"""
Test script for enhanced register table with data types and value editing
"""

import sys
import os
import time

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_enhanced_register_table():
    """Test the enhanced register table functionality"""
    try:
        print("Testing enhanced register table with data types...")
        
        from modbus.server import ModbusServer
        from pymodbus.client.tcp import ModbusTcpClient
        
        # Start server with default configuration
        print("Starting Modbus server...")
        server = ModbusServer(host='localhost', port=5040)
        server.start_server()
        time.sleep(2)
        
        # Connect client to test different data types
        print("Connecting client...")
        client = ModbusTcpClient('localhost', port=5040)
        connection = client.connect()
        
        if not connection:
            print("❌ Failed to connect client")
            return False
        
        print("✅ Client connected successfully")
        
        # Test different data types
        print("\n1. Testing INT16 values...")
        test_values_int16 = [100, -200, 32767, -32768]
        for i, value in enumerate(test_values_int16):
            result = client.write_register(i, value, unit=1)
            if result.isError():
                print(f"❌ Error writing INT16 {value} to register {i}")
            else:
                print(f"✅ Wrote INT16 {value} to register {i}")
        
        # Read back INT16 values
        result = client.read_holding_registers(0, 4, unit=1)
        if not result.isError():
            print(f"INT16 values: {result.registers}")
        
        print("\n2. Testing UINT16 values...")
        test_values_uint16 = [0, 100, 65535, 32768]
        for i, value in enumerate(test_values_uint16):
            result = client.write_register(i + 10, value, unit=1)
            if result.isError():
                print(f"❌ Error writing UINT16 {value} to register {i + 10}")
            else:
                print(f"✅ Wrote UINT16 {value} to register {i + 10}")
        
        print("\n3. Testing Boolean coils...")
        test_coils = [True, False, True, False, True]
        for i, value in enumerate(test_coils):
            result = client.write_coil(i, value, unit=1)
            if result.isError():
                print(f"❌ Error writing coil {value} to address {i}")
            else:
                print(f"✅ Wrote coil {value} to address {i}")
        
        # Read back coils
        result = client.read_coils(0, 5, unit=1)
        if not result.isError():
            print(f"Coil values: {result.bits[:5]}")
        
        print("\n" + "="*60)
        print("Enhanced Register Table Test Completed!")
        print("Now start the GUI and test the following features:")
        print("1. Double-click on Value column to get data type-specific editors")
        print("2. Double-click on Data Type column to change data types")
        print("3. Test different data types: INT16, UINT16, INT32, FLOAT32, BOOL, STRING")
        print("4. Verify values are validated based on data type")
        print("5. Check that changes are written back to server")
        print("="*60)
        
        client.close()
        server.stop_server()
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 70)
    print("Enhanced Register Table Functionality Test")
    print("=" * 70)
    
    success = test_enhanced_register_table()
    
    if success:
        print("\n✅ Test completed successfully!")
        print("Start the GUI to test the enhanced register table features!")
    else:
        print("\n❌ Test failed!")