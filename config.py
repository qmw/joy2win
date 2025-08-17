#!/usr/bin/env python3
"""
Configuration module for Joy2Win
Handles saving and loading controller mappings
"""

import json
import os
from pynput.keyboard import Key

class Config:
    def __init__(self):
        self.config_file = "joy2win_config.json"
        self.default_config = {
            "mouse_sensitivity": 10.0,
            "deadzone": 0.1,
            "button_mappings": {
                "a": "left_click",
                "b": "right_click", 
                "x": "t",
                "y": "h",
                "left_bumper": "esc",
                "right_bumper": "enter",
                "left_trigger": "c",
                "right_trigger": "e"
            },
            "dpad_mappings": {
                "up": "up_arrow",
                "down": "down_arrow", 
                "left": "left_arrow",
                "right": "right_arrow"
            }
        }
        self.config = self.load_config()
    
    def load_config(self):
        """Load configuration from file or create default"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                # Ensure all required keys exist
                for key in self.default_config:
                    if key not in config:
                        config[key] = self.default_config[key]
                return config
            except (json.JSONDecodeError, IOError):
                return self.default_config.copy()
        else:
            return self.default_config.copy()
    
    def save_config(self):
        """Save current configuration to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=4)
            return True
        except IOError:
            return False
    
    def get_key_from_string(self, key_string):
        """Convert string representation to pynput Key or character"""
        key_map = {
            "up_arrow": Key.up,
            "down_arrow": Key.down,
            "left_arrow": Key.left,
            "right_arrow": Key.right,
            "space": Key.space,
            "enter": Key.enter,
            "ctrl": Key.ctrl,
            "shift": Key.shift,
            "alt": Key.alt,
            "tab": Key.tab,
            "esc": Key.esc,
            "backspace": Key.backspace,
            "delete": Key.delete,
            "home": Key.home,
            "end": Key.end,
            "page_up": Key.page_up,
            "page_down": Key.page_down,
            "f1": Key.f1, "f2": Key.f2, "f3": Key.f3, "f4": Key.f4,
            "f5": Key.f5, "f6": Key.f6, "f7": Key.f7, "f8": Key.f8,
            "f9": Key.f9, "f10": Key.f10, "f11": Key.f11, "f12": Key.f12
        }
        
        if key_string in key_map:
            return key_map[key_string]
        elif len(key_string) == 1:
            return key_string.lower()
        else:
            return key_string.lower()
    
    def get_string_from_key(self, key):
        """Convert pynput Key to string representation"""
        if hasattr(key, 'name'):
            return key.name
        else:
            return str(key)
