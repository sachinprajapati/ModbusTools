#!/usr/bin/env python3
"""
Comprehensive Modbus Function Code Test
Tests all required function codes: 01, 02, 03, 04, 05, 06, 15, 16

This test validates that the Modbus TCP simulator properly handles all 
standard function codes as specified.
"""

import time
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from pymodbus.client import ModbusTcpClient
from modbus.server import ModbusServer

def test_all_function_codes():
    """Test all required Modbus function codes"""
    print("🧪 COMPREHENSIVE MODBUS FUNCTION CODE TEST")
    print("=" * 60)
    
    # Start server
    print("🚀 Starting Modbus TCP Server...")
    server_config = {
        'slave_id': 1,
        'holding_registers': {'start': 0, 'count': 100},
        'input_registers': {'start': 0, 'count': 100},
        'coils': {'start': 0, 'count': 100},
        'discrete_inputs': {'start': 0, 'count': 100}
    }
    
    server = ModbusServer('localhost', 5020, server_config)
    server.start_server()
    time.sleep(2)  # Wait for server to start
    
    # Connect client
    print("🔌 Connecting Modbus TCP Client...")
    client = ModbusTcpClient('localhost', port=5020)
    
    if not client.connect():
        print("❌ Failed to connect to Modbus server")
        server.stop_server()
        return False
    
    print("✅ Connected to server successfully")
    
    test_results = {
        "FC01": False, "FC02": False, "FC03": False, "FC04": False,
        "FC05": False, "FC06": False, "FC15": False, "FC16": False
    }
    
    try:
        # Test FC 03 - Read Holding Registers
        print("\\n📖 Testing FC 03 - Read Holding Registers...")
        result = client.read_holding_registers(0, 10, unit=1)
        if not result.isError():
            print(f"✅ FC 03 SUCCESS: Read {len(result.registers)} holding registers")
            test_results["FC03"] = True
        else:
            print(f"❌ FC 03 FAILED: {result}")
            
        # Test FC 04 - Read Input Registers  
        print("\\n📖 Testing FC 04 - Read Input Registers...")
        result = client.read_input_registers(0, 10, unit=1)
        if not result.isError():
            print(f"✅ FC 04 SUCCESS: Read {len(result.registers)} input registers")
            test_results["FC04"] = True
        else:
            print(f"❌ FC 04 FAILED: {result}")
            
        # Test FC 01 - Read Coils
        print("\\n📖 Testing FC 01 - Read Coils...")
        result = client.read_coils(0, 10, unit=1)
        if not result.isError():
            print(f"✅ FC 01 SUCCESS: Read {len(result.bits)} coils")
            test_results["FC01"] = True
        else:
            print(f"❌ FC 01 FAILED: {result}")
            
        # Test FC 02 - Read Discrete Inputs
        print("\\n📖 Testing FC 02 - Read Discrete Inputs...")
        result = client.read_discrete_inputs(0, 10, unit=1)
        if not result.isError():
            print(f"✅ FC 02 SUCCESS: Read {len(result.bits)} discrete inputs")
            test_results["FC02"] = True
        else:
            print(f"❌ FC 02 FAILED: {result}")
            
        # Test FC 06 - Write Single Register
        print("\\n✍️ Testing FC 06 - Write Single Register...")
        result = client.write_register(5, 12345, unit=1)
        if not result.isError():
            # Verify write
            verify = client.read_holding_registers(5, 1, unit=1)
            if not verify.isError() and verify.registers[0] == 12345:
                print("✅ FC 06 SUCCESS: Wrote and verified single register")
                test_results["FC06"] = True
            else:
                print("❌ FC 06 FAILED: Write successful but verification failed")
        else:
            print(f"❌ FC 06 FAILED: {result}")
            
        # Test FC 05 - Write Single Coil
        print("\\n✍️ Testing FC 05 - Write Single Coil...")
        result = client.write_coil(5, True, unit=1)
        if not result.isError():
            # Verify write
            verify = client.read_coils(5, 1, unit=1)
            if not verify.isError() and verify.bits[0] == True:
                print("✅ FC 05 SUCCESS: Wrote and verified single coil")
                test_results["FC05"] = True
            else:
                print("❌ FC 05 FAILED: Write successful but verification failed")
        else:
            print(f"❌ FC 05 FAILED: {result}")
            
        # Test FC 16 - Write Multiple Registers
        print("\\n✍️ Testing FC 16 - Write Multiple Registers...")
        test_values = [100, 200, 300, 400, 500]
        result = client.write_registers(10, test_values, unit=1)
        if not result.isError():
            # Verify write
            verify = client.read_holding_registers(10, 5, unit=1)
            if not verify.isError() and list(verify.registers) == test_values:
                print("✅ FC 16 SUCCESS: Wrote and verified multiple registers")
                test_results["FC16"] = True
            else:
                print("❌ FC 16 FAILED: Write successful but verification failed")
        else:
            print(f"❌ FC 16 FAILED: {result}")
            
        # Test FC 15 - Write Multiple Coils
        print("\\n✍️ Testing FC 15 - Write Multiple Coils...")
        test_coil_values = [True, False, True, False, True]
        result = client.write_coils(10, test_coil_values, unit=1)
        if not result.isError():
            # Verify write
            verify = client.read_coils(10, 5, unit=1)
            if not verify.isError() and list(verify.bits[:5]) == test_coil_values:
                print("✅ FC 15 SUCCESS: Wrote and verified multiple coils")
                test_results["FC15"] = True
            else:
                print("❌ FC 15 FAILED: Write successful but verification failed")
        else:
            print(f"❌ FC 15 FAILED: {result}")
            
    except Exception as e:
        print(f"❌ Test error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Cleanup
        client.close()
        server.stop_server()
        time.sleep(1)
    
    # Results summary
    print("\\n" + "=" * 60)
    print("📊 FUNCTION CODE TEST RESULTS:")
    print("=" * 60)
    
    passed_count = 0
    for fc, passed in test_results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        fc_name = {
            "FC01": "Read Coils",
            "FC02": "Read Discrete Inputs", 
            "FC03": "Read Holding Registers",
            "FC04": "Read Input Registers",
            "FC05": "Write Single Coil",
            "FC06": "Write Single Register",
            "FC15": "Write Multiple Coils", 
            "FC16": "Write Multiple Registers"
        }
        print(f"{status} {fc} - {fc_name[fc]}")
        if passed:
            passed_count += 1
    
    print("=" * 60)
    print(f"📈 OVERALL RESULT: {passed_count}/8 function codes passed")
    
    if passed_count == 8:
        print("🎉 ALL FUNCTION CODES WORKING CORRECTLY!")
        return True
    else:
        print("⚠️ Some function codes failed - check implementation")
        return False

def demonstrate_function_code_mapping():
    """Demonstrate the function code to operation mapping"""
    print("\\n🗺️ MODBUS FUNCTION CODE MAPPING:")
    print("=" * 50)
    
    mappings = [
        ("01", "Read Coils", "Read 1-2000 coil status"),
        ("02", "Read Discrete Inputs", "Read 1-2000 discrete input status"), 
        ("03", "Read Holding Registers", "Read 1-125 holding register values"),
        ("04", "Read Input Registers", "Read 1-125 input register values"),
        ("05", "Write Single Coil", "Write single coil ON/OFF"),
        ("06", "Write Single Register", "Write single 16-bit register"),
        ("15", "Write Multiple Coils", "Write 1-1968 coils"),
        ("16", "Write Multiple Registers", "Write 1-123 registers")
    ]
    
    for code, name, description in mappings:
        print(f"FC {code}: {name:<25} - {description}")
    
    print("=" * 50)

if __name__ == "__main__":
    demonstrate_function_code_mapping()
    
    success = test_all_function_codes()
    
    if success:
        print("\\n🏆 Modbus TCP Simulator fully supports all required function codes!")
        sys.exit(0)
    else:
        print("\\n💥 Some function codes are not working properly!")
        sys.exit(1)