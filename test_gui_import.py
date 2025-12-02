#!/usr/bin/env python3
"""
Test script to verify the GUI application starts without import errors
"""

import sys
import os

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_import_and_startup():
    """Test that all imports work and the application can be created"""
    try:
        print("Testing imports...")
        
        # Test main imports
        from PyQt5.QtWidgets import QApplication
        from ui.main_window import MainWindow
        print("✓ All imports successful")
        
        # Test creating QApplication
        app = QApplication([])
        print("✓ QApplication created")
        
        # Test creating main window
        window = MainWindow()
        print("✓ MainWindow created")
        
        # Test that server is integrated
        if hasattr(window, 'modbus_server'):
            print("✓ ModbusServer integration present")
        else:
            print("✗ ModbusServer integration missing")
            return False
        
        # Test that UI components exist
        if hasattr(window, 'server_control_widget'):
            print("✓ Server control widget present")
        else:
            print("✗ Server control widget missing")
            return False
        
        print("✓ All components created successfully")
        return True
        
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("GUI Import and Startup Test")
    print("=" * 50)
    
    result = test_import_and_startup()
    
    print("\n" + "=" * 50)
    if result:
        print("✅ SUCCESS: Application starts correctly!")
        print("\nThe import issue has been fixed.")
        print("You can now run: python src/main.py")
        print("Note: Use a different port (not 502) or run as root")
        print("      to avoid the permission denied error.")
    else:
        print("❌ FAILED: Import or startup issues remain")
    print("=" * 50)