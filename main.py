#!/usr/bin/env python3
"""
LocalWatermarker - 本地图片水印应用程序

主入口文件
"""
import sys
from PySide6.QtWidgets import QApplication
from ui.main_window import WatermarkerMainWindow


def main():
    """程序主入口"""
    app = QApplication(sys.argv)
    
    # 设置应用程序信息
    app.setApplicationName("LocalWatermarker")
    app.setOrganizationName("LocalWatermarker")
    
    # 创建并显示主窗口
    window = WatermarkerMainWindow()
    window.show()
    
    # 运行应用程序
    sys.exit(app.exec())


if __name__ == "__main__":
    main()