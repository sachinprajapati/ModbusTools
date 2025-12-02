#!/usr/bin/env python3
"""
Standard Way to Set Up a Pymodbus TCP Server (Version 3.x)

This demonstrates the correct, standard approach for creating a Modbus TCP server
using pymodbus 3.x with proper async-compatible datastore configuration.
"""

from pymodbus.server import ModbusTcpServer
from pymodbus.datastore import (
    ModbusSequentialDataBlock,
    ModbusDeviceContext, 
    ModbusServerContext
)
from pymodbus.device import ModbusDeviceIdentification
import asyncio
import logging

# Set up logging to see what's happening
logging.basicConfig(level=logging.DEBUG)

class StandardModbusServer:
    """Standard implementation of a Modbus TCP server using pymodbus 3.x"""
    
    def __init__(self, host='localhost', port=5020):
        self.host = host
        self.port = port
        self.server = None
        
    def create_datastore(self):
        """
        STANDARD WAY: Create the datastore using ModbusSequentialDataBlock
        
        This is the correct approach for pymodbus 3.x that supports async operations.
        """
        
        # 1. Create data blocks for each register type
        # ModbusSequentialDataBlock(starting_address, initial_values)
        
        # Coils (read/write bits) - addresses 0-99
        coils = ModbusSequentialDataBlock(0, [False] * 100)
        
        # Discrete Inputs (read-only bits) - addresses 0-99  
        discrete_inputs = ModbusSequentialDataBlock(0, [False] * 100)
        
        # Holding Registers (read/write 16-bit) - addresses 0-99
        holding_registers = ModbusSequentialDataBlock(0, [0] * 100)
        
        # Input Registers (read-only 16-bit) - addresses 0-99
        input_registers = ModbusSequentialDataBlock(0, [0] * 100)
        
        # 2. Create device context with all register types
        device_context = ModbusDeviceContext(
            di=discrete_inputs,    # discrete inputs
            co=coils,             # coils
            hr=holding_registers, # holding registers  
            ir=input_registers    # input registers
        )
        
        # 3. Create server context with slave(s)
        # For single slave (unit ID 1):
        server_context = ModbusServerContext(devices={1: device_context}, single=False)
        
        # Alternative for multiple slaves:
        # server_context = ModbusServerContext(devices={
        #     1: device_context_1,
        #     2: device_context_2,
        # }, single=False)
        
        return server_context
    
    def create_device_identity(self):
        """Optional: Create device identification"""
        identity = ModbusDeviceIdentification()
        identity.VendorName = 'Your Company'
        identity.ProductCode = 'MS'
        identity.VendorUrl = 'https://yourcompany.com'
        identity.ProductName = 'Modbus TCP Simulator'
        identity.ModelName = 'Standard Server'
        identity.MajorMinorRevision = '1.0.0'
        return identity
    
    async def start_async_server(self):
        """
        STANDARD WAY: Start async server (recommended for new applications)
        """
        from pymodbus.server.async_io import StartAsyncTcpServer
        
        context = self.create_datastore()
        identity = self.create_device_identity()
        
        # Start the async server
        await StartAsyncTcpServer(
            context=context,
            identity=identity,
            address=(self.host, self.port),
            allow_reuse_address=True
        )
    
    def start_sync_server(self):
        """
        ALTERNATIVE: Start synchronous server (for compatibility)
        """
        context = self.create_datastore() 
        identity = self.create_device_identity()
        
        # Create and start the server
        self.server = ModbusTcpServer(
            context=context,
            identity=identity,
            address=(self.host, self.port)
        )
        
        # Run server forever
        self.server.serve_forever()
    
    def stop_server(self):
        """Stop the server"""
        if self.server:
            self.server.shutdown()


# Example 1: Async server (recommended)
async def run_async_example():
    print("Starting async Modbus TCP server...")
    server = StandardModbusServer(host='localhost', port=5020)
    await server.start_async_server()

# Example 2: Sync server (for threading)
def run_sync_example():
    print("Starting sync Modbus TCP server...")
    server = StandardModbusServer(host='localhost', port=5021)
    try:
        server.start_sync_server()
    except KeyboardInterrupt:
        print("Stopping server...")
        server.stop_server()

if __name__ == "__main__":
    print("Pymodbus 3.x Standard Server Examples")
    print("=" * 50)
    
    # Choose which example to run
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'sync':
        run_sync_example()
    else:
        print("Running async server (use 'python standard_server.py sync' for sync version)")
        asyncio.run(run_async_example())