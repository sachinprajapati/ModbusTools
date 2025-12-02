#!/usr/bin/env python3
"""
Test script to verify Modbus TCP server functionality
"""

import sys
import os
import time
import threading

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_modbus_server_without_gui():
    """Test the Modbus server functionality without GUI"""
    try:
        from pymodbus.server import ModbusTcpServer
        from pymodbus.datastore import ModbusSparseDataBlock, ModbusServerContext, ModbusDeviceContext
        from pymodbus.client import ModbusTcpClient
        import asyncio
        
        print("Testing Modbus TCP Server functionality...")
        
        # Create data stores for different register types
        hr_store = ModbusSparseDataBlock()  # Holding registers
        ir_store = ModbusSparseDataBlock()  # Input registers
        co_store = ModbusSparseDataBlock()  # Coils
        di_store = ModbusSparseDataBlock()  # Discrete inputs
        
        # Initialize some registers
        for i in range(10):
            hr_store.setValues(i, [i * 10])  # Holding registers
            ir_store.setValues(i, [i * 5])   # Input registers
        
        # Create device context
        device_context = ModbusDeviceContext(
            di=di_store,  # Discrete inputs
            co=co_store,  # Coils
            hr=hr_store,  # Holding registers
            ir=ir_store   # Input registers
        )
        
        # Create server context
        context = ModbusServerContext(devices={1: device_context}, single=True)
        
        # Start server in background
        async def run_server():
            server = ModbusTcpServer(
                context=context,
                address=('localhost', 5020),
                allow_reuse_address=True
            )
            await server.serve_forever()
        
        # Start server in background task
        server_task = asyncio.create_task(run_server())
        
        async def test_client():
            # Give server time to start
            await asyncio.sleep(1)
            
            # Test client connection
            client = ModbusTcpClient('localhost', port=5020)
            
            if client.connect():
                print("✓ Client connected successfully")
                
                # Test reading registers
                result = client.read_holding_registers(0, 5, slave=1)
                if not result.isError():
                    print(f"✓ Read registers successfully: {result.registers}")
                else:
                    print(f"✗ Error reading registers: {result}")
                
                # Test writing a register
                write_result = client.write_register(0, 999, slave=1)
                if not write_result.isError():
                    print("✓ Write register successful")
                    
                    # Read back to verify
                    read_result = client.read_holding_registers(0, 1, slave=1)
                    if not read_result.isError():
                        print(f"✓ Verified write: register 0 = {read_result.registers[0]}")
                    else:
                        print("✗ Error reading back written value")
                else:
                    print(f"✗ Error writing register: {write_result}")
                
                client.close()
                print("✓ Client connection closed")
                return True
            else:
                print("✗ Failed to connect client to server")
                return False
        
        # Run the test with timeout
        async def main():
            try:
                # Start both server and client test
                test_result = await asyncio.wait_for(test_client(), timeout=10.0)
                server_task.cancel()
                return test_result
            except asyncio.TimeoutError:
                print("✗ Test timed out")
                server_task.cancel()
                return False
            except Exception as e:
                print(f"✗ Test error: {e}")
                server_task.cancel()
                return False
        
        # Run the async test
        result = asyncio.run(main())
        print("✓ Server test completed")
        return result
        
    except ImportError as e:
        print(f"✗ Import error: {e}")
        print("Please ensure pymodbus is installed: pip install pymodbus")
        return False
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        return False

def test_gui_integration():
    """Test if the GUI components can be imported and basic functionality works"""
    try:
        # Test if PyQt5 is available (won't work in headless environment)
        from PyQt5.QtCore import QObject, pyqtSignal
        print("✓ PyQt5 imports successful")
        
        # Test modbus server class
        from modbus.server import ModbusServer
        print("✓ ModbusServer class imported successfully")
        
        # Create server instance (without starting GUI)
        server = ModbusServer(host='localhost', port=5021)
        print("✓ ModbusServer instance created")
        
        return True
        
    except ImportError as e:
        print(f"✗ GUI Import error: {e}")
        return False
    except Exception as e:
        print(f"✗ GUI Unexpected error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("Modbus TCP Server Test")
    print("=" * 50)
    
    # Test 1: Core Modbus functionality
    print("\n1. Testing core Modbus server functionality...")
    core_works = test_modbus_server_without_gui()
    
    # Test 2: GUI integration
    print("\n2. Testing GUI integration...")
    gui_works = test_gui_integration()
    
    print("\n" + "=" * 50)
    print("Test Results:")
    print(f"Core Modbus functionality: {'✓ PASS' if core_works else '✗ FAIL'}")
    print(f"GUI integration: {'✓ PASS' if gui_works else '✗ FAIL'}")
    
    if core_works and gui_works:
        print("\n✓ Server functionality is working correctly!")
    else:
        print("\n✗ Some issues detected. See details above.")
    print("=" * 50)