"""
Simulation Control Widget for Dynamic Value Simulation
=======================================================

Provides UI controls for:
- Starting/stopping simulations
- Configuring simulation patterns
- Manual value overrides
- Real-time monitoring
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QComboBox, QSpinBox, QDoubleSpinBox,
    QPushButton, QCheckBox, QGroupBox, QSlider,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QTabWidget, QTextEdit, QProgressBar
)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QColor

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from simulation.behavior_simulator import (
    DynamicValueSimulator, SimulationPattern, DeviceState, SimulationConfig
)


class SimulationControlWidget(QWidget):
    """Control widget for dynamic value simulation"""
    
    simulation_config_changed = pyqtSignal(dict)
    
    def __init__(self, data_store):
        super().__init__()
        self.data_store = data_store
        self.simulator = DynamicValueSimulator(data_store)
        
        self.init_ui()
        self.connect_signals()
        
        # Status update timer
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.update_status_display)
        self.status_timer.start(1000)  # Update every second
    
    def init_ui(self):
        """Initialize the user interface"""
        layout = QVBoxLayout(self)
        
        # Main control buttons
        control_layout = QHBoxLayout()
        
        self.start_button = QPushButton("▶️ Start Simulation")
        self.start_button.clicked.connect(self.start_simulation)
        self.start_button.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; }")
        
        self.stop_button = QPushButton("⏹️ Stop Simulation")
        self.stop_button.clicked.connect(self.stop_simulation)
        self.stop_button.setEnabled(False)
        self.stop_button.setStyleSheet("QPushButton { background-color: #f44336; color: white; }")
        
        self.preset_button = QPushButton("🎯 Load Presets")
        self.preset_button.clicked.connect(self.load_presets)
        
        control_layout.addWidget(self.start_button)
        control_layout.addWidget(self.stop_button)
        control_layout.addWidget(self.preset_button)
        control_layout.addStretch()
        
        layout.addLayout(control_layout)
        
        # Tabbed interface
        tab_widget = QTabWidget()
        
        # Simulation Configuration Tab
        config_tab = self.create_config_tab()
        tab_widget.addTab(config_tab, "📊 Configuration")
        
        # Active Simulations Tab
        active_tab = self.create_active_simulations_tab()
        tab_widget.addTab(active_tab, "🔄 Active Simulations")
        
        # Device States Tab
        device_tab = self.create_device_states_tab()
        tab_widget.addTab(device_tab, "🏭 Device States")
        
        # Status Monitor Tab
        status_tab = self.create_status_tab()
        tab_widget.addTab(status_tab, "📈 Status Monitor")
        
        layout.addWidget(tab_widget)
    
    def create_config_tab(self):
        """Create simulation configuration tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Configuration form
        config_group = QGroupBox("Add New Simulation")
        config_layout = QGridLayout(config_group)
        
        # Address input
        config_layout.addWidget(QLabel("Address:"), 0, 0)
        self.address_spin = QSpinBox()
        self.address_spin.setRange(0, 9999)
        config_layout.addWidget(self.address_spin, 0, 1)
        
        # Data type selection
        config_layout.addWidget(QLabel("Data Type:"), 0, 2)
        self.data_type_combo = QComboBox()
        self.data_type_combo.addItems([
            "coil", "discrete_input", "input_register", "holding_register"
        ])
        config_layout.addWidget(self.data_type_combo, 0, 3)
        
        # Pattern selection
        config_layout.addWidget(QLabel("Pattern:"), 1, 0)
        self.pattern_combo = QComboBox()
        self.pattern_combo.addItems([
            "static", "random", "ramp", "sine_wave", "square_wave", "sawtooth", "device_state"
        ])
        self.pattern_combo.currentTextChanged.connect(self.on_pattern_changed)
        config_layout.addWidget(self.pattern_combo, 1, 1)
        
        # Min/Max values
        config_layout.addWidget(QLabel("Min Value:"), 1, 2)
        self.min_value_spin = QDoubleSpinBox()
        self.min_value_spin.setRange(-99999, 99999)
        self.min_value_spin.setValue(0)
        config_layout.addWidget(self.min_value_spin, 1, 3)
        
        config_layout.addWidget(QLabel("Max Value:"), 2, 0)
        self.max_value_spin = QDoubleSpinBox()
        self.max_value_spin.setRange(-99999, 99999)
        self.max_value_spin.setValue(100)
        config_layout.addWidget(self.max_value_spin, 2, 1)
        
        # Frequency
        config_layout.addWidget(QLabel("Frequency (Hz):"), 2, 2)
        self.frequency_spin = QDoubleSpinBox()
        self.frequency_spin.setRange(0.01, 10.0)
        self.frequency_spin.setValue(1.0)
        self.frequency_spin.setSingleStep(0.1)
        config_layout.addWidget(self.frequency_spin, 2, 3)
        
        # Add button
        add_button = QPushButton("➕ Add Simulation")
        add_button.clicked.connect(self.add_simulation)
        config_layout.addWidget(add_button, 3, 0, 1, 4)
        
        layout.addWidget(config_group)
        
        # Manual override section
        override_group = QGroupBox("Manual Override")
        override_layout = QGridLayout(override_group)
        
        override_layout.addWidget(QLabel("Address:"), 0, 0)
        self.override_address_spin = QSpinBox()
        self.override_address_spin.setRange(0, 9999)
        override_layout.addWidget(self.override_address_spin, 0, 1)
        
        override_layout.addWidget(QLabel("Value:"), 0, 2)
        self.override_value_spin = QDoubleSpinBox()
        self.override_value_spin.setRange(-99999, 99999)
        override_layout.addWidget(self.override_value_spin, 0, 3)
        
        self.override_button = QPushButton("✋ Set Override")
        self.override_button.clicked.connect(self.set_override)
        override_layout.addWidget(self.override_button, 1, 0, 1, 2)
        
        self.clear_override_button = QPushButton("🔄 Clear Override")
        self.clear_override_button.clicked.connect(self.clear_override)
        override_layout.addWidget(self.clear_override_button, 1, 2, 1, 2)
        
        layout.addWidget(override_group)
        layout.addStretch()
        
        return widget
    
    def create_active_simulations_tab(self):
        """Create active simulations monitoring tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Simulations table
        self.simulations_table = QTableWidget()
        self.simulations_table.setColumnCount(8)
        self.simulations_table.setHorizontalHeaderLabels([
            "Address", "Data Type", "Pattern", "Current Value", 
            "Min", "Max", "Frequency", "Override"
        ])
        
        header = self.simulations_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)
        
        layout.addWidget(self.simulations_table)
        
        # Control buttons for table
        table_controls = QHBoxLayout()
        
        refresh_button = QPushButton("🔄 Refresh")
        refresh_button.clicked.connect(self.refresh_simulations_table)
        table_controls.addWidget(refresh_button)
        
        remove_button = QPushButton("❌ Remove Selected")
        remove_button.clicked.connect(self.remove_selected_simulation)
        table_controls.addWidget(remove_button)
        
        table_controls.addStretch()
        layout.addLayout(table_controls)
        
        return widget
    
    def create_device_states_tab(self):
        """Create device states monitoring tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Device state display
        state_group = QGroupBox("Device State Simulation")
        state_layout = QGridLayout(state_group)
        
        state_layout.addWidget(QLabel("Current State:"), 0, 0)
        self.device_state_label = QLabel("NORMAL")
        self.device_state_label.setStyleSheet("QLabel { color: green; font-weight: bold; }")
        state_layout.addWidget(self.device_state_label, 0, 1)
        
        state_layout.addWidget(QLabel("State Duration:"), 0, 2)
        self.state_duration_label = QLabel("0 seconds")
        state_layout.addWidget(self.state_duration_label, 0, 3)
        
        state_layout.addWidget(QLabel("Change Probability:"), 1, 0)
        self.probability_slider = QSlider(Qt.Horizontal)
        self.probability_slider.setRange(0, 10)
        self.probability_slider.setValue(1)
        self.probability_slider.valueChanged.connect(self.update_state_probability)
        state_layout.addWidget(self.probability_slider, 1, 1)
        
        self.probability_label = QLabel("1%")
        state_layout.addWidget(self.probability_label, 1, 2)
        
        # Manual state control
        manual_state_button = QPushButton("🔄 Force State Change")
        manual_state_button.clicked.connect(self.force_state_change)
        state_layout.addWidget(manual_state_button, 1, 3)
        
        layout.addWidget(state_group)
        
        # State history
        history_group = QGroupBox("State History")
        history_layout = QVBoxLayout(history_group)
        
        self.state_history = QTextEdit()
        self.state_history.setMaximumHeight(200)
        self.state_history.setReadOnly(True)
        history_layout.addWidget(self.state_history)
        
        layout.addWidget(history_group)
        layout.addStretch()
        
        return widget
    
    def create_status_tab(self):
        """Create status monitoring tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Status indicators
        status_group = QGroupBox("Simulation Status")
        status_layout = QGridLayout(status_group)
        
        status_layout.addWidget(QLabel("Running:"), 0, 0)
        self.running_label = QLabel("❌ Stopped")
        status_layout.addWidget(self.running_label, 0, 1)
        
        status_layout.addWidget(QLabel("Simulation Time:"), 0, 2)
        self.sim_time_label = QLabel("0.0 seconds")
        status_layout.addWidget(self.sim_time_label, 0, 3)
        
        status_layout.addWidget(QLabel("Active Simulations:"), 1, 0)
        self.active_count_label = QLabel("0")
        status_layout.addWidget(self.active_count_label, 1, 1)
        
        status_layout.addWidget(QLabel("Manual Overrides:"), 1, 2)
        self.override_count_label = QLabel("0")
        status_layout.addWidget(self.override_count_label, 1, 3)
        
        layout.addWidget(status_group)
        
        # Performance metrics
        perf_group = QGroupBox("Performance Metrics")
        perf_layout = QVBoxLayout(perf_group)
        
        self.cpu_usage_bar = QProgressBar()
        self.cpu_usage_bar.setRange(0, 100)
        perf_layout.addWidget(QLabel("CPU Usage:"))
        perf_layout.addWidget(self.cpu_usage_bar)
        
        self.memory_usage_bar = QProgressBar()
        self.memory_usage_bar.setRange(0, 100)
        perf_layout.addWidget(QLabel("Memory Usage:"))
        perf_layout.addWidget(self.memory_usage_bar)
        
        layout.addWidget(perf_group)
        layout.addStretch()
        
        return widget
    
    def connect_signals(self):
        """Connect simulator signals to UI updates"""
        self.simulator.value_updated.connect(self.on_value_updated)
        self.simulator.simulation_started.connect(self.on_simulation_started)
        self.simulator.simulation_stopped.connect(self.on_simulation_stopped)
    
    def start_simulation(self):
        """Start the simulation"""
        self.simulator.start_simulation()
    
    def stop_simulation(self):
        """Stop the simulation"""
        self.simulator.stop_simulation()
    
    def load_presets(self):
        """Load preset simulation configurations"""
        self.simulator.create_preset_simulations()
        self.refresh_simulations_table()
    
    def add_simulation(self):
        """Add a new simulation configuration"""
        config = SimulationConfig(
            address=self.address_spin.value(),
            data_type=self.data_type_combo.currentText(),
            pattern=SimulationPattern(self.pattern_combo.currentText()),
            min_value=self.min_value_spin.value(),
            max_value=self.max_value_spin.value(),
            frequency=self.frequency_spin.value()
        )
        
        self.simulator.add_simulation(config)
        self.refresh_simulations_table()
    
    def set_override(self):
        """Set manual override for an address"""
        address = self.override_address_spin.value()
        value = self.override_value_spin.value()
        self.simulator.set_manual_override(address, value)
        self.refresh_simulations_table()
    
    def clear_override(self):
        """Clear manual override for an address"""
        address = self.override_address_spin.value()
        self.simulator.clear_manual_override(address)
        self.refresh_simulations_table()
    
    def refresh_simulations_table(self):
        """Refresh the simulations table"""
        configs = self.simulator.simulation_configs
        self.simulations_table.setRowCount(len(configs))
        
        for row, (address, config) in enumerate(configs.items()):
            self.simulations_table.setItem(row, 0, QTableWidgetItem(str(address)))
            self.simulations_table.setItem(row, 1, QTableWidgetItem(config.data_type))
            self.simulations_table.setItem(row, 2, QTableWidgetItem(config.pattern.value))
            self.simulations_table.setItem(row, 3, QTableWidgetItem("--"))  # Will be updated by timer
            self.simulations_table.setItem(row, 4, QTableWidgetItem(str(config.min_value)))
            self.simulations_table.setItem(row, 5, QTableWidgetItem(str(config.max_value)))
            self.simulations_table.setItem(row, 6, QTableWidgetItem(str(config.frequency)))
            self.simulations_table.setItem(row, 7, QTableWidgetItem("Yes" if config.manual_override else "No"))
    
    def remove_selected_simulation(self):
        """Remove selected simulation from table"""
        current_row = self.simulations_table.currentRow()
        if current_row >= 0:
            address_item = self.simulations_table.item(current_row, 0)
            if address_item:
                address = int(address_item.text())
                self.simulator.remove_simulation(address)
                self.refresh_simulations_table()
    
    def update_status_display(self):
        """Update status display with current simulation info"""
        status = self.simulator.get_simulation_status()
        
        # Update status labels
        if status['running']:
            self.running_label.setText("✅ Running")
            self.running_label.setStyleSheet("QLabel { color: green; }")
        else:
            self.running_label.setText("❌ Stopped")
            self.running_label.setStyleSheet("QLabel { color: red; }")
        
        self.sim_time_label.setText(f"{status['simulation_time']:.1f} seconds")
        self.active_count_label.setText(str(status['active_simulations']))
        self.override_count_label.setText(str(status['manual_overrides']))
        
        # Update device state
        device_state = status['device_state'].upper()
        self.device_state_label.setText(device_state)
        
        # Color code device state
        state_colors = {
            'NORMAL': 'green',
            'WARNING': 'orange', 
            'ALARM': 'red',
            'FAULT': 'darkred',
            'OFFLINE': 'gray',
            'MAINTENANCE': 'blue'
        }
        color = state_colors.get(device_state, 'black')
        self.device_state_label.setStyleSheet(f"QLabel {{ color: {color}; font-weight: bold; }}")
        
        self.state_duration_label.setText(f"{status['device_state_duration']} updates")
        
        # Update performance bars (simulated for demo)
        import random
        self.cpu_usage_bar.setValue(random.randint(10, 30))
        self.memory_usage_bar.setValue(random.randint(20, 40))
    
    def on_pattern_changed(self, pattern):
        """Handle pattern selection change"""
        # Enable/disable relevant controls based on pattern
        is_wave_pattern = pattern in ['sine_wave', 'square_wave', 'sawtooth']
        self.frequency_spin.setEnabled(is_wave_pattern or pattern == 'ramp')
        
        if pattern == 'device_state':
            self.min_value_spin.setEnabled(False)
            self.max_value_spin.setEnabled(False)
        else:
            self.min_value_spin.setEnabled(True)
            self.max_value_spin.setEnabled(True)
    
    def update_state_probability(self, value):
        """Update device state change probability"""
        probability = value / 100.0
        self.probability_label.setText(f"{value}%")
        self.simulator.device_simulator.state_change_probability = probability
    
    def force_state_change(self):
        """Force a device state change"""
        self.simulator.device_simulator.state_change_probability = 1.0  # Force change
        self.simulator.device_simulator.update_state()
        self.simulator.device_simulator.state_change_probability = self.probability_slider.value() / 100.0  # Restore
    
    def on_value_updated(self, address, data_type, value):
        """Handle value update from simulator"""
        # Update simulations table with current values
        for row in range(self.simulations_table.rowCount()):
            addr_item = self.simulations_table.item(row, 0)
            type_item = self.simulations_table.item(row, 1)
            
            if (addr_item and type_item and 
                int(addr_item.text()) == address and 
                type_item.text() == data_type):
                
                value_str = str(value)
                if isinstance(value, float):
                    value_str = f"{value:.2f}"
                
                self.simulations_table.setItem(row, 3, QTableWidgetItem(value_str))
                break
    
    def on_simulation_started(self):
        """Handle simulation started signal"""
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        
        # Add to state history
        self.state_history.append("▶️ Simulation started")
    
    def on_simulation_stopped(self):
        """Handle simulation stopped signal"""
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        
        # Add to state history
        self.state_history.append("⏹️ Simulation stopped")


if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication
    
    # Mock data store for testing
    class MockDataStore:
        def write_coils(self, address, values): pass
        def simulate_discrete_input(self, address, value): pass
        def simulate_input_register(self, address, value): pass
        def write_holding_registers(self, address, values): pass
    
    app = QApplication(sys.argv)
    
    mock_store = MockDataStore()
    widget = SimulationControlWidget(mock_store)
    widget.show()
    
    sys.exit(app.exec_())