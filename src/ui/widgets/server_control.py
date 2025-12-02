from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, 
                             QPushButton, QLabel, QLineEdit, QSpinBox, 
                             QGroupBox, QFormLayout, QMessageBox)
from PyQt5.QtCore import pyqtSignal, Qt
from PyQt5.QtGui import QIntValidator

class ServerControlWidget(QWidget):
    server_started = pyqtSignal(str, int, dict)  # host, port, register_config
    server_stopped = pyqtSignal()
    
    def __init__(self, parent=None):
        super(ServerControlWidget, self).__init__(parent)
        self.server_running = False
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setSpacing(3)  # Reduce spacing
        main_layout.setContentsMargins(5, 5, 5, 5)  # Reduce margins
        
        # Expanded Server Control Section - Better Space Utilization
        control_group = QGroupBox("Server Control & Configuration")
        # Remove height limit to better use available space
        control_layout = QVBoxLayout()
        control_layout.setSpacing(8)  # Increase spacing for better readability
        
        # Status and connection info in one line
        status_layout = QHBoxLayout()
        self.status_label = QLabel("Stopped")
        self.status_label.setStyleSheet("font-weight: bold; color: red;")
        status_layout.addWidget(QLabel("Status:"))
        status_layout.addWidget(self.status_label)
        
        self.info_label = QLabel("Not running")
        self.info_label.setStyleSheet("color: #666; font-style: italic;")
        status_layout.addWidget(self.info_label)
        status_layout.addStretch()
        
        control_layout.addLayout(status_layout)
        
        # Network Configuration Section - Better Space Usage
        network_group = QGroupBox("Network Configuration")
        network_layout = QGridLayout()
        network_layout.setSpacing(8)
        
        # IP Address with description
        network_layout.addWidget(QLabel("IP Address:"), 0, 0)
        self.ip_input = QLineEdit("localhost")
        self.ip_input.setToolTip("Server IP address (localhost, 127.0.0.1, 0.0.0.0 for all interfaces)")
        network_layout.addWidget(self.ip_input, 0, 1)
        
        # Port with description
        network_layout.addWidget(QLabel("Port:"), 0, 2)
        self.port_input = QSpinBox()
        self.port_input.setRange(1, 65535)
        self.port_input.setValue(5020)
        self.port_input.setToolTip("TCP port (502 standard, 5020 recommended for development)")
        network_layout.addWidget(self.port_input, 0, 3)
        
        # Slave ID with description
        network_layout.addWidget(QLabel("Slave ID:"), 1, 0)
        self.slave_id_input = QSpinBox()
        self.slave_id_input.setRange(1, 255)
        self.slave_id_input.setValue(1)
        self.slave_id_input.setToolTip("Modbus device slave identifier")
        network_layout.addWidget(self.slave_id_input, 1, 1)
        
        network_group.setLayout(network_layout)
        control_layout.addWidget(network_group)
        
        # Register Address Ranges - Expanded Display
        register_group = QGroupBox("Register Address Ranges")
        register_layout = QGridLayout()
        register_layout.setSpacing(6)
        
        # Headers
        register_layout.addWidget(QLabel("<b>Register Type</b>"), 0, 0)
        register_layout.addWidget(QLabel("<b>Start Address</b>"), 0, 1)
        register_layout.addWidget(QLabel("<b>Count</b>"), 0, 2)
        register_layout.addWidget(QLabel("<b>Address Range</b>"), 0, 3)
        
        # Holding Registers
        register_layout.addWidget(QLabel("Holding Registers:"), 1, 0)
        self.hr_start = QSpinBox()
        self.hr_start.setRange(0, 65535)
        self.hr_start.setValue(0)
        self.hr_start.setToolTip("Starting address for holding registers")
        register_layout.addWidget(self.hr_start, 1, 1)
        
        self.hr_count = QSpinBox()
        self.hr_count.setRange(1, 1000)
        self.hr_count.setValue(500)  # Increased for more scrollable addresses
        self.hr_count.setToolTip("Number of holding registers")
        register_layout.addWidget(self.hr_count, 1, 2)
        
        self.hr_range_label = QLabel("0 - 99")
        self.hr_range_label.setStyleSheet("color: #666; font-family: monospace;")
        register_layout.addWidget(self.hr_range_label, 1, 3)
        
        # Input Registers  
        register_layout.addWidget(QLabel("Input Registers:"), 2, 0)
        self.ir_start = QSpinBox()
        self.ir_start.setRange(0, 65535)
        self.ir_start.setValue(0)
        self.ir_start.setToolTip("Starting address for input registers")
        register_layout.addWidget(self.ir_start, 2, 1)
        
        self.ir_count = QSpinBox()
        self.ir_count.setRange(1, 1000)
        self.ir_count.setValue(500)  # Increased for more scrollable addresses
        self.ir_count.setToolTip("Number of input registers")
        register_layout.addWidget(self.ir_count, 2, 2)
        
        self.ir_range_label = QLabel("0 - 99")
        self.ir_range_label.setStyleSheet("color: #666; font-family: monospace;")
        register_layout.addWidget(self.ir_range_label, 2, 3)
        
        # Coils
        register_layout.addWidget(QLabel("Coils:"), 3, 0)
        self.co_start = QSpinBox()
        self.co_start.setRange(0, 65535)
        self.co_start.setValue(0)
        self.co_start.setToolTip("Starting address for coils")
        register_layout.addWidget(self.co_start, 3, 1)
        
        self.co_count = QSpinBox()
        self.co_count.setRange(1, 1000)
        self.co_count.setValue(500)  # Increased for more scrollable addresses
        self.co_count.setToolTip("Number of coils")
        register_layout.addWidget(self.co_count, 3, 2)
        
        self.co_range_label = QLabel("0 - 499")
        self.co_range_label.setStyleSheet("color: #666; font-family: monospace;")
        register_layout.addWidget(self.co_range_label, 3, 3)
        
        # Discrete Inputs
        register_layout.addWidget(QLabel("Discrete Inputs:"), 4, 0)
        self.di_start = QSpinBox()
        self.di_start.setRange(0, 65535)
        self.di_start.setValue(0)
        self.di_start.setToolTip("Starting address for discrete inputs")
        register_layout.addWidget(self.di_start, 4, 1)
        
        self.di_count = QSpinBox()
        self.di_count.setRange(1, 1000)
        self.di_count.setValue(500)  # Increased for more scrollable addresses
        self.di_count.setToolTip("Number of discrete inputs")
        register_layout.addWidget(self.di_count, 4, 2)
        
        self.di_range_label = QLabel("0 - 99")
        self.di_range_label.setStyleSheet("color: #666; font-family: monospace;")
        register_layout.addWidget(self.di_range_label, 4, 3)
        
        # Connect value changes to update range labels
        self.hr_start.valueChanged.connect(self.update_range_labels)
        self.hr_count.valueChanged.connect(self.update_range_labels)
        self.ir_start.valueChanged.connect(self.update_range_labels)
        self.ir_count.valueChanged.connect(self.update_range_labels)
        self.co_start.valueChanged.connect(self.update_range_labels)
        self.co_count.valueChanged.connect(self.update_range_labels)
        self.di_start.valueChanged.connect(self.update_range_labels)
        self.di_count.valueChanged.connect(self.update_range_labels)
        
        register_group.setLayout(register_layout)
        control_layout.addWidget(register_group)
        
        # Data Type Configuration Section
        datatype_group = QGroupBox("Multi-Register Data Types")
        datatype_layout = QHBoxLayout()
        datatype_layout.setSpacing(15)
        
        # Show supported data types
        datatype_layout.addWidget(QLabel("Supported Types:"))
        
        types_label = QLabel("INT16, INT32, UINT32, FLOAT32 (4 configs), BOOL")
        types_label.setStyleSheet("color: #2E7D32; font-weight: bold;")
        datatype_layout.addWidget(types_label)
        
        datatype_layout.addStretch()
        
        # Float configurations info
        float_label = QLabel("FLOAT32: BE_HW, BE_LW, LE_HW, LE_LW")
        float_label.setStyleSheet("color: #1565C0; font-size: 10px;")
        datatype_layout.addWidget(float_label)
        
        datatype_group.setLayout(datatype_layout)
        control_layout.addWidget(datatype_group)
        
        # Server Control Buttons - More Spacious
        button_group = QGroupBox("Server Control")
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)
        
        self.start_button = QPushButton("🚀 Start Server")
        self.start_button.clicked.connect(self.start_server)
        self.start_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50; 
                color: white; 
                font-weight: bold; 
                padding: 10px 20px;
                border: none;
                border-radius: 5px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        button_layout.addWidget(self.start_button)
        
        self.stop_button = QPushButton("⏹️ Stop Server")
        self.stop_button.clicked.connect(self.stop_server)
        self.stop_button.setEnabled(False)
        self.stop_button.setStyleSheet("""
            QPushButton {
                background-color: #f44336; 
                color: white; 
                font-weight: bold; 
                padding: 10px 20px;
                border: none;
                border-radius: 5px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
        """)
        button_layout.addWidget(self.stop_button)
        
        button_layout.addStretch()
        
        # Add connection status in button area
        self.detailed_status = QLabel("Server Status: Stopped | Ready to start")
        self.detailed_status.setStyleSheet("color: #666; font-weight: bold; padding: 10px;")
        button_layout.addWidget(self.detailed_status)
        
        button_group.setLayout(button_layout)
        control_layout.addWidget(button_group)
        
        control_group.setLayout(control_layout)
        main_layout.addWidget(control_group)
        
        # Initialize range labels
        self.update_range_labels()
        
        self.setLayout(main_layout)
    
    def update_range_labels(self):
        """Update the address range display labels dynamically"""
        # Holding Registers
        hr_end = self.hr_start.value() + self.hr_count.value() - 1
        self.hr_range_label.setText(f"{self.hr_start.value()} - {hr_end}")
        
        # Input Registers
        ir_end = self.ir_start.value() + self.ir_count.value() - 1
        self.ir_range_label.setText(f"{self.ir_start.value()} - {ir_end}")
        
        # Coils
        co_end = self.co_start.value() + self.co_count.value() - 1
        self.co_range_label.setText(f"{self.co_start.value()} - {co_end}")
        
        # Discrete Inputs
        di_end = self.di_start.value() + self.di_count.value() - 1
        self.di_range_label.setText(f"{self.di_start.value()} - {di_end}")

    def start_server(self):
        if self.server_running:
            return
            
        # Validate inputs
        if not self.validate_inputs():
            return
            
        # Get configuration
        host = self.ip_input.text().strip()
        port = self.port_input.value()
        
        register_config = {
            'slave_id': self.slave_id_input.value(),
            'holding_registers': {
                'start': self.hr_start.value(),
                'count': self.hr_count.value()
            },
            'input_registers': {
                'start': self.ir_start.value(),
                'count': self.ir_count.value()
            },
            'coils': {
                'start': self.co_start.value(),
                'count': self.co_count.value()
            },
            'discrete_inputs': {
                'start': self.di_start.value(),
                'count': self.di_count.value()
            }
        }
        
        # Update UI state
        self.server_running = True
        self.status_label.setText("Running")
        self.status_label.setStyleSheet("font-weight: bold; color: green;")
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        
        # Update detailed status
        self.detailed_status.setText(f"Server Running: {host}:{port} | Slave ID: {register_config['slave_id']} | Ready for connections")
        self.detailed_status.setStyleSheet("color: green; font-weight: bold; padding: 10px;")
        
        # Disable configuration inputs while server is running
        self.set_config_enabled(False)
        
        # Update info
        self.info_label.setText(f"{host}:{port} (ID:{register_config['slave_id']})")
        self.info_label.setStyleSheet("color: green; font-weight: bold;")
        
        # Store original port for potential updates
        self.original_port = port
        
        # Emit signal with configuration
        self.server_started.emit(host, port, register_config)

    def stop_server(self):
        if not self.server_running:
            return
            
        # Update UI state
        self.server_running = False
        self.status_label.setText("Stopped")
        self.status_label.setStyleSheet("font-weight: bold; color: red;")
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        
        # Update detailed status
        self.detailed_status.setText("Server Status: Stopped | Ready to start")
        self.detailed_status.setStyleSheet("color: #666; font-weight: bold; padding: 10px;")
        
        # Enable configuration inputs
        self.set_config_enabled(True)
        
        # Update info
        self.info_label.setText("Not running")
        self.info_label.setStyleSheet("color: #666; font-style: italic;")
        
        # Emit signal
        self.server_stopped.emit()
    
    def validate_inputs(self):
        """Validate user inputs"""
        host = self.ip_input.text().strip()
        if not host:
            QMessageBox.warning(self, "Invalid Input", "IP Address cannot be empty")
            return False
            
        port = self.port_input.value()
        if port < 1 or port > 65535:
            QMessageBox.warning(self, "Invalid Input", "Port must be between 1 and 65535")
            return False
        
        # Warn about privileged ports
        if port < 1024:
            reply = QMessageBox.question(
                self, 
                "Privileged Port Warning", 
                f"Port {port} is a privileged port (< 1024) and requires root privileges on Linux/Unix systems.\n\n"
                "You may get a 'Permission denied' error unless running as root.\n\n"
                "Recommended alternatives:\n"
                "• Port 5020 (default non-privileged Modbus port)\n"
                "• Port 5502 (alternative Modbus port)\n"
                "• Any port above 1024\n\n"
                "Do you want to continue with this port?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            if reply != QMessageBox.Yes:
                return False
            
        # Check for register overlap (optional validation)
        return True
    
    def set_config_enabled(self, enabled):
        """Enable/disable configuration inputs"""
        self.ip_input.setEnabled(enabled)
        self.port_input.setEnabled(enabled)
        self.slave_id_input.setEnabled(enabled)
        self.hr_start.setEnabled(enabled)
        self.hr_count.setEnabled(enabled)
        self.ir_start.setEnabled(enabled)
        self.ir_count.setEnabled(enabled)
        self.co_start.setEnabled(enabled)
        self.co_count.setEnabled(enabled)
        self.di_start.setEnabled(enabled)
        self.di_count.setEnabled(enabled)
    
    def update_actual_port(self, actual_port):
        """Update display when server uses different port due to conflict"""
        if hasattr(self, 'original_port') and actual_port != self.original_port:
            host = self.ip_input.text().strip()
            slave_id = self.slave_id_input.value()
            self.info_label.setText(f"{host}:{actual_port} (was {self.original_port}, ID:{slave_id})")
            self.info_label.setStyleSheet("color: orange; font-weight: bold;")
    
    def get_current_config(self):
        """Get current configuration as dictionary"""
        return {
            'host': self.ip_input.text().strip(),
            'port': self.port_input.value(),
            'slave_id': self.slave_id_input.value(),
            'registers': {
                'holding_registers': {
                    'start': self.hr_start.value(),
                    'count': self.hr_count.value()
                },
                'input_registers': {
                    'start': self.ir_start.value(),
                    'count': self.ir_count.value()
                },
                'coils': {
                    'start': self.co_start.value(),
                    'count': self.co_count.value()
                },
                'discrete_inputs': {
                    'start': self.di_start.value(),
                    'count': self.di_count.value()
                }
            }
        }