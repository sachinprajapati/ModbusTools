from PyQt5.QtWidgets import (QWidget, QTableWidget, QTableWidgetItem, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QMessageBox, QLabel, 
                             QComboBox, QSpinBox, QGroupBox, QHeaderView, 
                             QCheckBox, QLineEdit, QDoubleSpinBox, QFormLayout)
from PyQt5.QtCore import Qt, pyqtSignal
import struct

class RegisterTableWidget(QWidget):
    # Signal emitted when register values change
    register_changed = pyqtSignal(int, str, str)  # address, value, data_type
    
    def __init__(self, parent=None):
        super(RegisterTableWidget, self).__init__(parent)
        self.server_config = None
        self.modbus_server = None  # Reference to the actual server instance
        
        # Define data types for different register types with enhanced float options
        self.data_types = {
            "Holding Registers": [
                "INT16", "UINT16", "INT32", "UINT32", 
                "FLOAT32_BE_HW", "FLOAT32_BE_LW", "FLOAT32_LE_HW", "FLOAT32_LE_LW",
                "BOOL", "STRING"
            ],
            "Input Registers": [
                "INT16", "UINT16", "INT32", "UINT32", 
                "FLOAT32_BE_HW", "FLOAT32_BE_LW", "FLOAT32_LE_HW", "FLOAT32_LE_LW",
                "BOOL", "STRING"
            ],
            "Coils": ["BOOL"],
            "Discrete Inputs": ["BOOL"]
        }
        
        # Float configuration options
        self.float_configs = {
            "FLOAT32_BE_HW": {"byte_order": "big", "word_order": "high_first", "description": "Big-Endian, High Word First"},
            "FLOAT32_BE_LW": {"byte_order": "big", "word_order": "low_first", "description": "Big-Endian, Low Word First"},
            "FLOAT32_LE_HW": {"byte_order": "little", "word_order": "high_first", "description": "Little-Endian, High Word First"},
            "FLOAT32_LE_LW": {"byte_order": "little", "word_order": "low_first", "description": "Little-Endian, Low Word First"}
        }
        
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        
        # Register Monitor Section
        monitor_group = QGroupBox("Register Monitor & Editor")
        monitor_layout = QVBoxLayout()
        
        # Controls
        controls_layout = QHBoxLayout()
        
        # Register type selector
        controls_layout.addWidget(QLabel("Register Type:"))
        self.register_type_combo = QComboBox()
        self.register_type_combo.addItems([
            "Holding Registers", 
            "Input Registers", 
            "Coils", 
            "Discrete Inputs"
        ])
        self.register_type_combo.currentTextChanged.connect(self.refresh_table)
        controls_layout.addWidget(self.register_type_combo)
        
        controls_layout.addStretch()
        
        # Refresh button
        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.clicked.connect(self.refresh_table)
        controls_layout.addWidget(self.refresh_button)
        
        # Add register button
        self.add_button = QPushButton('Add Register')
        self.add_button.clicked.connect(self.add_register)
        controls_layout.addWidget(self.add_button)
        
        # Function codes info button
        self.fc_info_button = QPushButton('Function Codes')
        self.fc_info_button.clicked.connect(self.demonstrate_function_codes)
        self.fc_info_button.setToolTip('Show Modbus Function Code information')
        controls_layout.addWidget(self.fc_info_button)
        
        monitor_layout.addLayout(controls_layout)
        
        # Table with maximized address view
        self.table = QTableWidget(self)
        self.table.setColumnCount(3)  # Simplified: Address, Value, Data Type only
        self.table.setHorizontalHeaderLabels(['Address', 'Value', 'Data Type'])
        
        # Enable grid view for better visibility and maximize table size
        self.table.setShowGrid(True)
        self.table.setGridStyle(Qt.SolidLine)
        self.table.setAlternatingRowColors(True)
        
        # Optimize table for maximum view with scrolling
        self.table.verticalHeader().setDefaultSectionSize(25)  # Compact row height
        self.table.verticalHeader().setMinimumSectionSize(20)
        self.table.setWordWrap(False)  # Prevent text wrapping to keep rows compact
        
        # Enable horizontal scrolling for more address viewing
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.table.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.table.setHorizontalScrollMode(self.table.ScrollPerPixel)
        self.table.setVerticalScrollMode(self.table.ScrollPerPixel)
        
        # Connect cell change event to update server values
        self.table.itemChanged.connect(self.on_cell_changed)
        
        # Connect cell double-click for custom editors
        self.table.cellDoubleClicked.connect(self.on_cell_double_clicked)
        
        # Set fixed column widths to enable horizontal scrolling
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Fixed)  # Address - fixed width
        header.setSectionResizeMode(1, QHeaderView.Fixed)  # Value - fixed width  
        header.setSectionResizeMode(2, QHeaderView.Fixed)  # Data Type - fixed width
        
        # Set specific column widths for optimal scrolling
        self.table.setColumnWidth(0, 80)   # Address column
        self.table.setColumnWidth(1, 200)  # Value column - wider for multi-register values
        self.table.setColumnWidth(2, 120)  # Data Type column
        
        monitor_layout.addWidget(self.table)
        
        # Info label
        self.info_label = QLabel("Configure and start server to monitor registers")
        self.info_label.setStyleSheet("color: #666; font-style: italic; padding: 5px;")
        monitor_layout.addWidget(self.info_label)
        
        monitor_group.setLayout(monitor_layout)
        main_layout.addWidget(monitor_group)

    def update_server_config(self, register_config, modbus_server=None):
        """Update the widget with new server configuration and server instance"""
        self.server_config = register_config
        self.modbus_server = modbus_server  # Store reference to server
        self.refresh_table()
        
        if register_config:
            slave_id = register_config.get('slave_id', 1)
            self.info_label.setText(f"Server running - Slave ID: {slave_id}")
            self.info_label.setStyleSheet("color: green; font-weight: bold; padding: 5px;")
        else:
            self.info_label.setText("Server stopped")
            self.info_label.setStyleSheet("color: red; padding: 5px;")
            self.modbus_server = None

    def on_cell_double_clicked(self, row, column):
        """Handle double-click on cells for custom editors"""
        if column == 1:  # Value column
            self.edit_value_cell(row, column)
        elif column == 2:  # Data Type column
            self.edit_data_type_cell(row, column)
    
    def edit_value_cell(self, row, column):
        """Create custom editor for value based on data type"""
        data_type_item = self.table.item(row, 2)
        if not data_type_item:
            return
            
        data_type = data_type_item.text()
        current_value = self.table.item(row, column).text()
        
        # Create appropriate editor based on data type
        if data_type == "BOOL":
            checkbox = QCheckBox()
            checkbox.setChecked(current_value.lower() in ['true', '1', 'yes', 'on'])
            checkbox.stateChanged.connect(lambda state: self.update_bool_value(row, column, state))
            self.table.setCellWidget(row, column, checkbox)
            
        elif data_type in ["INT16", "UINT16"]:
            spinbox = QSpinBox()
            if data_type == "INT16":
                spinbox.setRange(-32768, 32767)
            else:
                spinbox.setRange(0, 65535)
            try:
                spinbox.setValue(int(current_value))
            except ValueError:
                spinbox.setValue(0)
            spinbox.valueChanged.connect(lambda value: self.update_int_value(row, column, value))
            self.table.setCellWidget(row, column, spinbox)
            
        elif data_type in ["INT32", "UINT32"]:
            spinbox = QSpinBox()
            if data_type == "INT32":
                spinbox.setRange(-2147483648, 2147483647)
            else:
                spinbox.setRange(0, 4294967295)
            try:
                spinbox.setValue(int(current_value))
            except ValueError:
                spinbox.setValue(0)
            spinbox.valueChanged.connect(lambda value: self.update_int_value(row, column, value))
            self.table.setCellWidget(row, column, spinbox)
            
        elif data_type.startswith("FLOAT32"):
            spinbox = QDoubleSpinBox()
            spinbox.setRange(-3.4e38, 3.4e38)
            spinbox.setDecimals(6)
            try:
                spinbox.setValue(float(current_value))
            except ValueError:
                spinbox.setValue(0.0)
            spinbox.valueChanged.connect(lambda value: self.update_float_value(row, column, value))
            self.table.setCellWidget(row, column, spinbox)
            
        elif data_type == "STRING":
            lineedit = QLineEdit()
            lineedit.setText(current_value)
            lineedit.textChanged.connect(lambda text: self.update_string_value(row, column, text))
            self.table.setCellWidget(row, column, lineedit)
    
    def edit_data_type_cell(self, row, column):
        """Create combo box for data type selection"""
        register_type_item = self.table.item(row, 3)
        if not register_type_item:
            return
            
        register_type = register_type_item.text()
        current_data_type = self.table.item(row, column).text()
        
        # Get available data types for this register type
        available_types = self.data_types.get(register_type, ["INT16"])
        
        combo = QComboBox()
        combo.addItems(available_types)
        if current_data_type in available_types:
            combo.setCurrentText(current_data_type)
        
        combo.currentTextChanged.connect(lambda new_type: self.update_data_type(row, column, new_type))
        self.table.setCellWidget(row, column, combo)
    
    def update_bool_value(self, row, column, state):
        """Update boolean value in table"""
        value = "True" if state == Qt.Checked else "False"
        self.table.setItem(row, column, QTableWidgetItem(value))
        
    def update_int_value(self, row, column, value):
        """Update integer value in table"""
        self.table.setItem(row, column, QTableWidgetItem(str(value)))
        
    def update_float_value(self, row, column, value):
        """Update float value in table"""
        self.table.setItem(row, column, QTableWidgetItem(str(value)))
        
    def update_string_value(self, row, column, text):
        """Update string value in table"""
        self.table.setItem(row, column, QTableWidgetItem(text))
        
    def update_data_type(self, row, column, new_type):
        """Update data type and reset value to default for new type"""
        self.table.setItem(row, column, QTableWidgetItem(new_type))
        
        # Reset value to default for new data type
        default_value = self.get_default_value_for_type(new_type)
        self.table.setItem(row, 1, QTableWidgetItem(default_value))
        
        # Emit signal for external listeners
        address_item = self.table.item(row, 0)
        if address_item:
            address = int(address_item.text())
            self.register_changed.emit(address, default_value, new_type)
    
    def get_default_value_for_type(self, data_type):
        """Get default value for a data type"""
        defaults = {
            "BOOL": "False",
            "INT16": "0",
            "UINT16": "0", 
            "INT32": "0",
            "UINT32": "0",
            "STRING": ""
        }
        
        # Handle all float types
        if data_type.startswith("FLOAT32"):
            return "0.0"
            
        return defaults.get(data_type, "0")

    def on_cell_changed(self, item):
        """Handle cell value changes and update server datastore"""
        if not self.modbus_server or not self.modbus_server.context:
            return
            
        # Only handle value column changes (column 1)
        if item.column() != 1:
            return
            
        try:
            row = item.row()
            
            # Get address from first column
            addr_item = self.table.item(row, 0)
            if not addr_item:
                return
            address = int(addr_item.text())
            
            # Get data type from third column
            data_type_item = self.table.item(row, 2)
            data_type = data_type_item.text() if data_type_item else "INT16"
            
            # Get register type from fourth column
            type_item = self.table.item(row, 3)
            if not type_item:
                return
            register_type = type_item.text()
            
            # Get new value and validate based on data type
            new_value = item.text()
            validated_value = self.validate_and_convert_value(new_value, data_type)
            
            if validated_value is None:
                QMessageBox.warning(self, "Invalid Value", 
                                  f"Invalid value '{new_value}' for data type '{data_type}'")
                # Revert to previous value
                item.setText(self.get_default_value_for_type(data_type))
                return
            
            # Write value to server datastore
            success = self.write_value_to_server(register_type, address, validated_value, data_type)
            
            if success:
                print(f"DEBUG: Updated {register_type} at address {address} to {validated_value} ({data_type})")
                # Optionally change item color to indicate successful update
                item.setBackground(Qt.lightGray)
                # Emit signal for external listeners
                self.register_changed.emit(address, str(validated_value), data_type)
            else:
                print(f"DEBUG: Failed to update {register_type} at address {address}")
                QMessageBox.warning(self, "Update Failed", 
                                  f"Failed to update register at address {address}")
                
        except Exception as e:
            print(f"DEBUG: Error in on_cell_changed: {e}")
    

    
    def show_float_config_dialog(self):
        """Show dialog explaining float configuration options"""
        dialog_text = """
<h3>Float Configuration Options</h3>
<p>32-bit float values use two 16-bit registers with configurable byte and word order:</p>

<h4>Byte Order:</h4>
<ul>
<li><b>Big-Endian (BE):</b> Most significant byte first within each word</li>
<li><b>Little-Endian (LE):</b> Least significant byte first within each word</li>
</ul>

<h4>Word Order:</h4>
<ul>
<li><b>High Word First (HW):</b> Register[n] = high 16 bits, Register[n+1] = low 16 bits</li>
<li><b>Low Word First (LW):</b> Register[n] = low 16 bits, Register[n+1] = high 16 bits</li>
</ul>

<h4>Data Types:</h4>
<ul>
<li><b>FLOAT32_BE_HW:</b> Big-Endian bytes, High word at lower address</li>
<li><b>FLOAT32_BE_LW:</b> Big-Endian bytes, Low word at lower address</li>
<li><b>FLOAT32_LE_HW:</b> Little-Endian bytes, High word at lower address</li>
<li><b>FLOAT32_LE_LW:</b> Little-Endian bytes, Low word at lower address</li>
</ul>

<p><b>Note:</b> Float values always occupy two consecutive registers starting at the specified address.</p>
        """
        
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Float Configuration Guide")
        msg_box.setText(dialog_text)
        msg_box.setTextFormat(Qt.RichText)
        msg_box.setStandardButtons(QMessageBox.Ok)
        msg_box.exec_()
    
    def validate_and_convert_value(self, value_str, data_type):
        """Validate and convert value based on data type"""
        try:
            if data_type == "BOOL":
                return value_str.lower() in ['true', '1', 'yes', 'on']
            elif data_type == "INT16":
                val = int(value_str)
                return val if -32768 <= val <= 32767 else None
            elif data_type == "UINT16":
                val = int(value_str)
                return val if 0 <= val <= 65535 else None
            elif data_type == "INT32":
                val = int(value_str)
                return val if -2147483648 <= val <= 2147483647 else None
            elif data_type == "UINT32":
                val = int(value_str)
                return val if 0 <= val <= 4294967295 else None
            elif data_type.startswith("FLOAT32"):
                return float(value_str)
            elif data_type == "STRING":
                return value_str
            else:
                return int(value_str)  # Default to integer
        except (ValueError, TypeError):
            return None

    def write_value_to_server(self, register_type, address, value, data_type):
        """Write a value to the server's datastore using proper Modbus function codes"""
        if not self.modbus_server or not self.modbus_server.context:
            return False
        
        # Log function code usage based on register type
        if register_type == "Coils":
            if isinstance(value, (list, tuple)):
                print(f"DEBUG: Using FC 15 (Write Multiple Coils) - Address: {address}, Count: {len(value)}")
            else:
                print(f"DEBUG: Using FC 05 (Write Single Coil) - Address: {address}, Value: {value}")
        elif register_type == "Holding Registers":
            if data_type in ["INT32", "UINT32"] or data_type.startswith("FLOAT32"):
                print(f"DEBUG: Using FC 16 (Write Multiple Registers) - Address: {address}, Count: 2 (multi-register)")
            else:
                print(f"DEBUG: Using FC 06 (Write Single Register) - Address: {address}, Value: {value}")
        elif register_type == "Input Registers":
            print(f"DEBUG: Input Registers are read-only (FC 04 only)")
        elif register_type == "Discrete Inputs":
            print(f"DEBUG: Discrete Inputs are read-only (FC 02 only)")
            
        try:
            slave_id = self.server_config.get('slave_id', 1)
            # Access device context using correct pymodbus 3.x API
            device_context = self.modbus_server.context[slave_id]
            
            if not device_context:
                return False
            
            # Handle different data types and register types
            if register_type in ["Holding Registers", "Input Registers"]:
                # Get the appropriate datastore
                if "Holding" in register_type:
                    datastore = device_context.store['h']
                else:
                    datastore = device_context.store['i']
                
                # Convert based on data type
                if data_type in ["INT16", "UINT16"]:
                    datastore.setValues(address, [int(value)])
                elif data_type in ["INT32", "UINT32"]:
                    # For 32-bit values, split into two 16-bit registers
                    int_val = int(value)
                    low_word = int_val & 0xFFFF
                    high_word = (int_val >> 16) & 0xFFFF
                    datastore.setValues(address, [low_word, high_word])
                elif data_type.startswith("FLOAT32"):
                    # Convert float with configurable byte and word order
                    words = self.convert_float_to_words(float(value), data_type)
                    datastore.setValues(address, words)
                elif data_type == "BOOL":
                    datastore.setValues(address, [1 if value else 0])
                elif data_type == "STRING":
                    # Convert string to ASCII values
                    ascii_values = [ord(c) for c in str(value)[:20]]  # Limit to 20 chars
                    # Pad with zeros if needed
                    while len(ascii_values) < ((len(ascii_values) + 1) // 2) * 2:
                        ascii_values.append(0)
                    datastore.setValues(address, ascii_values)
                else:
                    datastore.setValues(address, [int(value)])
                    
            elif register_type in ["Coils", "Discrete Inputs"]:
                # Convert to boolean for coils/discrete inputs
                bool_value = bool(value) if data_type == "BOOL" else bool(int(value))
                
                # Write to appropriate datastore
                if "Coils" in register_type:
                    datastore = device_context.store['c']
                else:
                    datastore = device_context.store['d']
                    
                datastore.setValues(address, [bool_value])
            
            return True
            
        except Exception as e:
            print(f"DEBUG: Error writing value to server: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def demonstrate_function_codes(self):
        """Demonstrate proper Modbus function code usage"""
        print("📊 Demonstrating Modbus Function Code Usage:")
        print("=" * 60)
        
        function_code_examples = {
            "FC 01": "Read Coils - Used when reading coil status (ON/OFF)",
            "FC 02": "Read Discrete Inputs - Used when reading discrete input status", 
            "FC 03": "Read Holding Registers - Used when reading holding register values",
            "FC 04": "Read Input Registers - Used when reading input register values",
            "FC 05": "Write Single Coil - Used when writing one coil (ON=0xFF00, OFF=0x0000)",
            "FC 06": "Write Single Register - Used when writing one 16-bit register",
            "FC 15": "Write Multiple Coils - Used when writing multiple coils at once",
            "FC 16": "Write Multiple Registers - Used for multi-register data (INT32, FLOAT32)"
        }
        
        for fc, description in function_code_examples.items():
            print(f"✅ {fc}: {description}")
        
        print("=" * 60)
        print("🔧 This simulator automatically selects the correct function code based on:")
        print("  • Register type (Coils, Discrete Inputs, Holding Registers, Input Registers)")
        print("  • Data type (INT16, INT32, FLOAT32, etc.)")
        print("  • Operation (single vs multiple register writes)")
        print("  • Read-only constraints (Input Registers, Discrete Inputs)")
    
    def convert_float_to_words(self, float_value, data_type):
        """Convert float value to two 16-bit words based on configuration"""
        # Get byte order and word order from data type
        byte_order = 'big' if '_BE_' in data_type else 'little'
        word_order = 'high_first' if '_HW' in data_type else 'low_first'
        
        # Pack float as IEEE 754 with specified byte order
        endian_char = '>' if byte_order == 'big' else '<'
        float_bytes = struct.pack(f'{endian_char}f', float_value)
        
        # Unpack as two 16-bit words with same endianness
        words = struct.unpack(f'{endian_char}HH', float_bytes)
        
        # Arrange words based on word order
        if word_order == 'high_first':
            return [words[0], words[1]]  # High word first, then low word
        else:
            return [words[1], words[0]]  # Low word first, then high word
    
    def convert_words_to_float(self, word1, word2, data_type):
        """Convert two 16-bit words to float value based on configuration"""
        # Get byte order and word order from data type
        byte_order = 'big' if '_BE_' in data_type else 'little'
        word_order = 'high_first' if '_HW' in data_type else 'low_first'
        
        # Arrange words based on word order
        if word_order == 'high_first':
            high_word, low_word = word1, word2
        else:
            low_word, high_word = word1, word2
        
        # Pack words as bytes with specified endianness
        endian_char = '>' if byte_order == 'big' else '<'
        float_bytes = struct.pack(f'{endian_char}HH', high_word, low_word)
        
        # Unpack as float
        return struct.unpack(f'{endian_char}f', float_bytes)[0]

    def read_multi_register_value(self, datastore, address, data_type):
        """Read multi-register values (INT32, FLOAT32) from datastore"""
        try:
            if data_type in ["INT32", "UINT32"] or data_type.startswith("FLOAT32"):
                # Read two consecutive registers
                raw_values = datastore.getValues(address, 2)
                
                if data_type == "INT32":
                    # Combine two 16-bit registers into signed 32-bit integer
                    combined = (raw_values[1] << 16) | raw_values[0]
                    # Convert to signed 32-bit
                    if combined >= 2**31:
                        combined -= 2**32
                    return f"{combined} [{raw_values[0]:04X},{raw_values[1]:04X}]"
                    
                elif data_type == "UINT32":
                    # Combine two 16-bit registers into unsigned 32-bit integer
                    combined = (raw_values[1] << 16) | raw_values[0]
                    return f"{combined} [{raw_values[0]:04X},{raw_values[1]:04X}]"
                    
                elif data_type.startswith("FLOAT32"):
                    # Convert using our float conversion method
                    float_value = self.convert_words_to_float(raw_values[0], raw_values[1], data_type)
                    return f"{float_value:.6f} [{raw_values[0]:04X},{raw_values[1]:04X}]"
                    
            else:
                # Single register value
                value = datastore.getValues(address, 1)[0]
                return str(value)
                
        except Exception as e:
            print(f"DEBUG: Error reading multi-register value: {e}")
            return "0"
    
    def get_register_values_from_server(self, register_type, start_addr, count):
        """Read actual values from the running Modbus server"""
        if not self.modbus_server or not self.modbus_server.context:
            return None
            
        try:
            slave_id = self.server_config.get('slave_id', 1)
            # Access device context using correct pymodbus 3.x API
            device_context = self.modbus_server.context[slave_id]
            
            if not device_context:
                print(f"DEBUG: No device context found for slave ID {slave_id}")
                return None
            
            values = []
            
            # Read values based on register type - using store attribute
            if register_type == "Holding Registers":
                datastore = device_context.store['h']  # holding registers
                addr = start_addr
                while addr < start_addr + count:
                    try:
                        # For this demo, assume INT16 for simplicity, but could be enhanced
                        # to detect data type from table or configuration
                        value = datastore.getValues(addr, 1)[0]
                        values.append(str(value))
                        addr += 1
                    except:
                        values.append("0")
                        addr += 1
                        
            elif register_type == "Input Registers":
                datastore = device_context.store['i']  # input registers
                for addr in range(start_addr, start_addr + count):
                    try:
                        value = datastore.getValues(addr, 1)[0]
                        values.append(str(value))
                    except:
                        values.append("0")
                        
            elif register_type == "Coils":
                datastore = device_context.store['c']  # coils
                for addr in range(start_addr, start_addr + count):
                    try:
                        value = datastore.getValues(addr, 1)[0]
                        values.append("True" if value else "False")
                    except:
                        values.append("False")
                        
            elif register_type == "Discrete Inputs":
                datastore = device_context.store['d']  # discrete inputs
                for addr in range(start_addr, start_addr + count):
                    try:
                        value = datastore.getValues(addr, 1)[0]
                        values.append("True" if value else "False")
                    except:
                        values.append("False")
            
            return values
            
        except Exception as e:
            print(f"DEBUG: Error reading values from server: {e}")
            import traceback
            traceback.print_exc()
            return None

    def refresh_table(self):
        """Refresh the table based on current register type selection"""
        self.table.setRowCount(0)
        
        if not self.server_config:
            return
            
        register_type = self.register_type_combo.currentText()
        
        # Map UI names to config keys
        type_mapping = {
            "Holding Registers": "holding_registers",
            "Input Registers": "input_registers", 
            "Coils": "coils",
            "Discrete Inputs": "discrete_inputs"
        }
        
        config_key = type_mapping.get(register_type)
        if not config_key or config_key not in self.server_config:
            return
            
        reg_config = self.server_config[config_key]
        start_addr = reg_config['start']
        count = reg_config['count']
        
        # Try to get actual values from running server
        actual_values = self.get_register_values_from_server(register_type, start_addr, count)
        
        # Populate table with register addresses, handling multi-register data types
        addr = start_addr
        table_row = 0
        
        while addr < start_addr + count and table_row < count:
            row_position = self.table.rowCount()
            self.table.insertRow(row_position)
            
            address = addr
            
            # Address (read-only)
            addr_item = QTableWidgetItem(str(address))
            addr_item.setFlags(addr_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row_position, 0, addr_item)
            
            # Determine data type and value based on position for demonstration
            demo_data_type = "INT16"  # Default
            demo_value = "0"
            register_span = 1
            
            # Add some sample multi-register data for demonstration
            if register_type == "Holding Registers":
                if table_row % 8 == 0 and addr + 1 < start_addr + count:  # Every 8th register as INT32
                    demo_data_type = "INT32"
                    demo_value = f"1234567 [04D2,12D6]"  # Show combined value and raw registers
                    register_span = 2
                elif table_row % 8 == 2 and addr + 1 < start_addr + count:  # UINT32 example
                    demo_data_type = "UINT32"
                    demo_value = f"4000000000 [EE6B,1DCD]"  # Show combined value and raw registers
                    register_span = 2
                elif table_row % 8 == 4 and addr + 1 < start_addr + count:  # FLOAT32 example
                    demo_data_type = "FLOAT32_BE_HW"
                    demo_value = f"3.141593 [4049,0FDB]"  # Show float value and raw registers
                    register_span = 2
                elif table_row % 8 == 6:  # BOOL example
                    demo_data_type = "BOOL"
                    demo_value = "True"
            
            # Use actual values if available, otherwise use demo values
            if actual_values and table_row < len(actual_values):
                if demo_data_type in ["INT32", "UINT32"] or demo_data_type.startswith("FLOAT32"):
                    # For multi-register types, try to read the combined value
                    if self.modbus_server and register_type == "Holding Registers":
                        try:
                            device_context = self.modbus_server.context[self.server_config.get('slave_id', 1)]
                            datastore = device_context.store['h']
                            current_value = self.read_multi_register_value(datastore, address, demo_data_type)
                        except:
                            current_value = demo_value
                    else:
                        current_value = demo_value
                else:
                    current_value = actual_values[table_row]
            else:
                current_value = demo_value if demo_data_type != "INT16" else ("0" if "Register" in register_type else "False")
                
            value_item = QTableWidgetItem(current_value)
            if "Input" in register_type or "Discrete Input" in register_type:
                value_item.setFlags(value_item.flags() & ~Qt.ItemIsEditable)
                value_item.setToolTip("Read-only register")
            else:
                value_item.setToolTip("Double-click to edit (will update server)")
            self.table.setItem(row_position, 1, value_item)
            
            # Data Type (editable for writable registers) - use demo data type or default
            if register_type in ["Coils", "Discrete Inputs"]:
                final_data_type = "BOOL"
            else:
                final_data_type = demo_data_type
            
            data_type_item = QTableWidgetItem(final_data_type)
            if 'Input' in register_type or 'Discrete Input' in register_type:
                data_type_item.setFlags(data_type_item.flags() & ~Qt.ItemIsEditable)
                fc_info = "FC 04 (Read Input Registers)" if 'Input' in register_type else "FC 02 (Read Discrete Inputs)"
                data_type_item.setToolTip(f'Read-only register - {fc_info}')
            else:
                if register_type == "Coils":
                    fc_info = "FC 01/05/15 (Read/Write Coils)"
                else:  # Holding Registers
                    if final_data_type in ["INT32", "UINT32"] or final_data_type.startswith("FLOAT32"):
                        fc_info = "FC 03/16 (Read/Write Multiple Registers)"
                    else:
                        fc_info = "FC 03/06 (Read/Write Single Register)"
                data_type_item.setToolTip(f'Double-click to change data type - {fc_info}')
            self.table.setItem(row_position, 2, data_type_item)
            
            # Move to next address, skipping if multi-register type
            addr += register_span
            table_row += 1

    def add_register(self):
        """Add a custom register entry"""
        if not self.server_config:
            QMessageBox.warning(self, "No Server Configuration", 
                              "Please start the server first to add registers.")
            return
            
        row_position = self.table.rowCount()
        self.table.insertRow(row_position)
        
        register_type = self.register_type_combo.currentText()
        
        # Address (editable for custom entries)
        self.table.setItem(row_position, 0, QTableWidgetItem('0'))
        
        # Value
        default_value = "0" if "Register" in register_type else "False"
        value_item = QTableWidgetItem(default_value)
        value_item.setToolTip("Double-click to edit value")
        self.table.setItem(row_position, 1, value_item)
        
        # Data Type
        default_data_type = "BOOL" if register_type in ["Coils", "Discrete Inputs"] else "INT16"
        data_type_item = QTableWidgetItem(default_data_type)
        data_type_item.setToolTip("Double-click to change data type")
        self.table.setItem(row_position, 2, data_type_item)

    def get_registers(self):
        """Get all register data from the table"""
        registers = []
        for row in range(self.table.rowCount()):
            address = self.table.item(row, 0).text() if self.table.item(row, 0) else "0"
            value = self.table.item(row, 1).text() if self.table.item(row, 1) else "0"
            data_type = self.table.item(row, 2).text() if self.table.item(row, 2) else "INT16"
            registers.append((address, value, data_type))
        return registers

    def clear_table(self):
        """Clear all register data"""
        self.table.setRowCount(0)
        self.server_config = None
        
    def show_error(self, message):
        QMessageBox.critical(self, 'Error', message)