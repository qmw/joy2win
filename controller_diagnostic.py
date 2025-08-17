#!/usr/bin/env python3
"""
Controller Diagnostic Tool for Joy2Win
Shows real-time controller input to help identify button and axis mappings
"""

import pygame
import sys
import time

def main():
    pygame.init()
    pygame.joystick.init()
    
    if pygame.joystick.get_count() == 0:
        print("No joystick/gamepad detected!")
        print("Please connect your controller and try again.")
        return
    
    joystick = pygame.joystick.Joystick(0)
    joystick.init()
    
    print(f"Controller Diagnostic Tool")
    print(f"=" * 50)
    print(f"Connected to: {joystick.get_name()}")
    print(f"Number of axes: {joystick.get_numaxes()}")
    print(f"Number of buttons: {joystick.get_numbuttons()}")
    print(f"Number of hats: {joystick.get_numhats()}")
    print(f"\nPress any button or move any stick/trigger to see its mapping.")
    print(f"Press Ctrl+C to exit\n")
    
    # Track previous states to only show changes
    prev_button_states = [False] * joystick.get_numbuttons()
    prev_axis_values = [0.0] * joystick.get_numaxes()
    prev_hat_values = [(0, 0)] * joystick.get_numhats()
    
    clock = pygame.time.Clock()
    
    try:
        while True:
            pygame.event.pump()
            
            # Check buttons
            for i in range(joystick.get_numbuttons()):
                current_state = joystick.get_button(i)
                if current_state != prev_button_states[i]:
                    state_text = "PRESSED" if current_state else "RELEASED"
                    print(f"Button {i}: {state_text}")
                    prev_button_states[i] = current_state
            
            # Check axes (joysticks and triggers)
            for i in range(joystick.get_numaxes()):
                current_value = joystick.get_axis(i)
                # Only report significant changes (avoid drift)
                if abs(current_value - prev_axis_values[i]) > 0.1:
                    print(f"Axis {i}: {current_value:.3f}")
                    prev_axis_values[i] = current_value
            
            # Check hats (D-pad)
            for i in range(joystick.get_numhats()):
                current_value = joystick.get_hat(i)
                if current_value != prev_hat_values[i]:
                    print(f"Hat {i}: {current_value}")
                    prev_hat_values[i] = current_value
            
            clock.tick(60)
            
    except KeyboardInterrupt:
        print("\nExiting diagnostic tool...")
    finally:
        pygame.quit()

if __name__ == "__main__":
    main()
