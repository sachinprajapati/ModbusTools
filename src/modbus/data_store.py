from .memory_manager import ModbusMemoryManager, ModbusDataType, ModbusAddressMap
import struct
from typing import Dict, List, Any, Union, Optional


class DataStore:
    """Legacy DataStore for backward compatibility"""
    
    def __init__(self):
        self.registers = {}

    def set_register(self, address, value):
        self.registers[address] = value

    def get_register(self, address):
        return self.registers.get(address, None)

    def get_all_registers(self):
        return self.registers

    def clear_registers(self):
        self.registers.clear()


class EnhancedModbusDataStore:
    """
    Enhanced Modbus Data Store implementing proper Modbus memory layout
    Maintains separate data tables for each Modbus data type
    """
    
    def __init__(self):
        print("🏗️ Initializing Enhanced Modbus Data Store...")
        
        # Initialize memory manager with proper Modbus data tables
        self.memory = ModbusMemoryManager()
        
        # Float configurations for multi-register data types
        self.float_configs = {
            'BE_HW': {'name': 'Big Endian, High Word First', 'byte_order': '>', 'word_order': 'HW'},
            'BE_LW': {'name': 'Big Endian, Low Word First', 'byte_order': '>', 'word_order': 'LW'},
            'LE_HW': {'name': 'Little Endian, High Word First', 'byte_order': '<', 'word_order': 'HW'},
            'LE_LW': {'name': 'Little Endian, Low Word First', 'byte_order': '<', 'word_order': 'LW'}
        }
        
        print("✅ Enhanced Modbus Data Store initialized")
    
    def set_register(self, address: int, value: Any, data_type: str = "UINT16"):
        """
        Set register value with support for multi-register data types
        Maintains backward compatibility while supporting Modbus specification
        """
        try:
            # Handle multi-register data types
            if data_type == "FLOAT32":
                return self._set_float32_register(address, value)
            elif data_type == "INT32":
                return self._set_int32_register(address, value)
            elif data_type == "UINT32":
                return self._set_uint32_register(address, value)
            else:
                # Standard 16-bit register
                int_value = int(value) if value is not None else 0
                return self.memory.write_holding_registers(address, [int_value])
                
        except Exception as e:
            print(f"❌ Error setting register {address}: {e}")
            return False
    
    def get_register(self, address: int, data_type: str = "UINT16"):
        """
        Get register value with support for multi-register data types
        """
        try:
            if data_type == "FLOAT32":
                return self._get_float32_register(address)
            elif data_type == "INT32":
                return self._get_int32_register(address)
            elif data_type == "UINT32":
                return self._get_uint32_register(address)
            else:
                # Standard 16-bit register
                values = self.memory.read_holding_registers(address, 1)
                return values[0] if values else 0
                
        except Exception as e:
            print(f"❌ Error getting register {address}: {e}")
            return 0
    
    def _set_float32_register(self, address: int, value: float, config: str = 'BE_HW') -> bool:
        """Set FLOAT32 value across two consecutive registers"""
        try:
            float_val = float(value)
            config_info = self.float_configs[config]
            
            # Pack float to bytes
            packed_bytes = struct.pack(f"{config_info['byte_order']}f", float_val)
            
            # Extract two 16-bit words
            word1 = struct.unpack('>H', packed_bytes[0:2])[0]
            word2 = struct.unpack('>H', packed_bytes[2:4])[0]
            
            # Apply word order
            if config_info['word_order'] == 'HW':  # High Word first
                values = [word1, word2]
            else:  # Low Word first
                values = [word2, word1]
            
            return self.memory.write_holding_registers(address, values)
            
        except Exception as e:
            print(f"❌ Error setting FLOAT32 at {address}: {e}")
            return False
    
    def _get_float32_register(self, address: int, config: str = 'BE_HW') -> float:
        """Get FLOAT32 value from two consecutive registers"""
        try:
            values = self.memory.read_holding_registers(address, 2)
            config_info = self.float_configs[config]
            
            # Apply word order
            if config_info['word_order'] == 'HW':  # High Word first
                word1, word2 = values[0], values[1]
            else:  # Low Word first
                word1, word2 = values[1], values[0]
            
            # Pack to bytes and unpack as float
            packed_bytes = struct.pack('>HH', word1, word2)
            return struct.unpack(f"{config_info['byte_order']}f", packed_bytes)[0]
            
        except Exception as e:
            print(f"❌ Error getting FLOAT32 at {address}: {e}")
            return 0.0
    
    def _set_int32_register(self, address: int, value: int) -> bool:
        """Set INT32 value across two consecutive registers"""
        try:
            int_val = max(-2147483648, min(2147483647, int(value)))  # INT32 range
            
            # Pack as big-endian INT32 and split into two 16-bit words
            packed_bytes = struct.pack('>i', int_val)
            word1 = struct.unpack('>H', packed_bytes[0:2])[0]  # High word
            word2 = struct.unpack('>H', packed_bytes[2:4])[0]  # Low word
            
            return self.memory.write_holding_registers(address, [word1, word2])
            
        except Exception as e:
            print(f"❌ Error setting INT32 at {address}: {e}")
            return False
    
    def _get_int32_register(self, address: int) -> int:
        """Get INT32 value from two consecutive registers"""
        try:
            values = self.memory.read_holding_registers(address, 2)
            # Pack as big-endian and unpack as INT32
            packed_bytes = struct.pack('>HH', values[0], values[1])
            return struct.unpack('>i', packed_bytes)[0]
            
        except Exception as e:
            print(f"❌ Error getting INT32 at {address}: {e}")
            return 0
    
    def _set_uint32_register(self, address: int, value: int) -> bool:
        """Set UINT32 value across two consecutive registers"""
        try:
            uint_val = max(0, min(4294967295, int(value)))  # UINT32 range
            
            # Pack as big-endian UINT32 and split into two 16-bit words
            packed_bytes = struct.pack('>I', uint_val)
            word1 = struct.unpack('>H', packed_bytes[0:2])[0]  # High word
            word2 = struct.unpack('>H', packed_bytes[2:4])[0]  # Low word
            
            return self.memory.write_holding_registers(address, [word1, word2])
            
        except Exception as e:
            print(f"❌ Error setting UINT32 at {address}: {e}")
            return False
    
    def _get_uint32_register(self, address: int) -> int:
        """Get UINT32 value from two consecutive registers"""
        try:
            values = self.memory.read_holding_registers(address, 2)
            # Pack as big-endian and unpack as UINT32
            packed_bytes = struct.pack('>HH', values[0], values[1])
            return struct.unpack('>I', packed_bytes)[0]
            
        except Exception as e:
            print(f"❌ Error getting UINT32 at {address}: {e}")
            return 0
    
    def get_all_registers(self) -> Dict[int, Any]:
        """Get all holding registers for backward compatibility"""
        stats = self.memory.get_memory_statistics()
        return {
            'holding_registers': stats['holding_registers'],
            'memory_layout': stats['address_mapping']
        }
    
    def clear_registers(self):
        """Clear all writable data tables"""
        try:
            self.memory.coils.clear()
            self.memory.holding_registers.clear()
            print("🧹 All writable registers cleared")
        except Exception as e:
            print(f"❌ Error clearing registers: {e}")
    
    # Modbus-specific data access methods
    def read_coils(self, address: int, count: int) -> List[bool]:
        """Read coils using zero-based addressing"""
        return self.memory.read_coils(address, count)
    
    def write_coils(self, address: int, values: List[bool]) -> bool:
        """Write coils using zero-based addressing"""
        return self.memory.write_coils(address, values)
    
    def read_discrete_inputs(self, address: int, count: int) -> List[bool]:
        """Read discrete inputs using zero-based addressing"""
        return self.memory.read_discrete_inputs(address, count)
    
    def read_input_registers(self, address: int, count: int) -> List[int]:
        """Read input registers using zero-based addressing"""
        return self.memory.read_input_registers(address, count)
    
    def read_holding_registers(self, address: int, count: int) -> List[int]:
        """Read holding registers using zero-based addressing"""
        return self.memory.read_holding_registers(address, count)
    
    def write_holding_registers(self, address: int, values: List[int]) -> bool:
        """Write holding registers using zero-based addressing"""
        return self.memory.write_holding_registers(address, values)
    
    def simulate_discrete_input(self, address: int, value: bool):
        """Simulate discrete input for testing"""
        self.memory.discrete_inputs.simulate_input(address, value)
    
    def simulate_input_register(self, address: int, value: int):
        """Simulate input register for testing"""
        self.memory.input_registers.simulate_input(address, value)
    
    def get_memory_statistics(self) -> Dict[str, Any]:
        """Get comprehensive memory statistics"""
        return self.memory.get_memory_statistics()
    
    def print_memory_layout(self):
        """Print the complete Modbus memory layout"""
        self.memory.print_memory_layout()