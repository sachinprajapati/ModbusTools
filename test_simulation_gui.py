#!/usr/bin/env python3
"""
GUI Test for Dynamic Value Simulation
=====================================

Tests the complete simulation system with GUI integration
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget
from PyQt5.QtCore import QTimer

from simulation.behavior_simulator import DynamicValueSimulator, SimulationConfig, SimulationPattern
from ui.widgets.simulation_control import SimulationControlWidget


class MockDataStore:
    """Mock data store for GUI testing"""
    
    def __init__(self):
        self.values = {}
        self.update_count = 0
    
    def write_coils(self, address, values):
        """Write coils"""
        for i, value in enumerate(values):
            self.values[f"coil_{address + i}"] = value
        self.update_count += len(values)
        print(f"📝 Coils updated: {address} = {values}")
    
    def simulate_discrete_input(self, address, value):
        """Simulate discrete input"""
        self.values[f"discrete_{address}"] = value
        self.update_count += 1
        print(f"🔌 Discrete Input updated: {address} = {value}")
    
    def simulate_input_register(self, address, value):
        """Simulate input register"""
        self.values[f"input_{address}"] = value
        self.update_count += 1
        print(f"📊 Input Register updated: {address} = {value}")
    
    def write_holding_registers(self, address, values):
        """Write holding registers"""
        for i, value in enumerate(values):
            self.values[f"holding_{address + i}"] = value
        self.update_count += len(values)
        print(f"📋 Holding Registers updated: {address} = {values}")


class SimulationTestWindow(QMainWindow):
    """Test window for simulation features"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎭 Dynamic Value Simulation Test")
        self.setGeometry(100, 100, 1000, 800)
        
        # Create mock data store
        self.data_store = MockDataStore()
        
        # Setup UI
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Add simulation control widget
        self.sim_control = SimulationControlWidget(self.data_store)
        layout.addWidget(self.sim_control)
        
        # Auto-start demo
        self.setup_demo_timer()
    
    def setup_demo_timer(self):
        """Setup timer to automatically demonstrate features"""
        self.demo_timer = QTimer()
        self.demo_timer.timeout.connect(self.run_demo_step)
        self.demo_step = 0
        
        # Start demo after 2 seconds
        QTimer.singleShot(2000, self.start_demo)
    
    def start_demo(self):
        """Start the automated demo"""
        print("🚀 Starting automated simulation demo...")
        self.demo_timer.start(3000)  # Run demo steps every 3 seconds
    
    def run_demo_step(self):
        """Run one step of the automated demo"""
        if self.demo_step == 0:
            print("📋 Step 1: Loading preset simulations...")
            self.sim_control.load_presets()
            
        elif self.demo_step == 1:
            print("▶️ Step 2: Starting simulation...")
            self.sim_control.start_simulation()
            
        elif self.demo_step == 2:
            print("✋ Step 3: Setting manual override...")
            self.sim_control.override_address_spin.setValue(0)
            self.sim_control.override_value_spin.setValue(999.5)
            self.sim_control.set_override()
            
        elif self.demo_step == 3:
            print("🔄 Step 4: Clearing override...")
            self.sim_control.clear_override()
            
        elif self.demo_step == 4:
            print("🏭 Step 5: Forcing device state change...")
            self.sim_control.force_state_change()
            
        elif self.demo_step == 5:
            print("⏹️ Step 6: Stopping simulation...")
            self.sim_control.stop_simulation()
            
        elif self.demo_step == 6:
            print("🎯 Demo completed! All features demonstrated.")
            print(f"📊 Total data store updates: {self.data_store.update_count}")
            self.demo_timer.stop()
            return
        
        self.demo_step += 1


def main():
    """Main GUI test function"""
    print("🎭 DYNAMIC VALUE SIMULATION GUI TEST")
    print("=" * 50)
    print("This test will demonstrate:")
    print("✅ Periodic value updates with different patterns")
    print("✅ Device state simulation with alarms/faults")  
    print("✅ Manual override capabilities")
    print("✅ Real-time GUI updates")
    print("✅ Multi-channel simulation")
    print("=" * 50)
    
    app = QApplication(sys.argv)
    
    # Create and show test window
    window = SimulationTestWindow()
    window.show()
    
    print("GUI test window opened. Demo will start automatically...")
    print("You can interact with the controls manually as well.")
    
    # Run the application
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()