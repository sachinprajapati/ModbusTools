from pymodbus.server import ModbusTcpServer
from pymodbus.datastore import (
    ModbusSequentialDataBlock, 
    ModbusDeviceContext, 
    ModbusServerContext
)
from PyQt5.QtCore import QObject, pyqtSignal
import threading
import time
import asyncio
import socket

# Import enhanced data store for proper Modbus memory layout
try:
    from .data_store import EnhancedModbusDataStore
except ImportError:
    from data_store import EnhancedModbusDataStore

# Import function code handler for comprehensive Modbus support
try:
    from .function_codes import ModbusFunctionCodeHandler, validate_modbus_function_codes
except ImportError:
    from function_codes import ModbusFunctionCodeHandler, validate_modbus_function_codes

class ModbusServer(QObject):
    server_started = pyqtSignal()
    server_stopped = pyqtSignal()

    def __init__(self, host='localhost', port=5020, register_config=None):
        super().__init__()
        self.host = host
        self.port = port
        print(f"DEBUG: ModbusServer.__init__ called with host='{host}', port={port}")
        self.register_config = register_config or {
            'slave_id': 1,
            'holding_registers': {'start': 0, 'count': 100},
            'input_registers': {'start': 0, 'count': 100},
            'coils': {'start': 0, 'count': 100},
            'discrete_inputs': {'start': 0, 'count': 100}
        }
        self.server = None
        self.thread = None
        self.context = None
        self.running = False
        self.loop = None
        self.function_handler = None  # Function code handler
        
        # Initialize enhanced data store with proper Modbus memory layout
        self.enhanced_data_store = EnhancedModbusDataStore()
        
        # Validate function codes on initialization
        print("🔧 Validating Modbus Function Code Support...")
        validate_modbus_function_codes()

    def update_config(self, host, port, register_config):
        """Update server configuration (only when stopped)"""
        if self.running:
            raise RuntimeError("Cannot update configuration while server is running")
        
        self.host = host
        self.port = port
        self.register_config = register_config
    
    def is_port_available(self, host, port):
        """Check if a port is available for binding"""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                s.bind((host, port))
                return True
        except (socket.error, OSError):
            return False
    
    def find_available_port(self, host, start_port, max_attempts=10):
        """Find an available port starting from start_port"""
        for i in range(max_attempts):
            test_port = start_port + i
            if self.is_port_available(host, test_port):
                return test_port
        return None

    def start_server(self):
        if self.server is None and not self.running:
            try:
                # Check if the requested port is available
                original_port = self.port
                if not self.is_port_available(self.host, self.port):
                    print(f"Warning: Port {self.port} is already in use")
                    alternative_port = self.find_available_port(self.host, self.port)
                    if alternative_port:
                        print(f"Using alternative port: {alternative_port}")
                        self.port = alternative_port
                    else:
                        raise RuntimeError(f"No available ports found starting from {original_port}")
                # Standard way to create datastore in pymodbus 3.x
                # Create data blocks for different register types using ModbusSequentialDataBlock
                
                # Get configuration
                hr_config = self.register_config['holding_registers']
                ir_config = self.register_config['input_registers']
                co_config = self.register_config['coils']
                di_config = self.register_config['discrete_inputs']
                
                # Create sequential data blocks with proper initialization
                # ModbusSequentialDataBlock(address, values) - standard approach
                hr_store = ModbusSequentialDataBlock(
                    hr_config['start'], 
                    [0] * hr_config['count']
                )
                
                ir_store = ModbusSequentialDataBlock(
                    ir_config['start'], 
                    [0] * ir_config['count']
                )
                
                co_store = ModbusSequentialDataBlock(
                    co_config['start'], 
                    [False] * co_config['count']
                )
                
                di_store = ModbusSequentialDataBlock(
                    di_config['start'], 
                    [False] * di_config['count']
                )
                
                # Create slave context with all register types - STANDARD WAY
                slave_id = self.register_config['slave_id']
                device_context = ModbusDeviceContext(
                    di=di_store,  # Discrete inputs
                    co=co_store,  # Coils
                    hr=hr_store,  # Holding registers
                    ir=ir_store   # Input registers
                )
                
                # Create server context with the slave - STANDARD WAY
                self.context = ModbusServerContext(devices={slave_id: device_context}, single=False)
                
                # Initialize function code handler with full context support
                self.function_handler = ModbusFunctionCodeHandler(self.context)
                print(f"✅ Function code handler initialized for slave {slave_id}")
                
                # Create and start server in a separate thread
                self.thread = threading.Thread(target=self._run_server)
                self.thread.daemon = True
                self.running = True
                self.thread.start()
                
                # Give the server a moment to start
                time.sleep(0.5)
                self.server_started.emit()
                print(f"Modbus TCP Server started on {self.host}:{self.port}")
                print(f"Slave ID: {slave_id}")
                print(f"Registers configured:")
                print(f"  - Holding Registers: {hr_config['start']}-{hr_config['start'] + hr_config['count'] - 1}")
                print(f"  - Input Registers: {ir_config['start']}-{ir_config['start'] + ir_config['count'] - 1}")
                print(f"  - Coils: {co_config['start']}-{co_config['start'] + co_config['count'] - 1}")
                print(f"  - Discrete Inputs: {di_config['start']}-{di_config['start'] + di_config['count'] - 1}")
                
                # Log supported function codes
                print(f"📋 Supported Modbus Function Codes:")
                for fc, name in self.function_handler.FUNCTION_CODES.items():
                    print(f"  - FC {fc:02d}: {name}")
                
            except Exception as e:
                print(f"Failed to start Modbus server: {e}")
                self.running = False
                # Reset port if it was changed
                if 'original_port' in locals():
                    self.port = original_port
                raise

    def _run_server(self):
        try:
            print(f"DEBUG: _run_server starting with host='{self.host}', port={self.port}")
            # Create new event loop for this thread
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)
            
            # Create the server inside the event loop
            async def create_and_run_server():
                print(f"DEBUG: Creating ModbusTcpServer with address=({self.host}, {self.port})")
                self.server = ModbusTcpServer(
                    context=self.context,
                    address=(self.host, self.port)
                )
                print(f"DEBUG: Starting server.serve_forever()")
                await self.server.serve_forever()
            
            # Run the server
            self.loop.run_until_complete(create_and_run_server())
            
        except Exception as e:
            print(f"Error running server: {e}")
            import traceback
            traceback.print_exc()
            self.running = False
        finally:
            if self.loop and not self.loop.is_closed():
                self.loop.close()

    def stop_server(self):
        if self.server is not None and self.running:
            try:
                print("Stopping Modbus TCP Server...")
                self.running = False
                
                # Stop the server more gracefully
                if self.loop and not self.loop.is_closed():
                    # Create a proper shutdown task
                    def shutdown():
                        try:
                            if self.server and hasattr(self.server, 'close'):
                                self.server.close()
                            if hasattr(self.server, 'wait_closed'):
                                # For asyncio servers, wait for close
                                pass
                        except Exception as e:
                            print(f"Error during server close: {e}")
                        finally:
                            if self.loop and not self.loop.is_closed():
                                self.loop.stop()
                    
                    try:
                        self.loop.call_soon_threadsafe(shutdown)
                    except RuntimeError as e:
                        print(f"Warning during shutdown: {e}")
                
                # Wait for thread to finish
                if self.thread and self.thread.is_alive():
                    print("Waiting for server thread to finish...")
                    self.thread.join(timeout=3)
                    if self.thread.is_alive():
                        print("Warning: Server thread did not stop cleanly")
                
                # Force cleanup
                self.server = None
                self.thread = None
                if self.loop and not self.loop.is_closed():
                    try:
                        self.loop.close()
                    except:
                        pass
                self.loop = None
                
                self.server_stopped.emit()
                print("Modbus TCP Server stopped successfully")
                
            except Exception as e:
                print(f"Error stopping server: {e}")
                # Force cleanup even if there's an error
                self.server = None
                self.thread = None
                if self.loop:
                    try:
                        if not self.loop.is_closed():
                            self.loop.close()
                    except:
                        pass
                self.loop = None
                self.running = False
                print("Server cleanup completed (with errors)")

    def is_running(self):
        return self.running and self.server is not None
    
    def get_function_handler(self):
        """Get the function code handler for external access"""
        return self.function_handler
    
    def validate_function_code_support(self):
        """Validate that all required function codes are supported"""
        if not self.function_handler:
            return False
        return validate_modbus_function_codes()
    
    def get_supported_function_codes(self):
        """Get list of all supported function codes"""
        if not self.function_handler:
            return []
        return list(self.function_handler.FUNCTION_CODES.keys())
    
    # Enhanced Data Store Access Methods
    def get_enhanced_data_store(self):
        """Get the enhanced data store for external access"""
        return self.enhanced_data_store
    
    def set_register_value(self, address: int, value: any, data_type: str = "UINT16"):
        """Set register value using the enhanced data store"""
        return self.enhanced_data_store.set_register(address, value, data_type)
    
    def get_register_value(self, address: int, data_type: str = "UINT16"):
        """Get register value using the enhanced data store"""
        return self.enhanced_data_store.get_register(address, data_type)
    
    def read_coils(self, address: int, count: int):
        """Read coils from the enhanced data store"""
        return self.enhanced_data_store.read_coils(address, count)
    
    def write_coils(self, address: int, values: list):
        """Write coils to the enhanced data store"""
        return self.enhanced_data_store.write_coils(address, values)
    
    def read_discrete_inputs(self, address: int, count: int):
        """Read discrete inputs from the enhanced data store"""
        return self.enhanced_data_store.read_discrete_inputs(address, count)
    
    def read_input_registers(self, address: int, count: int):
        """Read input registers from the enhanced data store"""
        return self.enhanced_data_store.read_input_registers(address, count)
    
    def read_holding_registers(self, address: int, count: int):
        """Read holding registers from the enhanced data store"""
        return self.enhanced_data_store.read_holding_registers(address, count)
    
    def write_holding_registers(self, address: int, values: list):
        """Write holding registers to the enhanced data store"""
        return self.enhanced_data_store.write_holding_registers(address, values)
    
    def simulate_discrete_input(self, address: int, value: bool):
        """Simulate discrete input change"""
        self.enhanced_data_store.simulate_discrete_input(address, value)
    
    def simulate_input_register(self, address: int, value: int):
        """Simulate input register change"""
        self.enhanced_data_store.simulate_input_register(address, value)
    
    def get_memory_statistics(self):
        """Get comprehensive memory usage statistics"""
        return self.enhanced_data_store.get_memory_statistics()
    
    def print_memory_layout(self):
        """Print the complete Modbus memory layout"""
        self.enhanced_data_store.print_memory_layout()