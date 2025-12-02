from PyQt5.QtWidgets import QMainWindow, QVBoxLayout, QWidget, QHBoxLayout, QTabWidget
from .widgets.server_control import ServerControlWidget
from .widgets.register_table import RegisterTableWidget
from .widgets.simulation_control import SimulationControlWidget

# Handle both relative and absolute imports
try:
    from ..modbus.server import ModbusServer
except ImportError:
    from modbus.server import ModbusServer

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Modbus TCP Server Simulator")
        self.setGeometry(100, 100, 1200, 900)  # Larger window for maximized table view

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        self.layout = QVBoxLayout(self.central_widget)

        # Initialize Modbus server (will be configured when started)
        self.modbus_server = None

        self.server_control_widget = ServerControlWidget()
        self.register_table_widget = RegisterTableWidget()
        self.simulation_control_widget = None  # Will be initialized when server starts

        # Connect UI signals to server methods (updated signal signature)
        self.server_control_widget.server_started.connect(self.start_modbus_server)
        self.server_control_widget.server_stopped.connect(self.stop_modbus_server)

        # Create main layout with tabs for better organization
        main_layout = QHBoxLayout()
        
        # Left side: Server controls (minimal space)
        main_layout.addWidget(self.server_control_widget, 1)
        
        # Right side: Tabbed interface for register table and simulation
        self.tab_widget = QTabWidget()
        self.tab_widget.addTab(self.register_table_widget, "📊 Register Monitor")
        
        main_layout.addWidget(self.tab_widget, 5)  # Gets 5x more space - maximized view
        
        self.layout.addLayout(main_layout)

    def start_modbus_server(self, host, port, register_config):
        """Start Modbus server with specified configuration"""
        try:
            print(f"DEBUG: Starting server with host='{host}', port={port}")
            print(f"DEBUG: Register config: {register_config}")
            
            # Create new server instance with configuration
            self.modbus_server = ModbusServer(host, port, register_config)
            self.modbus_server.start_server()
            
            # Check if port was changed due to conflict
            actual_port = self.modbus_server.port
            if actual_port != port:
                print(f"Note: Server started on alternative port {actual_port} (requested port {port} was in use)")
                # Update UI to show actual port
                self.server_control_widget.update_actual_port(actual_port)
            
            print(f"Modbus server started successfully on {host}:{actual_port}")
            
            # Update register table with new configuration AND server instance
            self.register_table_widget.update_server_config(register_config, self.modbus_server)
            
            # Initialize and add simulation control widget
            if self.simulation_control_widget is None:
                enhanced_store = self.modbus_server.get_enhanced_data_store()
                self.simulation_control_widget = SimulationControlWidget(enhanced_store)
                self.tab_widget.addTab(self.simulation_control_widget, "🎭 Simulation Control")
            
        except Exception as e:
            print(f"Error starting Modbus server: {e}")
            import traceback
            traceback.print_exc()
            # Reset UI state if server failed to start
            self.server_control_widget.stop_server()

    def stop_modbus_server(self):
        """Stop the Modbus server"""
        try:
            if self.modbus_server:
                self.modbus_server.stop_server()
                self.modbus_server = None
                print("Modbus server stopped successfully")
                
            # Clear register table
            self.register_table_widget.update_server_config(None, None)
            
        except Exception as e:
            print(f"Error stopping Modbus server: {e}")