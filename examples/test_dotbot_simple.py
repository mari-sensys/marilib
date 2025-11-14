# prototype an ideal api for interacting with dotbots which in turn connected via Mari
import pydotbots
from dotbot.models import DotBotMoveRawCommandModel
import math
import time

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

goal_x = 0.0
goal_y = 0.0

# based on positions, implement an algorithm to reach goal coordinates

print("=== DotBot Navigation to Goal ===")

# Get initial position
initial_status = db.get_status()
start_x = initial_status["position"]["x"]
start_y = initial_status["position"]["y"]
print(f"Starting position: ({start_x:.2f}, {start_y:.2f})")

# Use the defined goal coordinates
target_x = goal_x
target_y = goal_y
print(f"Goal position: ({target_x:.2f}, {target_y:.2f})")

# Calculate initial distance to goal
initial_distance = math.sqrt((target_x - start_x)**2 + (target_y - start_y)**2)
print(f"Initial distance to goal: {initial_distance:.3f}m")

# Control loop: move in 5cm increments with angle correction
step_distance = 0.05  # 5cm per step
tolerance = 0.02      # 2cm tolerance to target
max_steps = 50        # Maximum number of steps (increased for longer distances)

print("Starting control loop with 5cm increments...")

for step in range(max_steps):
    # Get current position
    current_status = db.get_status()
    current_x = current_status["position"]["x"]
    current_y = current_status["position"]["y"]
    
    print(f"\nStep {step + 1}: Current position ({current_x:.3f}, {current_y:.3f})")
    
    # Calculate distance to target
    distance_to_target = math.sqrt((target_x - current_x)**2 + (target_y - current_y)**2)
    print(f"Distance to target: {distance_to_target:.3f}m")
    
    # Check if we've reached the target
    if distance_to_target <= tolerance:
        print(f"✅ Target reached! (within {tolerance*100:.0f}cm tolerance)")
        break
    
    # Calculate angle to target
    angle_to_target = math.atan2(target_y - current_y, target_x - current_x)
    angle_degrees = math.degrees(angle_to_target)
    print(f"Angle to target: {angle_degrees:.1f}°")
    
    # Determine step size (don't overshoot)
    current_step_distance = min(step_distance, distance_to_target)
    print(f"Moving {current_step_distance*100:.1f}cm")
    
    # Calculate wheel speeds for movement
    # Base speed for 5cm movement
    base_speed = 25  # Reduced speed for more precise control
    
    # For straight movement toward target, both wheels same speed
    # In a real implementation, you might adjust left/right speeds for turning
    if abs(angle_degrees) < 5:  # Moving roughly straight
        left_speed = base_speed
        right_speed = base_speed
        print("Moving straight")
    else:
        # Simple turning logic: adjust wheel speeds based on angle
        if angle_degrees > 0:  # Turn left
            left_speed = base_speed * 0.7
            right_speed = base_speed
            print("Adjusting left (turning left)")
        else:  # Turn right
            left_speed = base_speed
            right_speed = base_speed * 0.7
            print("Adjusting right (turning right)")
    
    # Create and send movement command
    movement_command = DotBotMoveRawCommandModel(
        left_x=0, 
        left_y=int(left_speed), 
        right_x=0, 
        right_y=int(right_speed)
    )
    
    print("Sending movement command...")
    db.send_command(movement_command)
    
    # Wait for movement to complete
    time.sleep(0.5)  # Shorter wait time for 5cm movement
    
    # Stop the robot after each step
    stop_command = DotBotMoveRawCommandModel(left_x=0, left_y=0, right_x=0, right_y=0)
    db.send_command(stop_command)
    time.sleep(0.1)  # Brief pause between steps

# Final verification
final_status = db.get_status()
final_x = final_status["position"]["x"]
final_y = final_status["position"]["y"]
print(f"\nFinal position: ({final_x:.3f}, {final_y:.3f})")

# Calculate final accuracy
total_distance_moved = math.sqrt((final_x - start_x)**2 + (final_y - start_y)**2)
final_error = math.sqrt((final_x - target_x)**2 + (final_y - target_y)**2)

print(f"Total distance moved: {total_distance_moved:.3f}m")
print(f"Final error from target: {final_error:.3f}m ({final_error*100:.1f}cm)")

if final_error <= tolerance:
    print("✅ Control loop completed successfully!")
else:
    print(f"⚠️  Did not reach target within tolerance after {max_steps} steps")

print("=== Movement Complete ===")
