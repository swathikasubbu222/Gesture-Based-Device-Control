import time
from iot_controller import IoTController

print("Testing IoT Controller...")

# Initialize the controller
iot = IoTController()

if iot.serial_conn:
    print("\n--- Sending LIGHT_ON ---")
    iot.execute("open_palm")  # Triggers LIGHT_ON
    time.sleep(2)
    
    print("\n--- Sending FAN_ON ---")
    iot.execute("two_fingers")  # Triggers FAN_ON
    time.sleep(2)
    
    print("\n--- Sending LIGHT_OFF & FAN_OFF ---")
    iot.execute("closed_fist")    # Triggers LIGHT_OFF
    iot.execute("three_fingers")  # Triggers FAN_OFF
    
    print("\nTest complete!")
else:
    print("Failed to connect to Arduino. Please check your COM port in config.py!")
