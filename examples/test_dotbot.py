# prototype an ideal api for interacting with dotbots which in turn connected via Mari
import pydotbots

dotbots = pydotbots.DotBots()

dotbots.connect(network_id=0x0100, mqtt_url="mqtt://localhost:1883")

db = dotbots.get_device(0)
"""
Example output:
{
    "id": 0xFC0C71DB58B27DCF,
    "type": "DotBotV3",
    "battery_level": 0.95,
    "position": {
        "x": 10.0,
        "y": 20.0,
    },
    "status": "online",
    "last_seen": "2021-01-01 12:00:00",
}
"""
db.get_status()

charging_station = dotbots.ChargingStation(x=5.0, y=30.0)

# based on positions, implement an algorithm to drive to the charging station

import math
import time

# Define movement functions for the dotbot API
def move_dotbot(dotbot, distance, angle_degrees):
    """
    Move dotbot by a certain distance in a given direction
    Args:
        dotbot: The dotbot instance
        distance: Distance to move in meters
        angle_degrees: Direction in degrees (0 = east, 90 = north)
    Returns:
        success: Boolean indicating if movement was successful
    """
    # Convert angle to radians for calculation
    angle_rad = math.radians(angle_degrees)
    
    # Calculate target displacement
    dx = distance * math.cos(angle_rad)
    dy = distance * math.sin(angle_rad)
    
    # Send movement command to dotbot
    command = {
        "action": "move",
        "dx": dx,
        "dy": dy,
        "distance": distance,
        "angle": angle_degrees
    }
    
    # Simulate sending command and getting response
    print(f"Moving dotbot {distance:.2f}m at {angle_degrees}° (dx={dx:.2f}, dy={dy:.2f})")
    
    # In real implementation, this would send via Mari protocol
    # dotbot.send_command(command)
    
    return True

def get_real_position(dotbot):
    """
    Get the actual measured position of the dotbot
    Returns:
        dict: {"x": float, "y": float} current position
    """
    # In real implementation, this would query the dotbot's sensors
    # For now, simulate getting position with some measurement noise
    status = dotbot.get_status()
    return {
        "x": status["position"]["x"],
        "y": status["position"]["y"]
    }

def calculate_distance(pos1, pos2):
    """Calculate Euclidean distance between two positions"""
    return math.sqrt((pos2["x"] - pos1["x"])**2 + (pos2["y"] - pos1["y"])**2)

def calculate_angle(from_pos, to_pos):
    """Calculate angle in degrees from one position to another"""
    dx = to_pos["x"] - from_pos["x"]
    dy = to_pos["y"] - from_pos["y"]
    angle_rad = math.atan2(dy, dx)
    return math.degrees(angle_rad)

def navigate_to_charging_station(dotbot, charging_station, tolerance=0.5, max_attempts=10):
    """
    Navigate dotbot to charging station using iterative correction algorithm
    Args:
        dotbot: The dotbot instance
        charging_station: Target charging station with x, y coordinates
        tolerance: Acceptable distance from target (meters)
        max_attempts: Maximum number of correction attempts
    Returns:
        success: Boolean indicating if navigation was successful
    """
    print(f"Starting navigation to charging station at ({charging_station.x}, {charging_station.y})")
    
    target_pos = {"x": charging_station.x, "y": charging_station.y}
    
    for attempt in range(max_attempts):
        # Get current position
        current_pos = get_real_position(dotbot)
        print(f"Attempt {attempt + 1}: Current position ({current_pos['x']:.2f}, {current_pos['y']:.2f})")
        
        # Calculate distance to target
        distance_to_target = calculate_distance(current_pos, target_pos)
        print(f"Distance to target: {distance_to_target:.2f}m")
        
        # Check if we're close enough
        if distance_to_target <= tolerance:
            print(f"Successfully reached charging station! (within {tolerance}m tolerance)")
            return True
        
        # Calculate direction to target
        angle_to_target = calculate_angle(current_pos, target_pos)
        print(f"Angle to target: {angle_to_target:.1f}°")
        
        # Determine movement distance (don't overshoot)
        move_distance = min(distance_to_target * 0.8, 2.0)  # Move 80% of remaining distance, max 2m
        
        # Safety check: don't move if very close
        if move_distance < 0.1:
            move_distance = 0.1
        
        # Execute movement
        success = move_dotbot(dotbot, move_distance, angle_to_target)
        if not success:
            print(f"Movement failed on attempt {attempt + 1}")
            continue
        
        # Wait for movement to complete
        time.sleep(1.0)  # In real implementation, wait for movement confirmation
        
        # Verify new position
        new_pos = get_real_position(dotbot)
        actual_distance_moved = calculate_distance(current_pos, new_pos)
        print(f"Moved {actual_distance_moved:.2f}m (expected {move_distance:.2f}m)")
        
        # Check for movement error
        movement_error = abs(actual_distance_moved - move_distance)
        if movement_error > 0.3:  # 30cm tolerance for movement accuracy
            print(f"Warning: Movement error of {movement_error:.2f}m detected")
    
    print(f"Failed to reach charging station after {max_attempts} attempts")
    return False

def emergency_stop(dotbot):
    """Emergency stop function"""
    print("EMERGENCY STOP - Halting dotbot movement")
    # In real implementation: dotbot.send_command({"action": "stop"})
    return True

def check_obstacles(dotbot):
    """Check for obstacles in path (placeholder for future implementation)"""
    # In real implementation, this would use sensors to detect obstacles
    # For now, assume path is clear
    return False  # No obstacles detected

# Main navigation algorithm execution
print("=== DotBot Navigation Algorithm ===")

# Get initial status
initial_status = db.get_status()
print(f"Initial dotbot position: ({initial_status['position']['x']}, {initial_status['position']['y']})")
print(f"Target charging station: ({charging_station.x}, {charging_station.y})")

# Calculate initial distance
initial_distance = calculate_distance(
    initial_status["position"], 
    {"x": charging_station.x, "y": charging_station.y}
)
print(f"Initial distance to charging station: {initial_distance:.2f}m")

# Check battery level before starting
if initial_status["battery_level"] < 0.1:
    print("Warning: Battery level very low! Proceeding with urgent navigation.")

# Execute navigation algorithm
try:
    success = navigate_to_charging_station(db, charging_station, tolerance=0.3)
    
    if success:
        print("✅ Navigation completed successfully!")
        # In real implementation, initiate charging sequence
        print("Initiating charging sequence...")
    else:
        print("❌ Navigation failed!")
        
except KeyboardInterrupt:
    print("Navigation interrupted by user")
    emergency_stop(db)
except Exception as e:
    print(f"Navigation error: {e}")
    emergency_stop(db)


