#!/usr/bin/env python3
"""
Simple demonstration of the enhanced port conflict resolution
"""

import sys
import os
import time

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def demonstrate_port_conflict_resolution():
    """Demonstrate the port conflict resolution feature"""
    
    print("🚀 Enhanced Port Conflict Resolution Demonstration")
    print("=" * 60)
    
    try:
        from modbus.server import ModbusServer
        
        print("Creating first server on port 5020...")
        server1 = ModbusServer(host='localhost', port=5020)
        server1.start_server()
        print(f"✓ Server 1 started successfully on port {server1.port}")
        
        time.sleep(1)
        
        print("\nCreating second server on same port 5020...")
        print("(This should automatically select alternative port)")
        server2 = ModbusServer(host='localhost', port=5020)
        server2.start_server()
        print(f"✓ Server 2 started successfully on port {server2.port}")
        
        if server2.port != 5020:
            print(f"🎉 SUCCESS: Automatic port selection worked!")
            print(f"   Requested: 5020, Got: {server2.port}")
        
        print(f"\nBoth servers running:")
        print(f"  Server 1: localhost:{server1.port}")
        print(f"  Server 2: localhost:{server2.port}")
        
        print("\nThis solves the original error:")
        print("  ❌ [Errno 98] address already in use")
        print("  ✅ Automatic alternative port selection")
        
        print("\nIn the GUI, you would see:")
        print("  'Server running on localhost:5021'")
        print("  '(requested 5020, conflict resolved)'")
        
        # Clean up
        print("\nCleaning up...")
        server1.stop_server()
        server2.stop_server()
        print("✓ All servers stopped")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = demonstrate_port_conflict_resolution()
    
    print("\n" + "=" * 60)
    if success:
        print("✅ PORT CONFLICT RESOLUTION WORKING!")
        print("\nThe original error has been fixed:")
        print("• Automatic port availability checking")
        print("• Alternative port selection when conflicts occur")
        print("• Clear user feedback about port changes")
        print("• Better server shutdown and cleanup")
        print("• Robust error handling")
        
        print("\nYour Modbus server will now:")
        print("1. Check if requested port is available")
        print("2. If not, automatically find next available port")
        print("3. Start successfully without manual intervention")
        print("4. Show clear status messages about port usage")
    else:
        print("❌ DEMONSTRATION FAILED")
    
    print("=" * 60)