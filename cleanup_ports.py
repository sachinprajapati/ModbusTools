#!/usr/bin/env python3
"""
Utility script to clean up any lingering Modbus server processes and free up ports
"""

import subprocess
import time
import socket
import sys
import os

def check_port(host, port):
    """Check if a port is in use"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(1)
            result = s.connect_ex((host, port))
            return result == 0  # True if port is in use
    except:
        return False

def kill_processes_on_port(port):
    """Kill processes using a specific port"""
    try:
        # Use lsof to find processes using the port
        result = subprocess.run(['lsof', '-ti', f':{port}'], 
                              capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip():
            pids = result.stdout.strip().split('\n')
            print(f"Found processes using port {port}: {pids}")
            
            for pid in pids:
                try:
                    subprocess.run(['kill', '-9', pid], check=True)
                    print(f"Killed process {pid}")
                except subprocess.CalledProcessError:
                    print(f"Failed to kill process {pid}")
            
            return True
    except FileNotFoundError:
        print("lsof not found, trying alternative method...")
        return False
    except Exception as e:
        print(f"Error using lsof: {e}")
        return False

def kill_python_modbus_processes():
    """Kill Python processes that might be running Modbus servers"""
    try:
        # Find Python processes with modbus in command line
        result = subprocess.run(['pgrep', '-f', 'python.*modbus'], 
                              capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip():
            pids = result.stdout.strip().split('\n')
            print(f"Found Python Modbus processes: {pids}")
            
            for pid in pids:
                try:
                    subprocess.run(['kill', '-15', pid], check=True)  # SIGTERM first
                    time.sleep(1)
                    subprocess.run(['kill', '-9', pid], check=True)   # SIGKILL if needed
                    print(f"Killed Python Modbus process {pid}")
                except subprocess.CalledProcessError:
                    print(f"Process {pid} may have already exited")
            
            return True
    except Exception as e:
        print(f"Error finding Python processes: {e}")
        return False

def cleanup_ports(port_list=None):
    """Clean up specific ports or default Modbus ports"""
    if port_list is None:
        port_list = [502, 5020, 5021, 5022, 5025, 5030, 5040, 5050]
    
    print("Cleaning up Modbus ports...")
    cleaned_ports = []
    
    for port in port_list:
        if check_port('localhost', port):
            print(f"Port {port} is in use, attempting cleanup...")
            if kill_processes_on_port(port):
                time.sleep(0.5)  # Give time for cleanup
                if not check_port('localhost', port):
                    print(f"✓ Port {port} freed successfully")
                    cleaned_ports.append(port)
                else:
                    print(f"✗ Port {port} still in use")
            else:
                print(f"✗ Could not clean port {port}")
        else:
            print(f"✓ Port {port} is available")
    
    return cleaned_ports

def main():
    print("=" * 60)
    print("Modbus Server Port Cleanup Utility")
    print("=" * 60)
    
    # Check for specific port argument
    target_ports = None
    if len(sys.argv) > 1:
        try:
            target_ports = [int(port) for port in sys.argv[1:]]
            print(f"Targeting specific ports: {target_ports}")
        except ValueError:
            print("Invalid port numbers provided")
            sys.exit(1)
    
    # Kill Python Modbus processes first
    print("\n1. Killing Python Modbus processes...")
    kill_python_modbus_processes()
    
    # Clean up ports
    print("\n2. Cleaning up ports...")
    cleaned_ports = cleanup_ports(target_ports)
    
    # Final port check
    print("\n3. Final port status check...")
    check_ports = target_ports if target_ports else [502, 5020, 5021, 5022, 5025]
    all_clear = True
    
    for port in check_ports:
        status = "IN USE" if check_port('localhost', port) else "AVAILABLE"
        icon = "✗" if status == "IN USE" else "✓"
        print(f"  {icon} Port {port}: {status}")
        if status == "IN USE":
            all_clear = False
    
    print("\n" + "=" * 60)
    if all_clear:
        print("✓ All ports are now available!")
        print("You can now start the Modbus server without port conflicts.")
    else:
        print("✗ Some ports are still in use.")
        print("You may need to:")
        print("  1. Restart the system")
        print("  2. Run this script as root: sudo python cleanup_ports.py")
        print("  3. Manually find and kill processes: sudo netstat -tlnp | grep :PORT")
    
    print("=" * 60)

if __name__ == "__main__":
    main()