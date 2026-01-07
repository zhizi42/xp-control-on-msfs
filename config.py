import os

from qfluentwidgets import ConfigItem, QConfig, qconfig, RangeValidator, RangeConfigItem, ColorConfigItem


class Config(QConfig):
    
    control_enabled_throttle = ConfigItem("control_window", "control_enabled_throttle", True)
    control_window_size = RangeConfigItem("control_window", "control_window_size", 120, RangeValidator(50, 300))
    control_window_alpha = RangeConfigItem("control_window", "control_window_alpha", 1, RangeValidator(1, 255))
    control_window_color = ColorConfigItem("control_window", "control_window_color", "#FFFFFFFF")
    control_window_gamepad_max_length = RangeConfigItem("control_window", "control_window_gamepad_max_length", 360, RangeValidator(200, 500))
    control_window_gamepad_return_center = ConfigItem("control_window", "control_window_gamepad_return_center", True)

DATA_PATH = os.path.expanduser("~/AppData/Local/X-Plane control on MSFS/").replace("\\", "/")

cfg = Config()
qconfig.load(os.path.join(DATA_PATH, "Config/config.json"), cfg)
