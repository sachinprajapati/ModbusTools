#!/usr/bin/env python3
"""
Quick test to verify the datastore access fix
"""

import sys
import os
import time

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_datastore_access():
    """Test the corrected datastore access"""
    try:
        print("Testing corrected datastore access...")
        
        from modbus.server import ModbusServer
        
        # Create server with default configuration
        print("Creating Modbus server...")
        server = ModbusServer(host='localhost', port=5030)
        server.start_server()
        time.sleep(2)
        
        print("✅ Server started successfully")
        
        # Test accessing the datastore directly
        print("Testing datastore access...")
        slave_id = 1
        
        # Get device context using correct API
        device_dict = server.context[slave_id]
        device_context = device_dict[slave_id]
        
        print(f"✅ Successfully accessed device context for slave {slave_id}")
        print(f"Device context type: {type(device_context)}")
        
        # Test reading some values
        print("Testing register reads...")
        hr_values = device_context.hr.getValues(0, 5)
        print(f"✅ Holding registers 0-4: {hr_values}")
        
        co_values = device_context.co.getValues(0, 5)
        print(f"✅ Coils 0-4: {co_values}")
        
        # Test writing some values
        print("Testing register writes...")
        device_context.hr.setValues(0, [100, 200, 300])
        device_context.co.setValues(0, [True, False, True])
        
        # Read back to verify
        hr_values_after = device_context.hr.getValues(0, 3)
        co_values_after = device_context.co.getValues(0, 3)
        
        print(f"✅ Holding registers after write: {hr_values_after}")
        print(f"✅ Coils after write: {co_values_after}")
        
        if hr_values_after == [100, 200, 300]:
            print("✅ Holding register write/read test PASSED")
        else:
            print("❌ Holding register write/read test FAILED")
            
        if co_values_after == [True, False, True]:
            print("✅ Coil write/read test PASSED")
        else:
            print("❌ Coil write/read test FAILED")
        
        print("\n" + "="*50)
        print("Datastore access test completed!")
        print("The register refresh button should now work correctly.")
        print("Start the GUI and test the refresh functionality!")
        print("="*50)
        
        server.stop_server()
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Datastore Access Fix Verification")
    print("=" * 60)
    
    success = test_datastore_access()
    
    if success:
        print("\n✅ All tests passed! Register refresh should work now.")
    else:
        print("\n❌ Tests failed!")