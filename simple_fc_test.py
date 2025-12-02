#!/usr/bin/env python3
"""
Simple Modbus Function Code Test
Tests basic function code operations without complex API calls
"""

import time
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from pymodbus.client import ModbusTcpClient
from modbus.server import ModbusServer

def simple_function_code_test():
    """Simple test to verify function codes work"""
    print("🔧 SIMPLE MODBUS FUNCTION CODE TEST")
    print("=" * 50)
    
    # Start server
    server_config = {
        'slave_id': 1,
        'holding_registers': {'start': 0, 'count': 50},
        'input_registers': {'start': 0, 'count': 50},
        'coils': {'start': 0, 'count': 50},
        'discrete_inputs': {'start': 0, 'count': 50}
    }
    
    server = ModbusServer('localhost', 5021, server_config)
    server.start_server()
    time.sleep(2)
    
    # Test client connection
    client = ModbusTcpClient('localhost', port=5021)
    
    if client.connect():
        print("✅ Server and client connected successfully")
        
        try:
            # Test basic read operations (without unit/slave parameter)
            print("\\n📖 Testing basic read operations...")
            
            # FC 03 - Read holding registers
            result = client.read_holding_registers(0, 5)
            if hasattr(result, 'registers'):
                print("✅ FC 03 (Read Holding Registers) - Working")
            else:
                print("❌ FC 03 failed")
            
            # FC 01 - Read coils  
            result = client.read_coils(0, 5)
            if hasattr(result, 'bits'):
                print("✅ FC 01 (Read Coils) - Working")
            else:
                print("❌ FC 01 failed")
                
            # Test basic write operations
            print("\\n✍️ Testing basic write operations...")
            
            # FC 06 - Write single register
            result = client.write_register(1, 123)
            if not result.isError():
                print("✅ FC 06 (Write Single Register) - Working")
            else:
                print("❌ FC 06 failed")
                
            # FC 05 - Write single coil
            result = client.write_coil(1, True)
            if not result.isError():
                print("✅ FC 05 (Write Single Coil) - Working") 
            else:
                print("❌ FC 05 failed")
                
        except Exception as e:
            print(f"Test error: {e}")
            
        client.close()
    else:
        print("❌ Failed to connect to server")
    
    server.stop_server()
    time.sleep(1)
    
    print("\\n🏁 Simple test completed!")

if __name__ == "__main__":
    simple_function_code_test()