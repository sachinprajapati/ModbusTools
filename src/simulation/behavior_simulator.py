"""
Dynamic Value Simulation for Modbus TCP Simulator
==================================================

Provides periodic value updates with various simulation patterns:
- Random values
- Ramp/linear progression
- Sine wave oscillations
- Device state simulation (alarms, faults)
- Manual override capabilities
"""

import threading
import time
import math
import random
from typing import Dict, List, Any, Optional, Callable
from enum import Enum
from PyQt5.QtCore import QObject, pyqtSignal, QTimer
from dataclasses import dataclass


class SimulationPattern(Enum):
    """Available simulation patterns"""
    STATIC = "static"
    RANDOM = "random"
    RAMP = "ramp"
    SINE_WAVE = "sine_wave"
    SQUARE_WAVE = "square_wave"
    SAWTOOTH = "sawtooth"
    DEVICE_STATE = "device_state"


class DeviceState(Enum):
    """Device operational states"""
    NORMAL = "normal"
    WARNING = "warning"
    ALARM = "alarm"
    FAULT = "fault"
    OFFLINE = "offline"
    MAINTENANCE = "maintenance"


@dataclass
class SimulationConfig:
    """Configuration for a simulation channel"""
    address: int
    data_type: str  # "coil", "discrete_input", "input_register", "holding_register"
    pattern: SimulationPattern
    min_value: float = 0.0
    max_value: float = 100.0
    frequency: float = 1.0  # Hz
    amplitude: float = 50.0
    offset: float = 50.0
    step_size: float = 1.0
    enabled: bool = True
    manual_override: bool = False
    override_value: Any = None


class DeviceSimulator:
    """Simulates device behavior with various operational states"""
    
    def __init__(self):
        self.current_state = DeviceState.NORMAL
        self.state_duration = 0
        self.state_change_probability = 0.01  # 1% chance per update
        self.alarm_registers = {}  # address -> alarm_code mapping
        self.fault_registers = {}  # address -> fault_code mapping
        
    def update_state(self):
        """Update device state based on probability"""
        if random.random() < self.state_change_probability:
            # Weighted state transition
            if self.current_state == DeviceState.NORMAL:
                new_states = [DeviceState.WARNING, DeviceState.ALARM, DeviceState.FAULT]
                probabilities = [0.7, 0.2, 0.1]
            elif self.current_state == DeviceState.WARNING:
                new_states = [DeviceState.NORMAL, DeviceState.ALARM, DeviceState.FAULT]
                probabilities = [0.5, 0.3, 0.2]
            elif self.current_state == DeviceState.ALARM:
                new_states = [DeviceState.NORMAL, DeviceState.WARNING, DeviceState.FAULT]
                probabilities = [0.3, 0.4, 0.3]
            elif self.current_state == DeviceState.FAULT:
                new_states = [DeviceState.NORMAL, DeviceState.WARNING, DeviceState.ALARM]
                probabilities = [0.2, 0.3, 0.5]
            else:
                new_states = [DeviceState.NORMAL]
                probabilities = [1.0]
            
            self.current_state = random.choices(new_states, weights=probabilities)[0]
            self.state_duration = 0
            print(f"🔄 Device state changed to: {self.current_state.value}")
        
        self.state_duration += 1
    
    def get_state_registers(self) -> Dict[str, int]:
        """Get register values representing current device state"""
        state_codes = {
            DeviceState.NORMAL: 0,
            DeviceState.WARNING: 1,
            DeviceState.ALARM: 2,
            DeviceState.FAULT: 3,
            DeviceState.OFFLINE: 4,
            DeviceState.MAINTENANCE: 5
        }
        
        return {
            'device_status': state_codes[self.current_state],
            'alarm_count': len([a for a in self.alarm_registers.values() if a > 0]),
            'fault_count': len([f for f in self.fault_registers.values() if f > 0]),
            'uptime_hours': self.state_duration // 3600 if self.current_state == DeviceState.NORMAL else 0
        }


class DynamicValueSimulator(QObject):
    """
    Main dynamic value simulator with multiple simulation patterns
    """
    
    # Signals for UI updates
    value_updated = pyqtSignal(int, str, object)  # address, data_type, value
    simulation_started = pyqtSignal()
    simulation_stopped = pyqtSignal()
    
    def __init__(self, data_store):
        super().__init__()
        self.data_store = data_store
        self.simulation_configs: Dict[int, SimulationConfig] = {}
        self.device_simulator = DeviceSimulator()
        
        # Simulation state
        self.running = False
        self.update_interval = 100  # milliseconds
        self.simulation_time = 0.0
        
        # Timer for periodic updates
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_simulations)
        
        # Thread-safe operation
        self.lock = threading.RLock()
        
        print("🎭 Dynamic Value Simulator initialized")
    
    def add_simulation(self, config: SimulationConfig):
        """Add a new simulation configuration"""
        with self.lock:
            self.simulation_configs[config.address] = config
            print(f"➕ Added simulation: Address {config.address}, Pattern {config.pattern.value}")
    
    def remove_simulation(self, address: int):
        """Remove simulation for a specific address"""
        with self.lock:
            if address in self.simulation_configs:
                del self.simulation_configs[address]
                print(f"➖ Removed simulation for address {address}")
    
    def update_simulation_config(self, address: int, **kwargs):
        """Update simulation configuration parameters"""
        with self.lock:
            if address in self.simulation_configs:
                config = self.simulation_configs[address]
                for key, value in kwargs.items():
                    if hasattr(config, key):
                        setattr(config, key, value)
                print(f"🔧 Updated simulation config for address {address}")
    
    def set_manual_override(self, address: int, value: Any):
        """Set manual override for a specific address"""
        with self.lock:
            if address in self.simulation_configs:
                config = self.simulation_configs[address]
                config.manual_override = True
                config.override_value = value
                print(f"✋ Manual override set for address {address}: {value}")
    
    def clear_manual_override(self, address: int):
        """Clear manual override for a specific address"""
        with self.lock:
            if address in self.simulation_configs:
                config = self.simulation_configs[address]
                config.manual_override = False
                config.override_value = None
                print(f"🔄 Manual override cleared for address {address}")
    
    def start_simulation(self):
        """Start the dynamic simulation"""
        if not self.running:
            self.running = True
            self.simulation_time = 0.0
            self.timer.start(self.update_interval)
            self.simulation_started.emit()
            print("▶️ Dynamic simulation started")
    
    def stop_simulation(self):
        """Stop the dynamic simulation"""
        if self.running:
            self.running = False
            self.timer.stop()
            self.simulation_stopped.emit()
            print("⏹️ Dynamic simulation stopped")
    
    def update_simulations(self):
        """Update all active simulations - called by timer"""
        if not self.running:
            return
        
        with self.lock:
            # Update simulation time
            self.simulation_time += self.update_interval / 1000.0
            
            # Update device states
            self.device_simulator.update_state()
            
            # Update all simulation channels
            for address, config in self.simulation_configs.items():
                if not config.enabled:
                    continue
                
                # Check for manual override
                if config.manual_override:
                    value = config.override_value
                else:
                    # Calculate simulated value based on pattern
                    value = self._calculate_simulation_value(config)
                
                # Apply value to data store
                self._apply_simulated_value(address, config.data_type, value)
                
                # Emit signal for UI updates
                self.value_updated.emit(address, config.data_type, value)
    
    def _calculate_simulation_value(self, config: SimulationConfig) -> Any:
        """Calculate simulated value based on pattern and configuration"""
        t = self.simulation_time
        
        if config.pattern == SimulationPattern.STATIC:
            return config.offset
        
        elif config.pattern == SimulationPattern.RANDOM:
            if config.data_type in ["coil", "discrete_input"]:
                return random.choice([True, False])
            else:
                return random.uniform(config.min_value, config.max_value)
        
        elif config.pattern == SimulationPattern.RAMP:
            # Linear ramp with reset
            progress = (t * config.frequency) % 1.0
            value = config.min_value + progress * (config.max_value - config.min_value)
            return value
        
        elif config.pattern == SimulationPattern.SINE_WAVE:
            # Sine wave oscillation
            if config.data_type in ["coil", "discrete_input"]:
                sine_val = math.sin(2 * math.pi * config.frequency * t)
                return sine_val > 0
            else:
                sine_val = math.sin(2 * math.pi * config.frequency * t)
                value = config.offset + config.amplitude * sine_val
                return max(config.min_value, min(config.max_value, value))
        
        elif config.pattern == SimulationPattern.SQUARE_WAVE:
            # Square wave oscillation
            cycle_time = 1.0 / config.frequency
            half_cycle = cycle_time / 2.0
            time_in_cycle = t % cycle_time
            
            if config.data_type in ["coil", "discrete_input"]:
                return time_in_cycle < half_cycle
            else:
                return config.max_value if time_in_cycle < half_cycle else config.min_value
        
        elif config.pattern == SimulationPattern.SAWTOOTH:
            # Sawtooth wave
            progress = (t * config.frequency) % 1.0
            if config.data_type in ["coil", "discrete_input"]:
                return progress > 0.5
            else:
                value = config.min_value + progress * (config.max_value - config.min_value)
                return value
        
        elif config.pattern == SimulationPattern.DEVICE_STATE:
            # Device state simulation
            state_registers = self.device_simulator.get_state_registers()
            if config.address in range(1000, 1010):  # Status registers range
                state_keys = list(state_registers.keys())
                index = config.address - 1000
                if index < len(state_keys):
                    return state_registers[state_keys[index]]
            return 0
        
        return config.offset
    
    def _apply_simulated_value(self, address: int, data_type: str, value: Any):
        """Apply simulated value to the data store"""
        try:
            if data_type == "coil":
                self.data_store.write_coils(address, [bool(value)])
            elif data_type == "discrete_input":
                self.data_store.simulate_discrete_input(address, bool(value))
            elif data_type == "input_register":
                int_value = int(max(0, min(65535, value)))
                self.data_store.simulate_input_register(address, int_value)
            elif data_type == "holding_register":
                int_value = int(max(0, min(65535, value)))
                self.data_store.write_holding_registers(address, [int_value])
        except Exception as e:
            print(f"❌ Error applying simulated value to {data_type} {address}: {e}")
    
    def get_simulation_status(self) -> Dict[str, Any]:
        """Get current simulation status and statistics"""
        with self.lock:
            return {
                'running': self.running,
                'simulation_time': self.simulation_time,
                'update_interval': self.update_interval,
                'active_simulations': len([c for c in self.simulation_configs.values() if c.enabled]),
                'total_simulations': len(self.simulation_configs),
                'manual_overrides': len([c for c in self.simulation_configs.values() if c.manual_override]),
                'device_state': self.device_simulator.current_state.value,
                'device_state_duration': self.device_simulator.state_duration
            }
    
    def create_preset_simulations(self):
        """Create some preset simulation configurations for demonstration"""
        presets = [
            # Temperature simulation (sine wave)
            SimulationConfig(
                address=0, data_type="holding_register", pattern=SimulationPattern.SINE_WAVE,
                min_value=20, max_value=80, frequency=0.1, amplitude=30, offset=50
            ),
            # Pressure simulation (ramp)
            SimulationConfig(
                address=1, data_type="holding_register", pattern=SimulationPattern.RAMP,
                min_value=0, max_value=100, frequency=0.2
            ),
            # Flow rate simulation (random)
            SimulationConfig(
                address=2, data_type="holding_register", pattern=SimulationPattern.RANDOM,
                min_value=10, max_value=90
            ),
            # Pump status (square wave)
            SimulationConfig(
                address=0, data_type="coil", pattern=SimulationPattern.SQUARE_WAVE,
                frequency=0.5
            ),
            # Alarm status (device state)
            SimulationConfig(
                address=1, data_type="coil", pattern=SimulationPattern.DEVICE_STATE
            ),
            # Sensor input (sine wave)
            SimulationConfig(
                address=0, data_type="input_register", pattern=SimulationPattern.SINE_WAVE,
                min_value=0, max_value=1000, frequency=0.3, amplitude=400, offset=500
            )
        ]
        
        for preset in presets:
            self.add_simulation(preset)
        
        print(f"🎯 Created {len(presets)} preset simulations")


def create_simulation_demo():
    """Create a demonstration of the simulation system"""
    # This would be used with the actual data store
    print("🎭 DYNAMIC VALUE SIMULATION DEMO")
    print("=" * 50)
    
    # Mock data store for demonstration
    class MockDataStore:
        def __init__(self):
            self.values = {}
        
        def write_coils(self, address, values):
            self.values[f"coil_{address}"] = values[0]
            
        def simulate_discrete_input(self, address, value):
            self.values[f"discrete_{address}"] = value
            
        def simulate_input_register(self, address, value):
            self.values[f"input_{address}"] = value
            
        def write_holding_registers(self, address, values):
            self.values[f"holding_{address}"] = values[0]
    
    mock_store = MockDataStore()
    simulator = DynamicValueSimulator(mock_store)
    
    # Create preset simulations
    simulator.create_preset_simulations()
    
    # Demonstrate manual override
    simulator.set_manual_override(0, 999)  # Override temperature
    
    print(f"Simulation status: {simulator.get_simulation_status()}")
    
    return simulator


if __name__ == "__main__":
    create_simulation_demo()