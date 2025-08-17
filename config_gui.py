#!/usr/bin/env python3
"""
GUI Configuration window for Joy2Win
Allows users to configure controller mappings
"""

import tkinter as tk
from tkinter import ttk, messagebox
import pygame
from config import Config

class ConfigWindow:
    def __init__(self, config):
        self.config = config
        self.root = tk.Tk()
        self.root.title("Joy2Win Configuration")
        self.root.geometry("600x500")
        self.root.resizable(True, True)
        
        # Initialize pygame for controller detection
        pygame.init()
        pygame.joystick.init()
        
        self.create_widgets()
        
    def create_widgets(self):
        """Create the GUI widgets"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Controller info
        self.create_controller_info(main_frame)
        
        # Settings section
        self.create_settings_section(main_frame)
        
        # Button mappings section
        self.create_button_mappings_section(main_frame)
        
        # D-pad mappings section  
        self.create_dpad_mappings_section(main_frame)
        
        # Control buttons
        self.create_control_buttons(main_frame)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
    def create_controller_info(self, parent):
        """Create controller information section"""
        info_frame = ttk.LabelFrame(parent, text="Controller Information", padding="5")
        info_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        if pygame.joystick.get_count() > 0:
            joystick = pygame.joystick.Joystick(0)
            joystick.init()
            info_text = f"Connected: {joystick.get_name()}\n"
            info_text += f"Buttons: {joystick.get_numbuttons()}, "
            info_text += f"Axes: {joystick.get_numaxes()}, "
            info_text += f"Hats: {joystick.get_numhats()}"
        else:
            info_text = "No controller detected"
            
        ttk.Label(info_frame, text=info_text).grid(row=0, column=0, sticky=tk.W)
        
    def create_settings_section(self, parent):
        """Create general settings section"""
        settings_frame = ttk.LabelFrame(parent, text="General Settings", padding="5")
        settings_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Mouse sensitivity
        ttk.Label(settings_frame, text="Mouse Sensitivity:").grid(row=0, column=0, sticky=tk.W)
        self.sensitivity_var = tk.DoubleVar(value=self.config.config["mouse_sensitivity"])
        sensitivity_scale = ttk.Scale(settings_frame, from_=1.0, to=20.0, 
                                    variable=self.sensitivity_var, orient=tk.HORIZONTAL)
        sensitivity_scale.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 0))
        ttk.Label(settings_frame, textvariable=self.sensitivity_var).grid(row=0, column=2, padx=(5, 0))
        
        # Deadzone
        ttk.Label(settings_frame, text="Joystick Deadzone:").grid(row=1, column=0, sticky=tk.W, pady=(5, 0))
        self.deadzone_var = tk.DoubleVar(value=self.config.config["deadzone"])
        deadzone_scale = ttk.Scale(settings_frame, from_=0.0, to=0.5, 
                                 variable=self.deadzone_var, orient=tk.HORIZONTAL)
        deadzone_scale.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=(5, 0))
        ttk.Label(settings_frame, textvariable=self.deadzone_var).grid(row=1, column=2, padx=(5, 0), pady=(5, 0))
        
        settings_frame.columnconfigure(1, weight=1)
        
    def create_button_mappings_section(self, parent):
        """Create button mappings section"""
        button_frame = ttk.LabelFrame(parent, text="Button Mappings", padding="5")
        button_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Common key options
        key_options = [
            "left_click", "right_click", "middle_click",
            "a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m",
            "n", "o", "p", "q", "r", "s", "t", "u", "v", "w", "x", "y", "z",
            "0", "1", "2", "3", "4", "5", "6", "7", "8", "9",
            "space", "enter", "ctrl", "shift", "alt", "tab", "esc",
            "up_arrow", "down_arrow", "left_arrow", "right_arrow",
            "f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8", "f9", "f10", "f11", "f12"
        ]
        
        self.button_vars = {}
        buttons = [
            ("A Button:", "a"),
            ("B Button:", "b"), 
            ("X Button:", "x"),
            ("Y Button:", "y"),
            ("Left Bumper:", "left_bumper"),
            ("Right Bumper:", "right_bumper"),
            ("Left Trigger:", "left_trigger"),
            ("Right Trigger:", "right_trigger")
        ]
        
        for i, (label, key) in enumerate(buttons):
            row = i // 2
            col = (i % 2) * 2
            
            ttk.Label(button_frame, text=label).grid(row=row, column=col, sticky=tk.W, padx=(0, 5))
            
            self.button_vars[key] = tk.StringVar(value=self.config.config["button_mappings"][key])
            combobox = ttk.Combobox(button_frame, textvariable=self.button_vars[key], 
                                  values=key_options, state="readonly", width=15)
            combobox.grid(row=row, column=col+1, sticky=tk.W, padx=(0, 20), pady=2)
            
        button_frame.columnconfigure(1, weight=1)
        button_frame.columnconfigure(3, weight=1)
        
    def create_dpad_mappings_section(self, parent):
        """Create D-pad mappings section"""
        dpad_frame = ttk.LabelFrame(parent, text="D-Pad Mappings", padding="5")
        dpad_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        key_options = [
            "up_arrow", "down_arrow", "left_arrow", "right_arrow",
            "w", "a", "s", "d", "space", "enter", "ctrl", "shift"
        ]
        
        self.dpad_vars = {}
        dpads = [
            ("Up:", "up"),
            ("Down:", "down"),
            ("Left:", "left"), 
            ("Right:", "right")
        ]
        
        for i, (label, key) in enumerate(dpads):
            row = i // 2
            col = (i % 2) * 2
            
            ttk.Label(dpad_frame, text=label).grid(row=row, column=col, sticky=tk.W, padx=(0, 5))
            
            self.dpad_vars[key] = tk.StringVar(value=self.config.config["dpad_mappings"][key])
            combobox = ttk.Combobox(dpad_frame, textvariable=self.dpad_vars[key],
                                  values=key_options, state="readonly", width=15)
            combobox.grid(row=row, column=col+1, sticky=tk.W, padx=(0, 20), pady=2)
            
        dpad_frame.columnconfigure(1, weight=1)
        dpad_frame.columnconfigure(3, weight=1)
        
    def create_control_buttons(self, parent):
        """Create control buttons"""
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=4, column=0, columnspan=2, pady=(10, 0))
        
        ttk.Button(button_frame, text="Save & Start", command=self.save_and_start).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Save", command=self.save_config).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Reset to Defaults", command=self.reset_defaults).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Cancel", command=self.cancel).pack(side=tk.LEFT)
        
    def save_config(self):
        """Save the current configuration"""
        # Update config with current values
        self.config.config["mouse_sensitivity"] = self.sensitivity_var.get()
        self.config.config["deadzone"] = self.deadzone_var.get()
        
        for key, var in self.button_vars.items():
            self.config.config["button_mappings"][key] = var.get()
            
        for key, var in self.dpad_vars.items():
            self.config.config["dpad_mappings"][key] = var.get()
            
        if self.config.save_config():
            messagebox.showinfo("Success", "Configuration saved successfully!")
        else:
            messagebox.showerror("Error", "Failed to save configuration!")
            
    def save_and_start(self):
        """Save configuration and start the controller mapper"""
        self.save_config()
        self.root.quit()
        
    def reset_defaults(self):
        """Reset all settings to defaults"""
        if messagebox.askyesno("Reset", "Reset all settings to defaults?"):
            self.config.config = self.config.default_config.copy()
            
            # Update GUI elements
            self.sensitivity_var.set(self.config.config["mouse_sensitivity"])
            self.deadzone_var.set(self.config.config["deadzone"])
            
            for key, var in self.button_vars.items():
                var.set(self.config.config["button_mappings"][key])
                
            for key, var in self.dpad_vars.items():
                var.set(self.config.config["dpad_mappings"][key])
                
    def cancel(self):
        """Cancel without saving"""
        self.root.quit()
        
    def run(self):
        """Run the configuration window"""
        self.root.mainloop()
        return True  # Return True if user wants to start the mapper

def show_config_window():
    """Show the configuration window and return config"""
    config = Config()
    window = ConfigWindow(config)
    window.run()
    return config
