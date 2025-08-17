#!/usr/bin/env python3
"""
Joy2Win - 8BitDo Pro SN30 Controller to Mouse/Keyboard Mapper
Maps controller inputs to mouse movement and keyboard/mouse clicks.

Features:
- Configurable button mappings
- Left joystick: Mouse movement
- All buttons (A, B, X, Y, bumpers, triggers) configurable
- D-pad configurable
- GUI configuration window
"""

import pygame
import sys
import time
import argparse
from pynput.mouse import Button, Listener as MouseListener
from pynput.keyboard import Key, Listener as KeyboardListener
from pynput import mouse, keyboard
from config import Config
from config_gui import show_config_window

class Joy2Win:
    def __init__(self, config=None):
        # Initialize pygame
        pygame.init()
        pygame.joystick.init()
        
        # Use provided config or create default
        self.config = config if config else Config()
        
        # Mouse and keyboard controllers
        self.mouse_controller = mouse.Controller()
        self.keyboard_controller = keyboard.Controller()
        
        # Controller state tracking
        self.joystick = None
        self.running = True
        
        # Mouse sensitivity from config
        self.mouse_sensitivity = self.config.config["mouse_sensitivity"]
        
        # Button state tracking to prevent repeated presses
        self.button_states = {
            'a': False,
            'b': False,
            'x': False,
            'y': False,
            'left_bumper': False,
            'right_bumper': False,
            'left_trigger': False,
            'right_trigger': False,
            'dpad_up': False,
            'dpad_down': False,
            'dpad_left': False,
            'dpad_right': False
        }
        
        # Trigger threshold (how much to press before it registers)
        self.trigger_threshold = 0.5
        
        # Dead zone for joystick from config
        self.deadzone = self.config.config["deadzone"]
        
    def initialize_controller(self):
        """Initialize the first available joystick/gamepad"""
        if pygame.joystick.get_count() == 0:
            print("No joystick/gamepad detected!")
            print("Please connect your 8BitDo Pro SN30 controller and try again.")
            return False
            
        self.joystick = pygame.joystick.Joystick(0)
        self.joystick.init()
        
        print(f"Connected to: {self.joystick.get_name()}")
        print(f"Number of axes: {self.joystick.get_numaxes()}")
        print(f"Number of buttons: {self.joystick.get_numbuttons()}")
        print(f"Number of hats: {self.joystick.get_numhats()}")
        print("\nController mappings:")
        print("- Left joystick: Mouse movement")
        print(f"- A button: {self.config.config['button_mappings']['a']}")
        print(f"- B button: {self.config.config['button_mappings']['b']}")
        print(f"- X button: {self.config.config['button_mappings']['x']}")
        print(f"- Y button: {self.config.config['button_mappings']['y']}")
        print(f"- Left Bumper: {self.config.config['button_mappings']['left_bumper']}")
        print(f"- Right Bumper: {self.config.config['button_mappings']['right_bumper']}")
        print(f"- Left Trigger: {self.config.config['button_mappings']['left_trigger']}")
        print(f"- Right Trigger: {self.config.config['button_mappings']['right_trigger']}")
        print(f"- D-pad Up: {self.config.config['dpad_mappings']['up']}")
        print(f"- D-pad Down: {self.config.config['dpad_mappings']['down']}")
        print(f"- D-pad Left: {self.config.config['dpad_mappings']['left']}")
        print(f"- D-pad Right: {self.config.config['dpad_mappings']['right']}")
        print("\nPress Ctrl+C to exit")
        return True
        
    def handle_joystick_movement(self):
        """Handle left joystick movement for mouse control"""
        if self.joystick.get_numaxes() >= 2:
            # Get left joystick axes (usually axes 0 and 1)
            x_axis = self.joystick.get_axis(0)  # Left/Right
            y_axis = self.joystick.get_axis(1)  # Up/Down
            
            # Apply deadzone
            if abs(x_axis) < self.deadzone:
                x_axis = 0
            if abs(y_axis) < self.deadzone:
                y_axis = 0
                
            # Calculate mouse movement
            if x_axis != 0 or y_axis != 0:
                mouse_x = int(x_axis * self.mouse_sensitivity)
                mouse_y = int(y_axis * self.mouse_sensitivity)
                
                # Move mouse relative to current position
                current_pos = self.mouse_controller.position
                new_x = current_pos[0] + mouse_x
                new_y = current_pos[1] + mouse_y
                
                self.mouse_controller.position = (new_x, new_y)
    
    def execute_action(self, action, button_name):
        """Execute the configured action for a button/key"""
        if action == "left_click":
            self.mouse_controller.click(Button.left)
            print(f"{button_name} - Left click")
        elif action == "right_click":
            self.mouse_controller.click(Button.right)
            print(f"{button_name} - Right click")
        elif action == "middle_click":
            self.mouse_controller.click(Button.middle)
            print(f"{button_name} - Middle click")
        else:
            # It's a keyboard key
            key = self.config.get_key_from_string(action)
            self.keyboard_controller.press(key)
            self.keyboard_controller.release(key)
            print(f"{button_name} - {action}")
    
    def handle_buttons(self):
        """Handle button presses for clicks and key presses"""
        # 8BitDo Pro SN30 button mapping:
        # Button 0: B, Button 1: A, Button 2: Y, Button 3: X
        # Button 4: Left Bumper, Button 5: Right Bumper
        # Triggers are on axes, not buttons
        
        if self.joystick.get_numbuttons() >= 4:
            # Face buttons
            buttons = [
                (1, 'a', 'A'),
                (0, 'b', 'B'),
                (3, 'x', 'X'),
                (2, 'y', 'Y')
            ]
            
            # Add shoulder buttons if available (but not triggers)
            if self.joystick.get_numbuttons() >= 6:
                buttons.extend([
                    (4, 'left_bumper', 'Left Bumper'),
                    (5, 'right_bumper', 'Right Bumper')
                ])
            
            for button_index, config_key, display_name in buttons:
                if button_index < self.joystick.get_numbuttons():
                    pressed = self.joystick.get_button(button_index)
                    if pressed and not self.button_states[config_key]:
                        action = self.config.config["button_mappings"][config_key]
                        self.execute_action(action, display_name)
                    self.button_states[config_key] = pressed
        
        # Handle triggers as axes
        self.handle_triggers()
    
    def handle_triggers(self):
        """Handle trigger presses as axes"""
        if self.joystick.get_numaxes() >= 6:
            # Left trigger (axis 4) and Right trigger (axis 5)
            triggers = [
                (4, 'left_trigger', 'Left Trigger'),
                (5, 'right_trigger', 'Right Trigger')
            ]
            
            for axis_index, config_key, display_name in triggers:
                if axis_index < self.joystick.get_numaxes():
                    # Axis value goes from -1 (not pressed) to 1 (fully pressed)
                    axis_value = self.joystick.get_axis(axis_index)
                    # Convert to 0-1 range: (axis_value + 1) / 2
                    trigger_value = (axis_value + 1) / 2
                    
                    # Check if trigger is pressed beyond threshold
                    is_pressed = trigger_value > self.trigger_threshold
                    
                    if is_pressed and not self.button_states[config_key]:
                        action = self.config.config["button_mappings"][config_key]
                        self.execute_action(action, display_name)
                    
                    self.button_states[config_key] = is_pressed
    
    def handle_dpad(self):
        """Handle D-pad for configurable keys"""
        if self.joystick.get_numhats() >= 1:
            hat = self.joystick.get_hat(0)
            hat_x, hat_y = hat
            
            dpad_mappings = [
                (hat_y == 1, 'dpad_up', 'up', 'D-pad Up'),
                (hat_y == -1, 'dpad_down', 'down', 'D-pad Down'),
                (hat_x == -1, 'dpad_left', 'left', 'D-pad Left'),
                (hat_x == 1, 'dpad_right', 'right', 'D-pad Right')
            ]
            
            for condition, state_key, config_key, display_name in dpad_mappings:
                if condition and not self.button_states[state_key]:
                    action = self.config.config["dpad_mappings"][config_key]
                    self.execute_action(action, display_name)
                self.button_states[state_key] = condition
    
    def run(self):
        """Main loop"""
        if not self.initialize_controller():
            return
            
        clock = pygame.time.Clock()
        
        try:
            while self.running:
                # Process pygame events
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self.running = False
                
                # Handle controller inputs
                self.handle_joystick_movement()
                self.handle_buttons()
                self.handle_dpad()
                
                # Maintain reasonable frame rate
                clock.tick(60)
                
        except KeyboardInterrupt:
            print("\nExiting Joy2Win...")
        finally:
            pygame.quit()

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Joy2Win - Controller to Mouse/Keyboard Mapper")
    parser.add_argument("--no-gui", action="store_true", help="Skip configuration GUI and use saved config")
    args = parser.parse_args()
    
    print("Joy2Win - 8BitDo Pro SN30 Controller Mapper")
    print("=" * 45)
    
    # Load or configure settings
    if args.no_gui:
        config = Config()
        print("Using saved configuration...")
    else:
        print("Opening configuration window...")
        config = show_config_window()
    
    # Start the controller mapper
    app = Joy2Win(config)
    app.run()

if __name__ == "__main__":
    main()