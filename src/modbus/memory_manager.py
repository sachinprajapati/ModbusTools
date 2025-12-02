"""
Modbus Data Model & Memory Layout
=================================

Implements Modbus specification-compliant data tables with proper addressing:

- Coils (0x00001-0x09999): Boolean values (Read/Write)
- Discrete Inputs (0x10001-0x19999): Boolean values (Read Only)
- Input Registers (0x30001-0x39999): 16-bit integers (Read Only)
- Holding Registers (0x40001-0x49999): 16-bit integers (Read/Write)

Each data table maintains address offsets and provides efficient access methods.
"""

import threading
from typing import Dict, List, Optional, Union, Any
from enum import IntEnum


class ModbusDataType(IntEnum):
    """Modbus data types with their address ranges"""
    COILS = 1
    DISCRETE_INPUTS = 2
    INPUT_REGISTERS = 3
    HOLDING_REGISTERS = 4


class ModbusAddressMap:
    """Modbus address mapping following the specification"""
    
    # Address ranges as per Modbus specification
    COIL_BASE = 1                   # Coils: 000001-009999
    DISCRETE_INPUT_BASE = 100001    # Discrete Inputs: 100001-199999
    INPUT_REGISTER_BASE = 300001    # Input Registers: 300001-399999
    HOLDING_REGISTER_BASE = 400001  # Holding Registers: 400001-499999
    
    # Maximum counts per data type
    MAX_COILS = 9999
    MAX_DISCRETE_INPUTS = 9999
    MAX_INPUT_REGISTERS = 9999
    MAX_HOLDING_REGISTERS = 9999
    
    @classmethod
    def get_data_type(cls, address: int) -> Optional[ModbusDataType]:
        """Determine data type from Modbus address"""
        if cls.COIL_BASE <= address <= cls.COIL_BASE + cls.MAX_COILS - 1:
            return ModbusDataType.COILS
        elif cls.DISCRETE_INPUT_BASE <= address <= cls.DISCRETE_INPUT_BASE + cls.MAX_DISCRETE_INPUTS - 1:
            return ModbusDataType.DISCRETE_INPUTS
        elif cls.INPUT_REGISTER_BASE <= address <= cls.INPUT_REGISTER_BASE + cls.MAX_INPUT_REGISTERS - 1:
            return ModbusDataType.INPUT_REGISTERS
        elif cls.HOLDING_REGISTER_BASE <= address <= cls.HOLDING_REGISTER_BASE + cls.MAX_HOLDING_REGISTERS - 1:
            return ModbusDataType.HOLDING_REGISTERS
        return None
    
    @classmethod
    def to_zero_based(cls, address: int) -> Optional[int]:
        """Convert Modbus address to zero-based offset"""
        data_type = cls.get_data_type(address)
        if data_type == ModbusDataType.COILS:
            return address - cls.COIL_BASE
        elif data_type == ModbusDataType.DISCRETE_INPUTS:
            return address - cls.DISCRETE_INPUT_BASE
        elif data_type == ModbusDataType.INPUT_REGISTERS:
            return address - cls.INPUT_REGISTER_BASE
        elif data_type == ModbusDataType.HOLDING_REGISTERS:
            return address - cls.HOLDING_REGISTER_BASE
        return None
    
    @classmethod
    def from_zero_based(cls, offset: int, data_type: ModbusDataType) -> int:
        """Convert zero-based offset to Modbus address"""
        if data_type is None:
            raise ValueError("Data type cannot be None")
        if data_type == ModbusDataType.COILS:
            return cls.COIL_BASE + offset
        elif data_type == ModbusDataType.DISCRETE_INPUTS:
            return cls.DISCRETE_INPUT_BASE + offset
        elif data_type == ModbusDataType.INPUT_REGISTERS:
            return cls.INPUT_REGISTER_BASE + offset
        elif data_type == ModbusDataType.HOLDING_REGISTERS:
            return cls.HOLDING_REGISTER_BASE + offset
        raise ValueError(f"Invalid data type: {data_type}")


class ModbusDataTable:
    """
    Base class for Modbus data tables with thread-safe operations
    """
    
    def __init__(self, name: str, size: int, default_value: Any, read_only: bool = False):
        self.name = name
        self.size = size
        self.default_value = default_value
        self.read_only = read_only
        self._data: Dict[int, Any] = {}
        self._lock = threading.RLock()
        
        print(f"📊 Initialized {name} table: size={size}, read_only={read_only}")
    
    def read(self, address: int, count: int = 1) -> List[Any]:
        """Read values from the data table"""
        with self._lock:
            values = []
            for i in range(count):
                addr = address + i
                if 0 <= addr < self.size:
                    values.append(self._data.get(addr, self.default_value))
                else:
                    raise ValueError(f"Address {addr} out of range for {self.name}")
            return values
    
    def write(self, address: int, values: List[Any]) -> bool:
        """Write values to the data table"""
        if self.read_only:
            raise ValueError(f"{self.name} is read-only")
        
        with self._lock:
            # Validate address range
            for i, value in enumerate(values):
                addr = address + i
                if not (0 <= addr < self.size):
                    raise ValueError(f"Address {addr} out of range for {self.name}")
            
            # Write values
            for i, value in enumerate(values):
                addr = address + i
                self._data[addr] = value
            
            print(f"📝 {self.name}: Wrote {len(values)} values starting at address {address}")
            return True
    
    def get_memory_usage(self) -> Dict[str, Any]:
        """Get memory usage statistics"""
        with self._lock:
            return {
                'table_name': self.name,
                'table_size': self.size,
                'allocated_addresses': len(self._data),
                'memory_efficiency': f"{len(self._data)}/{self.size} ({len(self._data)/self.size*100:.1f}%)",
                'read_only': self.read_only
            }
    
    def clear(self):
        """Clear all data from the table"""
        if self.read_only:
            raise ValueError(f"{self.name} is read-only")
        
        with self._lock:
            self._data.clear()
            print(f"🧹 {self.name}: Cleared all data")


class CoilTable(ModbusDataTable):
    """Coils data table (0x00001-0x09999) - Boolean RW"""
    
    def __init__(self, size: int = 10000):
        super().__init__("Coils", size, False, read_only=False)
    
    def write(self, address: int, values: List[Union[bool, int]]) -> bool:
        """Write boolean values, converting from various input types"""
        # Convert values to boolean
        bool_values = []
        for val in values:
            if isinstance(val, bool):
                bool_values.append(val)
            elif isinstance(val, int):
                bool_values.append(val != 0)
            elif isinstance(val, str):
                bool_values.append(val.lower() in ['true', '1', 'on', 'yes'])
            else:
                bool_values.append(bool(val))
        
        return super().write(address, bool_values)


class DiscreteInputTable(ModbusDataTable):
    """Discrete Inputs data table (0x10001-0x19999) - Boolean RO"""
    
    def __init__(self, size: int = 10000):
        super().__init__("Discrete Inputs", size, False, read_only=True)
    
    def simulate_input(self, address: int, value: bool):
        """Simulate external input (internal method for testing)"""
        with self._lock:
            if 0 <= address < self.size:
                self._data[address] = bool(value)
                print(f"🔌 Discrete Input {address}: Simulated value {value}")


class InputRegisterTable(ModbusDataTable):
    """Input Registers data table (0x30001-0x39999) - 16-bit int RO"""
    
    def __init__(self, size: int = 10000):
        super().__init__("Input Registers", size, 0, read_only=True)
    
    def simulate_input(self, address: int, value: int):
        """Simulate external input (internal method for testing)"""
        with self._lock:
            if 0 <= address < self.size:
                # Ensure 16-bit range
                clamped_value = max(0, min(65535, int(value)))
                self._data[address] = clamped_value
                print(f"📊 Input Register {address}: Simulated value {clamped_value}")


class HoldingRegisterTable(ModbusDataTable):
    """Holding Registers data table (0x40001-0x49999) - 16-bit int RW"""
    
    def __init__(self, size: int = 10000):
        super().__init__("Holding Registers", size, 0, read_only=False)
    
    def write(self, address: int, values: List[int]) -> bool:
        """Write 16-bit integer values with range validation"""
        # Validate and clamp values to 16-bit range
        validated_values = []
        for val in values:
            int_val = int(val)
            clamped_val = max(0, min(65535, int_val))
            validated_values.append(clamped_val)
            if clamped_val != int_val:
                print(f"⚠️ Value {int_val} clamped to {clamped_val} (16-bit range)")
        
        return super().write(address, validated_values)


class ModbusMemoryManager:
    """
    Central memory manager for all Modbus data tables
    Provides unified access to all data types with proper address mapping
    """
    
    def __init__(self, 
                 coil_size: int = 10000,
                 discrete_input_size: int = 10000, 
                 input_register_size: int = 10000,
                 holding_register_size: int = 10000):
        
        print("🏗️ Initializing Modbus Memory Manager...")
        
        # Initialize data tables
        self.coils = CoilTable(coil_size)
        self.discrete_inputs = DiscreteInputTable(discrete_input_size)
        self.input_registers = InputRegisterTable(input_register_size)
        self.holding_registers = HoldingRegisterTable(holding_register_size)
        
        # Address mapper
        self.address_map = ModbusAddressMap()
        
        print("✅ Modbus Memory Manager initialized")
        self.print_memory_layout()
    
    def read_coils(self, address: int, count: int) -> List[bool]:
        """Read coils using zero-based addressing"""
        return self.coils.read(address, count)
    
    def write_coils(self, address: int, values: List[bool]) -> bool:
        """Write coils using zero-based addressing"""
        return self.coils.write(address, values)
    
    def read_discrete_inputs(self, address: int, count: int) -> List[bool]:
        """Read discrete inputs using zero-based addressing"""
        return self.discrete_inputs.read(address, count)
    
    def read_input_registers(self, address: int, count: int) -> List[int]:
        """Read input registers using zero-based addressing"""
        return self.input_registers.read(address, count)
    
    def read_holding_registers(self, address: int, count: int) -> List[int]:
        """Read holding registers using zero-based addressing"""
        return self.holding_registers.read(address, count)
    
    def write_holding_registers(self, address: int, values: List[int]) -> bool:
        """Write holding registers using zero-based addressing"""
        return self.holding_registers.write(address, values)
    
    def read_by_modbus_address(self, modbus_address: int, count: int) -> List[Any]:
        """Read data using full Modbus addressing"""
        data_type = self.address_map.get_data_type(modbus_address)
        if not data_type:
            raise ValueError(f"Invalid Modbus address: {modbus_address}")
        
        zero_based = self.address_map.to_zero_based(modbus_address)
        
        if data_type == ModbusDataType.COILS:
            return self.read_coils(zero_based, count)
        elif data_type == ModbusDataType.DISCRETE_INPUTS:
            return self.read_discrete_inputs(zero_based, count)
        elif data_type == ModbusDataType.INPUT_REGISTERS:
            return self.read_input_registers(zero_based, count)
        elif data_type == ModbusDataType.HOLDING_REGISTERS:
            return self.read_holding_registers(zero_based, count)
    
    def write_by_modbus_address(self, modbus_address: int, values: List[Any]) -> bool:
        """Write data using full Modbus addressing"""
        data_type = self.address_map.get_data_type(modbus_address)
        if not data_type:
            raise ValueError(f"Invalid Modbus address: {modbus_address}")
        
        zero_based = self.address_map.to_zero_based(modbus_address)
        
        if data_type == ModbusDataType.COILS:
            return self.write_coils(zero_based, values)
        elif data_type == ModbusDataType.DISCRETE_INPUTS:
            raise ValueError("Discrete Inputs are read-only")
        elif data_type == ModbusDataType.INPUT_REGISTERS:
            raise ValueError("Input Registers are read-only")
        elif data_type == ModbusDataType.HOLDING_REGISTERS:
            return self.write_holding_registers(zero_based, values)
    
    def get_memory_statistics(self) -> Dict[str, Any]:
        """Get comprehensive memory usage statistics"""
        return {
            'coils': self.coils.get_memory_usage(),
            'discrete_inputs': self.discrete_inputs.get_memory_usage(),
            'input_registers': self.input_registers.get_memory_usage(),
            'holding_registers': self.holding_registers.get_memory_usage(),
            'total_tables': 4,
            'address_mapping': {
                'coils': f"{self.address_map.COIL_BASE:06d}-{self.address_map.COIL_BASE + self.address_map.MAX_COILS - 1:06d}",
                'discrete_inputs': f"{self.address_map.DISCRETE_INPUT_BASE:06d}-{self.address_map.DISCRETE_INPUT_BASE + self.address_map.MAX_DISCRETE_INPUTS - 1:06d}",
                'input_registers': f"{self.address_map.INPUT_REGISTER_BASE:06d}-{self.address_map.INPUT_REGISTER_BASE + self.address_map.MAX_INPUT_REGISTERS - 1:06d}",
                'holding_registers': f"{self.address_map.HOLDING_REGISTER_BASE:06d}-{self.address_map.HOLDING_REGISTER_BASE + self.address_map.MAX_HOLDING_REGISTERS - 1:06d}"
            }
        }
    
    def print_memory_layout(self):
        """Print the memory layout following Modbus specification"""
        print("\n🗺️ MODBUS MEMORY LAYOUT")
        print("=" * 60)
        print("Data Type           | Address Range    | Access | Size   ")
        print("-" * 60)
        print(f"Coils              | 000001 - 009999  | RW     | {self.coils.size:5d}")
        print(f"Discrete Inputs    | 100001 - 199999  | RO     | {self.discrete_inputs.size:5d}")
        print(f"Input Registers    | 300001 - 399999  | RO     | {self.input_registers.size:5d}")
        print(f"Holding Registers  | 400001 - 499999  | RW     | {self.holding_registers.size:5d}")
        print("=" * 60)
        print("RW = Read/Write, RO = Read Only")
        print("All tables use sparse storage (dict-based) for memory efficiency")
    
    def demonstrate_addressing(self):
        """Demonstrate Modbus addressing with examples"""
        print("\n🧪 MODBUS ADDRESSING DEMONSTRATION")
        print("=" * 50)
        
        # Write test data
        print("Writing test data...")
        self.write_coils(0, [True, False, True])  # Coils 000001-000003
        self.write_holding_registers(0, [100, 200, 300])  # Registers 400001-400003
        
        # Simulate input data (internal method)
        self.discrete_inputs.simulate_input(0, True)  # Discrete Input 100001
        self.input_registers.simulate_input(0, 555)   # Input Register 300001
        
        # Read using zero-based addressing
        print("\\nReading using zero-based addressing:")
        print(f"Coils 0-2: {self.read_coils(0, 3)}")
        print(f"Discrete Inputs 0: {self.read_discrete_inputs(0, 1)}")
        print(f"Input Registers 0: {self.read_input_registers(0, 1)}")
        print(f"Holding Registers 0-2: {self.read_holding_registers(0, 3)}")
        
        # Read using full Modbus addressing
        print("\\nReading using full Modbus addressing:")
        print(f"Coil 000001: {self.read_by_modbus_address(1, 1)}")
        print(f"Discrete Input 100001: {self.read_by_modbus_address(100001, 1)}")
        print(f"Input Register 300001: {self.read_by_modbus_address(300001, 1)}")
        print(f"Holding Register 400001: {self.read_by_modbus_address(400001, 1)}")
        
        print("=" * 50)


def test_modbus_memory_manager():
    """Test the Modbus memory manager implementation"""
    print("🧪 TESTING MODBUS MEMORY MANAGER")
    print("=" * 60)
    
    # Create memory manager
    memory = ModbusMemoryManager(
        coil_size=100,
        discrete_input_size=100,
        input_register_size=100,
        holding_register_size=100
    )
    
    # Demonstrate addressing
    memory.demonstrate_addressing()
    
    # Show statistics
    print("\\n📊 MEMORY STATISTICS:")
    stats = memory.get_memory_statistics()
    for table_name, table_stats in stats.items():
        if isinstance(table_stats, dict) and 'table_name' in table_stats:
            print(f"  {table_stats['table_name']}: {table_stats['memory_efficiency']} allocated")
    
    return memory


if __name__ == "__main__":
    test_modbus_memory_manager()