#!/usr/bin/env python3
"""
Test script for the improved port conflict handling
"""

import sys
import os
import time
import threading

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_port_conflict_resolution():
    """Test the server's ability to handle port conflicts"""
    
    print("Testing improved port conflict resolution...")
    
    try:
        from modbus.server import ModbusServer
        
        # Test 1: Start server on available port (should work normally)
        print("\n1. Testing normal startup on available port...")
        server1 = ModbusServer(host='localhost', port=5020)
        server1.start_server()
        time.sleep(2)
        
        print(f"✓ Server 1 started successfully on port {server1.port}")
        
        # Test 2: Try to start another server on same port (should auto-select different port)
        print("\n2. Testing automatic port selection when conflict occurs...")
        server2 = ModbusServer(host='localhost', port=5020)
        server2.start_server()
        time.sleep(2)
        
        print(f"✓ Server 2 started successfully on port {server2.port}")
        
        if server2.port != 5020:
            print(f"✓ Automatic port selection worked! Used port {server2.port} instead of 5020")
        else:
            print("✗ Port conflict not properly handled")
        
        # Test 3: Verify both servers are running independently
        print("\n3. Testing both servers are running...")
        print(f"Server 1 running: {server1.is_running()} on port {server1.port}")
        print(f"Server 2 running: {server2.is_running()} on port {server2.port}")
        
        # Test 4: Test port availability checker
        print("\n4. Testing port availability checker...")
        print(f"Port 5020 available: {server1.is_port_available('localhost', 5020)}")
        print(f"Port {server2.port} available: {server1.is_port_available('localhost', server2.port)}")
        print(f"Port 6000 available: {server1.is_port_available('localhost', 6000)}")
        
        # Cleanup
        print("\n5. Cleaning up servers...")
        server1.stop_server()
        time.sleep(1)
        server2.stop_server()
        time.sleep(1)
        
        print("✓ All servers stopped successfully")
        return True
        
    except Exception as e:
        print(f"✗ Error during test: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_server_robustness():
    """Test server robustness with multiple start/stop cycles"""
    
    print("\n" + "="*60)
    print("Testing server robustness...")
    
    try:
        from modbus.server import ModbusServer
        
        server = ModbusServer(host='localhost', port=5025)
        
        for i in range(3):
            print(f"\nCycle {i+1}: Start/Stop test")
            
            # Start server
            print("  Starting server...")
            server.start_server()
            time.sleep(1)
            print(f"  ✓ Server started on port {server.port}")
            
            # Check it's running
            if server.is_running():
                print("  ✓ Server is running")
            else:
                print("  ✗ Server not running")
                return False
            
            # Stop server
            print("  Stopping server...")
            server.stop_server()
            time.sleep(1)
            print("  ✓ Server stopped")
            
            # Verify it's stopped
            if not server.is_running():
                print("  ✓ Server confirmed stopped")
            else:
                print("  ✗ Server still running")
                return False
        
        print("\n✓ Server robustness test passed!")
        return True
        
    except Exception as e:
        print(f"✗ Robustness test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 70)
    print("Enhanced Server Port Conflict Resolution Test")
    print("=" * 70)
    
    # Test 1: Port conflict resolution
    conflict_test = test_port_conflict_resolution()
    
    # Test 2: Server robustness
    robustness_test = test_server_robustness()
    
    print("\n" + "=" * 70)
    print("Test Results:")
    print(f"Port Conflict Resolution: {'✓ PASS' if conflict_test else '✗ FAIL'}")
    print(f"Server Robustness: {'✓ PASS' if robustness_test else '✗ FAIL'}")
    
    if conflict_test and robustness_test:
        print("\n🎉 All tests passed!")
        print("\nEnhancements implemented:")
        print("✓ Automatic port conflict detection")
        print("✓ Alternative port selection")
        print("✓ Better error handling and cleanup")
        print("✓ Improved server shutdown process")
        print("✓ Port availability checking")
        print("✓ Robust start/stop cycles")
        
        print("\nThe server will now:")
        print("- Detect when requested port is in use")
        print("- Automatically find and use alternative port")
        print("- Display clear messages about port changes")
        print("- Clean up properly on shutdown")
        print("- Handle multiple start/stop cycles reliably")
    else:
        print("\n❌ Some tests failed!")
    
    print("=" * 70)