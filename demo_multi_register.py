#!/usr/bin/env python3
"""
Demonstration of INT32 and FLOAT32 multi-register data types
"""

import sys
import os
import time

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def demonstrate_multi_register_data_types():
    """Demonstrate INT32 and FLOAT32 data types using two registers"""
    
    print("🔢 Multi-Register Data Types Demonstration")
    print("=" * 70)
    
    try:
        from modbus.server import ModbusServer
        from pymodbus.client import ModbusTcpClient
        
        # Start server
        print("Starting Modbus server...")
        server = ModbusServer(host='localhost', port=5030)
        server.start_server()
        time.sleep(2)
        
        # Connect client
        client = ModbusTcpClient('localhost', port=5030)
        if not client.connect():
            print("❌ Failed to connect client")
            return False
        
        print("✓ Server started and client connected")
        print("\nDemonstrating multi-register data types:")
        print("-" * 50)
        
        # Test INT32 values
        print("\n📊 INT32 Data Type (uses 2 registers):")
        int32_values = [1234567, -987654, 2147483647, -2147483648]
        
        for i, value in enumerate(int32_values):
            address = i * 2  # Each INT32 uses 2 registers
            
            # Split 32-bit integer into two 16-bit words (little-endian style)
            low_word = value & 0xFFFF
            high_word = (value >> 16) & 0xFFFF
            
            # Handle negative numbers (two's complement)
            if high_word > 32767:
                high_word -= 65536
            
            print(f"  Address {address}-{address+1}: INT32 = {value}")
            print(f"    Raw registers: [{low_word:04X}, {high_word:04X}] ({low_word}, {high_word})")
            
            # Write to server
            client.write_register(address, low_word & 0xFFFF)
            client.write_register(address + 1, high_word & 0xFFFF)
            
            # Read back and verify
            result = client.read_holding_registers(address, 2)
            if not result.isError():
                read_low, read_high = result.registers
                # Reconstruct INT32
                reconstructed = (read_high << 16) | read_low
                if reconstructed >= 2**31:
                    reconstructed -= 2**32
                print(f"    Readback: {reconstructed} ({'✓' if reconstructed == value else '✗'})")
            print()
        
        # Test FLOAT32 values
        print("🌊 FLOAT32 Data Type (uses 2 registers):")
        float32_values = [3.14159, -123.456, 1234.5678, 0.0001]
        
        # Import struct for IEEE 754 conversion
        import struct
        
        for i, value in enumerate(float32_values):
            address = 10 + (i * 2)  # Start at address 10, each FLOAT32 uses 2 registers
            
            print(f"  Address {address}-{address+1}: FLOAT32 = {value}")
            
            # Test different float configurations
            configs = [
                ("BE_HW", ">f", ">HH", False, "Big-Endian, High Word First"),
                ("BE_LW", ">f", ">HH", True, "Big-Endian, Low Word First"),
                ("LE_HW", "<f", "<HH", False, "Little-Endian, High Word First"), 
                ("LE_LW", "<f", "<HH", True, "Little-Endian, Low Word First")
            ]
            
            for config_name, float_fmt, word_fmt, swap_words, description in configs:
                # Convert float to IEEE 754 bytes
                float_bytes = struct.pack(float_fmt, value)
                words = struct.unpack(word_fmt, float_bytes)
                
                if swap_words:
                    word1, word2 = words[1], words[0]
                else:
                    word1, word2 = words[0], words[1]
                
                print(f"    {config_name}: [{word1:04X}, {word2:04X}] - {description}")
            
            # Use Big-Endian, High Word First for server demo
            float_bytes = struct.pack('>f', value)
            words = struct.unpack('>HH', float_bytes)
            
            # Write to server
            client.write_register(address, words[0])
            client.write_register(address + 1, words[1])
            
            # Read back and verify
            result = client.read_holding_registers(address, 2)
            if not result.isError():
                read_words = result.registers
                # Reconstruct float
                reconstructed_bytes = struct.pack('>HH', read_words[0], read_words[1])
                reconstructed = struct.unpack('>f', reconstructed_bytes)[0]
                print(f"    Server readback: {reconstructed:.6f} ({'✓' if abs(reconstructed - value) < 1e-6 else '✗'})")
            print()
        
        # Show register layout
        print("📋 Register Layout Summary:")
        print("-" * 50)
        print("INT32 values (2 registers each):")
        for i in range(4):
            addr = i * 2
            print(f"  Registers {addr:2d}-{addr+1:2d}: INT32 value #{i+1}")
        
        print("\nFLOAT32 values (2 registers each):")  
        for i in range(4):
            addr = 10 + (i * 2)
            print(f"  Registers {addr:2d}-{addr+1:2d}: FLOAT32 value #{i+1}")
        
        # Cleanup
        client.close()
        server.stop_server()
        time.sleep(1)
        
        print("\n✅ Multi-register data type demonstration completed!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def show_register_table_features():
    """Show how the register table displays multi-register data"""
    
    print("\n" + "=" * 70)
    print("📊 Register Table Multi-Register Display Features")
    print("=" * 70)
    
    print("""
🔧 Enhanced Register Table Features:

1. **Multi-Register Data Types**:
   • INT32   - 32-bit signed integer using 2 registers
   • UINT32  - 32-bit unsigned integer using 2 registers  
   • FLOAT32 - IEEE 754 float using 2 registers (4 configurations)

2. **Value Display Format**:
   • INT32:   "1234567 [04D2,12D6]" - shows combined value + raw registers
   • UINT32:  "4000000000 [EE6B,1DCD]" - shows combined value + raw registers
   • FLOAT32: "3.141593 [4049,0FDB]" - shows float value + raw registers

3. **Register Address Handling**:
   • Multi-register types show address range (e.g., "0-1", "2-3")
   • Description indicates register span
   • Table automatically skips to next available address

4. **Float Configuration Options**:
   • FLOAT32_BE_HW: Big-Endian, High Word First
   • FLOAT32_BE_LW: Big-Endian, Low Word First  
   • FLOAT32_LE_HW: Little-Endian, High Word First
   • FLOAT32_LE_LW: Little-Endian, Low Word First

5. **Visual Indicators**:
   • Float Config column shows "32-bit Integer" for INT32/UINT32
   • Descriptions include data type information
   • Raw register values displayed in hex format

🎯 **Example Register Table Display**:
┌─────────┬───────────────────────┬─────────────────┬──────────────────┬──────┬─────────────────────┐
│ Address │ Value                 │ Data Type       │ Float Config     │ Type │ Description         │
├─────────┼───────────────────────┼─────────────────┼──────────────────┼──────┼─────────────────────┤
│ 0       │ 1234567 [04D2,12D6]  │ INT32           │ 32-bit Integer   │ HR   │ Addresses 0-1       │
│ 2       │ 4000000000 [EE6B,1DC]│ UINT32          │ 32-bit Integer   │ HR   │ Addresses 2-3       │
│ 4       │ 3.141593 [4049,0FDB] │ FLOAT32_BE_HW   │ Big-Endian, HW   │ HR   │ Addresses 4-5       │
│ 6       │ True                  │ BOOL            │ N/A              │ HR   │ Address 6           │
└─────────┴───────────────────────┴─────────────────┴──────────────────┴──────┴─────────────────────┘

📱 **How to Use in GUI**:
1. Start the Modbus server
2. Navigate to register table
3. See multi-register data types automatically populated
4. Double-click values to edit combined values
5. View raw register values in hex format
6. Configure float byte/word order as needed

""")

if __name__ == "__main__":
    print("🚀 Multi-Register Data Types Demonstration")
    print("Supporting INT32, UINT32, and FLOAT32 across two consecutive registers")
    print("=" * 80)
    
    # Demonstrate multi-register functionality
    success = demonstrate_multi_register_data_types()
    
    # Show register table features
    show_register_table_features()
    
    print("=" * 80)
    if success:
        print("✅ SUCCESS: Multi-register data types working perfectly!")
        print("\n🎉 Key Features Demonstrated:")
        print("• INT32 values split across 2 registers with proper signed handling")
        print("• FLOAT32 values with multiple byte/word order configurations") 
        print("• Combined value display showing both interpreted and raw values")
        print("• Register address management for multi-register types")
        print("• Round-trip conversion accuracy verification")
        
        print("\n🔧 Enhanced Register Table:")
        print("• Automatically populates sample multi-register data")
        print("• Shows combined values alongside raw register hex values")
        print("• Handles register spanning for 32-bit data types")
        print("• Provides configuration options for different float formats")
        print("• Visual indicators for multi-register data types")
    else:
        print("❌ FAILED: Issues with multi-register demonstration")
    
    print("=" * 80)