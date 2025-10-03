"""
配置文件 - 存放全局配置和常量
"""
from pathlib import Path

# 应用信息
APP_NAME = "LocalWatermarker"
APP_VERSION = "1.0.0"

# 目录配置
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
TEMPLATES_DIR = DATA_DIR / "templates"

# 用户配置目录
USER_CONFIG_DIR = Path.home() / f".{APP_NAME.lower()}"
SETTINGS_FILE = USER_CONFIG_DIR / "settings.json"
LAST_SETTINGS_FILE = USER_CONFIG_DIR / "last_settings.json"

# 确保目录存在
USER_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)

# 支持的图片格式
SUPPORTED_FORMATS = [".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"]

# 默认模板设置
DEFAULT_TEMPLATE = {
    "text": "Sample Watermark",
    "font_family": "Arial",
    "font_size": 40,
    "color": "#FFFFFF",
    "opacity": 40,
    "rel_x": 0.5,
    "rel_y": 0.5,
}

# 预设位置
PRESET_POSITIONS = {
    "TL": (0.05, 0.05, "Top Left"),
    "TR": (0.95, 0.05, "Top Right"),
    "CC": (0.5, 0.5, "Center"),
    "BL": (0.05, 0.95, "Bottom Left"),
    "BR": (0.95, 0.95, "Bottom Right"),
}

# UI配置
THUMBNAIL_SIZE = (240, 180)
DEFAULT_SCENE_SIZE = (400, 300)