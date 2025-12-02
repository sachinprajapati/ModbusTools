# Modbus TCP Server Simulator

This project is a Modbus TCP server simulator built using PyQt5. It is designed for testing and development purposes, allowing users to simulate a Modbus TCP server and interact with Modbus registers.

## Features

- Start and stop the Modbus TCP server.
- Manage Modbus registers in a user-friendly table format.
- Configure server settings and default register values.

## Installation

To install the required dependencies, run the following command:

```
pip install -r requirements.txt
```

## Usage

To run the Modbus TCP server simulator, execute the following command:

```
python src/main.py
```

This will launch the application, where you can start the server and manage registers.

## Project Structure

```
modbus-tcp-simulator
├── src
│   ├── main.py                # Entry point of the application
│   ├── ui                     # User interface components
│   │   ├── __init__.py
│   │   ├── main_window.py      # Main window of the application
│   │   └── widgets             # Custom widgets for the UI
│   │       ├── __init__.py
│   │       ├── server_control.py # Controls for the Modbus server
│   │       └── register_table.py  # Table for managing Modbus registers
│   ├── modbus                  # Modbus server functionality
│   │   ├── __init__.py
│   │   ├── server.py           # Modbus server implementation
│   │   └── data_store.py       # Data management for Modbus registers
│   └── utils                   # Utility functions and configurations
│       ├── __init__.py
│       └── config.py           # Configuration settings
├── requirements.txt            # Project dependencies
├── setup.py                    # Setup script for packaging
└── README.md                   # Project documentation
```

## Contributing

Contributions are welcome! Please feel free to submit a pull request or open an issue for any suggestions or improvements.

## License

This project is licensed under the MIT License. See the LICENSE file for more details.