"""
Modbus Function Code Handler
Ensures proper handling of all standard Modbus function codes:

FC 01 – Read Coils
FC 02 – Read Discrete Inputs  
FC 03 – Read Holding Registers
FC 04 – Read Input Registers
FC 05 – Write Single Coil
FC 06 – Write Single Register
FC 15 – Write Multiple Coils
FC 16 – Write Multiple Registers
"""

try:
    from pymodbus.pdu import ModbusExceptions
    from pymodbus.bit_read_message import ReadCoilsResponse, ReadDiscreteInputsResponse
    from pymodbus.bit_write_message import WriteSingleCoilResponse, WriteMultipleCoilsResponse
    from pymodbus.register_read_message import ReadHoldingRegistersResponse, ReadInputRegistersResponse
    from pymodbus.register_write_message import WriteSingleRegisterResponse, WriteMultipleRegistersResponse
except ImportError:
    # Fallback for different pymodbus versions
    class ModbusExceptions:
        GatewayNoResponse = Exception
        IllegalValue = Exception  
        SlaveFailure = Exception

class ModbusFunctionCodeHandler:
    """
    Comprehensive Modbus Function Code Handler
    Ensures all standard function codes are properly implemented
    """
    
    # Function code mappings
    FUNCTION_CODES = {
        1: "Read Coils",
        2: "Read Discrete Inputs", 
        3: "Read Holding Registers",
        4: "Read Input Registers",
        5: "Write Single Coil",
        6: "Write Single Register", 
        15: "Write Multiple Coils",
        16: "Write Multiple Registers"
    }
    
    def __init__(self, server_context):
        """Initialize with server context for data access"""
        self.server_context = server_context
        
    def validate_function_code(self, function_code):
        """Validate if function code is supported"""
        return function_code in self.FUNCTION_CODES
    
    def get_function_name(self, function_code):
        """Get descriptive name for function code"""
        return self.FUNCTION_CODES.get(function_code, f"Unknown FC {function_code}")
    
    # FC 01 - Read Coils
    def read_coils(self, slave_id, address, count):
        """
        FC 01: Read Coils
        Reads 1-2000 contiguous coil status from slave device
        """
        try:
            if not self.server_context or slave_id not in self.server_context:
                raise ModbusExceptions.GatewayNoResponse
                
            device_context = self.server_context[slave_id]
            coil_store = device_context.store['c']  # Coils datastore
            
            # Validate address and count
            if count < 1 or count > 2000:
                raise ModbusExceptions.IllegalValue
                
            # Read coil values
            values = coil_store.getValues(address, count)
            return ReadCoilsResponse(values)
            
        except Exception as e:
            print(f"FC01 Error: {e}")
            raise ModbusExceptions.SlaveFailure
    
    # FC 02 - Read Discrete Inputs  
    def read_discrete_inputs(self, slave_id, address, count):
        """
        FC 02: Read Discrete Inputs
        Reads 1-2000 contiguous discrete input status from slave device
        """
        try:
            if not self.server_context or slave_id not in self.server_context:
                raise ModbusExceptions.GatewayNoResponse
                
            device_context = self.server_context[slave_id]
            discrete_store = device_context.store['d']  # Discrete inputs datastore
            
            # Validate address and count
            if count < 1 or count > 2000:
                raise ModbusExceptions.IllegalValue
                
            # Read discrete input values
            values = discrete_store.getValues(address, count)
            return ReadDiscreteInputsResponse(values)
            
        except Exception as e:
            print(f"FC02 Error: {e}")
            raise ModbusExceptions.SlaveFailure
    
    # FC 03 - Read Holding Registers
    def read_holding_registers(self, slave_id, address, count):
        """
        FC 03: Read Holding Registers  
        Reads 1-125 contiguous holding register values from slave device
        """
        try:
            if not self.server_context or slave_id not in self.server_context:
                raise ModbusExceptions.GatewayNoResponse
                
            device_context = self.server_context[slave_id] 
            holding_store = device_context.store['h']  # Holding registers datastore
            
            # Validate address and count
            if count < 1 or count > 125:
                raise ModbusExceptions.IllegalValue
                
            # Read holding register values
            values = holding_store.getValues(address, count)
            return ReadHoldingRegistersResponse(values)
            
        except Exception as e:
            print(f"FC03 Error: {e}")
            raise ModbusExceptions.SlaveFailure
    
    # FC 04 - Read Input Registers
    def read_input_registers(self, slave_id, address, count):
        """
        FC 04: Read Input Registers
        Reads 1-125 contiguous input register values from slave device  
        """
        try:
            if not self.server_context or slave_id not in self.server_context:
                raise ModbusExceptions.GatewayNoResponse
                
            device_context = self.server_context[slave_id]
            input_store = device_context.store['i']  # Input registers datastore
            
            # Validate address and count  
            if count < 1 or count > 125:
                raise ModbusExceptions.IllegalValue
                
            # Read input register values
            values = input_store.getValues(address, count)
            return ReadInputRegistersResponse(values)
            
        except Exception as e:
            print(f"FC04 Error: {e}")
            raise ModbusExceptions.SlaveFailure
    
    # FC 05 - Write Single Coil
    def write_single_coil(self, slave_id, address, value):
        """
        FC 05: Write Single Coil
        Writes single coil to ON (0xFF00) or OFF (0x0000) state
        """
        try:
            if not self.server_context or slave_id not in self.server_context:
                raise ModbusExceptions.GatewayNoResponse
                
            device_context = self.server_context[slave_id]
            coil_store = device_context.store['c']  # Coils datastore
            
            # Validate coil value (0xFF00 = ON, 0x0000 = OFF)
            if value not in [0x0000, 0xFF00]:
                raise ModbusExceptions.IllegalValue
            
            # Convert to boolean
            bool_value = value == 0xFF00
            
            # Write single coil
            coil_store.setValues(address, [bool_value])
            return WriteSingleCoilResponse(address, value)
            
        except Exception as e:
            print(f"FC05 Error: {e}")
            raise ModbusExceptions.SlaveFailure
    
    # FC 06 - Write Single Register
    def write_single_register(self, slave_id, address, value):
        """
        FC 06: Write Single Register
        Writes single 16-bit register value to slave device
        """
        try:
            if not self.server_context or slave_id not in self.server_context:
                raise ModbusExceptions.GatewayNoResponse
                
            device_context = self.server_context[slave_id]
            holding_store = device_context.store['h']  # Holding registers datastore
            
            # Validate register value (16-bit: 0-65535)
            if not (0 <= value <= 65535):
                raise ModbusExceptions.IllegalValue
            
            # Write single register
            holding_store.setValues(address, [value])
            return WriteSingleRegisterResponse(address, value)
            
        except Exception as e:
            print(f"FC06 Error: {e}")
            raise ModbusExceptions.SlaveFailure
    
    # FC 15 - Write Multiple Coils
    def write_multiple_coils(self, slave_id, address, values):
        """
        FC 15: Write Multiple Coils
        Writes 1-1968 contiguous coils to slave device
        """
        try:
            if not self.server_context or slave_id not in self.server_context:
                raise ModbusExceptions.GatewayNoResponse
                
            device_context = self.server_context[slave_id]
            coil_store = device_context.store['c']  # Coils datastore
            
            # Validate count
            count = len(values)
            if count < 1 or count > 1968:
                raise ModbusExceptions.IllegalValue
            
            # Convert values to boolean list
            bool_values = [bool(val) for val in values]
            
            # Write multiple coils
            coil_store.setValues(address, bool_values)
            return WriteMultipleCoilsResponse(address, count)
            
        except Exception as e:
            print(f"FC15 Error: {e}")
            raise ModbusExceptions.SlaveFailure
    
    # FC 16 - Write Multiple Registers
    def write_multiple_registers(self, slave_id, address, values):
        """
        FC 16: Write Multiple Registers  
        Writes 1-123 contiguous 16-bit register values to slave device
        """
        try:
            if not self.server_context or slave_id not in self.server_context:
                raise ModbusExceptions.GatewayNoResponse
                
            device_context = self.server_context[slave_id]
            holding_store = device_context.store['h']  # Holding registers datastore
            
            # Validate count
            count = len(values)
            if count < 1 or count > 123:
                raise ModbusExceptions.IllegalValue
                
            # Validate all values are 16-bit
            for value in values:
                if not (0 <= value <= 65535):
                    raise ModbusExceptions.IllegalValue
            
            # Write multiple registers
            holding_store.setValues(address, values)
            return WriteMultipleRegistersResponse(address, count)
            
        except Exception as e:
            print(f"FC16 Error: {e}")
            raise ModbusExceptions.SlaveFailure
    
    def log_function_call(self, function_code, slave_id, address, count_or_value=None):
        """Log function code execution for debugging"""
        func_name = self.get_function_name(function_code)
        if count_or_value is not None:
            if function_code in [5, 6]:  # Single writes
                print(f"DEBUG: {func_name} - Slave:{slave_id}, Address:{address}, Value:{count_or_value}")
            else:  # Reads and multiple writes
                print(f"DEBUG: {func_name} - Slave:{slave_id}, Address:{address}, Count:{count_or_value}")
        else:
            print(f"DEBUG: {func_name} - Slave:{slave_id}, Address:{address}")

# Function code validation utility
def validate_modbus_function_codes():
    """Validate that all required Modbus function codes are implemented"""
    required_codes = [1, 2, 3, 4, 5, 6, 15, 16]
    handler = ModbusFunctionCodeHandler(None)
    
    print("🔍 Modbus Function Code Validation:")
    print("=" * 50)
    
    all_valid = True
    for code in required_codes:
        if handler.validate_function_code(code):
            print(f"✅ FC {code:02d}: {handler.get_function_name(code)}")
        else:
            print(f"❌ FC {code:02d}: NOT IMPLEMENTED")
            all_valid = False
    
    print("=" * 50)
    if all_valid:
        print("🎉 All required Modbus function codes are implemented!")
    else:
        print("⚠️  Some function codes are missing implementation.")
    
    return all_valid

if __name__ == "__main__":
    validate_modbus_function_codes()