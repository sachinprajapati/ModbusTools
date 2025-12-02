# Configuration settings for the Modbus TCP server simulator

DEFAULT_REGISTER_VALUES = {
    'holding_registers': [0] * 100,  # 100 holding registers initialized to 0
    'input_registers': [0] * 100,    # 100 input registers initialized to 0
}

SERVER_SETTINGS = {
    'host': 'localhost',  # Default host (changed from 127.0.0.1)
    'port': 5020,         # Default Modbus TCP port (changed from 502 to avoid permission issues)
    'timeout': 5,         # Timeout in seconds
}

LOGGING_SETTINGS = {
    'level': 'DEBUG',     # Logging level
    'file': 'server.log', # Log file name
}