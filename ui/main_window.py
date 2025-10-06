"""
主窗口UI模块 - 负责界面展示和用户交互（完整版）
"""
import json
from pathlib import Path
from PySide6 import QtCore, QtGui, QtWidgets
from config import (
    APP_NAME, SUPPORTED_FORMATS, PRESET_POSITIONS, 
    THUMBNAIL_SIZE, DEFAULT_SCENE_SIZE, LAST_SETTINGS_FILE
)
from core.image_processor import ImageProcessor
from core.template_manager import TemplateManager
from ui.draggable_text import DraggableTextItem


class WatermarkerMainWindow(QtWidgets.QMainWindow):
    """水印应用主窗口"""
    
    def __init__(self):
        super().__init__()
        
        # 初始化数据
        self.image_list = []
        self.current_index = None
        self.current_pixmap_item = None
        
        # 初始化管理器
        self.image_processor = ImageProcessor()
        self.template_manager = TemplateManager()
        
        # 位置和缩放
        self._ui_rel_x = 0.5
        self._ui_rel_y = 0.5
        self.original_image_size = (800, 600)
        self.preview_scale = 1.0
        
        # 加载上次设置
        self.last_settings = self._load_last_settings()
        
        # 构建UI
        self._setup_ui()
        self._apply_settings_to_ui(self.last_settings)
        
    def _setup_ui(self):
        """设置用户界面"""
        self.setWindowTitle(APP_NAME)
        self.resize(1100, 700)
        self.setAcceptDrops(True)
        
        # 中央窗口
        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        main_layout = QtWidgets.QHBoxLayout(central)
        
        # 左侧面板
        left_panel = self._create_left_panel()
        main_layout.addLayout(left_panel, 1)
        
        # 右侧面板
        right_panel = self._create_right_panel()
        main_layout.addLayout(right_panel, 3)
        
        # 状态栏
        self.status = QtWidgets.QStatusBar()
        self.setStatusBar(self.status)
    
    def _create_left_panel(self):
        """创建左侧面板"""
        layout = QtWidgets.QVBoxLayout()
        
        # 导入按钮组
        import_layout = QtWidgets.QHBoxLayout()
        btn_add_files = QtWidgets.QPushButton("Add Files")
        btn_add_folder = QtWidgets.QPushButton("Add Folder")
        btn_clear = QtWidgets.QPushButton("Clear")
        
        btn_add_files.clicked.connect(self.on_add_files)
        btn_add_folder.clicked.connect(self.on_add_folder)
        btn_clear.clicked.connect(self.on_clear_images)
        
        import_layout.addWidget(btn_add_files)
        import_layout.addWidget(btn_add_folder)
        import_layout.addWidget(btn_clear)
        layout.addLayout(import_layout)
        
        # 图片列表
        self.list_widget = QtWidgets.QListWidget()
        self.list_widget.setIconSize(QtCore.QSize(*THUMBNAIL_SIZE))
        self.list_widget.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
        self.list_widget.itemSelectionChanged.connect(self.on_list_selection_changed)
        layout.addWidget(self.list_widget, 1)
        
        # 导出选项组
        export_group = self._create_export_group()
        layout.addWidget(export_group)
        
        # 导出按钮
        btn_export = QtWidgets.QPushButton("Export All")
        btn_export.clicked.connect(self.on_export_all)
        layout.addWidget(btn_export)
        
        return layout
    
    def _create_export_group(self):
        """创建导出选项组"""
        group = QtWidgets.QGroupBox("Export")
        layout = QtWidgets.QFormLayout()
        group.setLayout(layout)
        
        # 输出文件夹
        self.output_folder_edit = QtWidgets.QLineEdit()
        btn_browse = QtWidgets.QPushButton("Browse")
        btn_browse.clicked.connect(self.on_choose_output_folder)
        
        folder_layout = QtWidgets.QHBoxLayout()
        folder_layout.addWidget(self.output_folder_edit)
        folder_layout.addWidget(btn_browse)
        layout.addRow("Output folder:", folder_layout)
        
        # 覆盖选项
        self.chk_allow_overwrite = QtWidgets.QCheckBox(
            "Allow exporting to original image folder (may overwrite)"
        )
        layout.addRow(self.chk_allow_overwrite)
        
        # 命名规则
        naming_layout = QtWidgets.QHBoxLayout()
        self.edit_prefix = QtWidgets.QLineEdit()
        self.edit_prefix.setPlaceholderText("prefix (e.g. wm_)")
        self.edit_suffix = QtWidgets.QLineEdit()
        self.edit_suffix.setPlaceholderText("suffix (e.g. _watermarked)")
        
        naming_layout.addWidget(QtWidgets.QLabel("Prefix:"))
        naming_layout.addWidget(self.edit_prefix)
        naming_layout.addWidget(QtWidgets.QLabel("Suffix:"))
        naming_layout.addWidget(self.edit_suffix)
        layout.addRow("Naming:", naming_layout)
        
        # 输出格式
        self.format_combo = QtWidgets.QComboBox()
        self.format_combo.addItems(["PNG", "JPEG"])
        layout.addRow("Output format:", self.format_combo)
        
        return group
    
    def _create_right_panel(self):
        """创建右侧面板"""
        layout = QtWidgets.QVBoxLayout()
        
        # 预览区域
        preview_frame = QtWidgets.QFrame()
        preview_frame.setFrameShape(QtWidgets.QFrame.StyledPanel)
        preview_layout = QtWidgets.QVBoxLayout(preview_frame)
        
        self.graphics_view = QtWidgets.QGraphicsView()
        self.graphics_scene = QtWidgets.QGraphicsScene()
        self.graphics_view.setScene(self.graphics_scene)
        self.graphics_view.setRenderHint(QtGui.QPainter.Antialiasing)
        self.graphics_view.setRenderHint(QtGui.QPainter.SmoothPixmapTransform)
        preview_layout.addWidget(self.graphics_view)
        
        # 水印文本项
        self.watermark_item = DraggableTextItem()
        self.graphics_scene.addItem(self.watermark_item)
        self.watermark_item.moved.connect(self.on_watermark_moved)
        
        layout.addWidget(preview_frame, 3)
        
        # 控制区域
        controls_frame = self._create_controls_frame()
        layout.addWidget(controls_frame, 2)
        
        return layout
    
    def _create_controls_frame(self):
        """创建控制面板"""
        frame = QtWidgets.QFrame()
        frame.setFrameShape(QtWidgets.QFrame.StyledPanel)
        layout = QtWidgets.QVBoxLayout(frame)
        
        # 文本输入
        text_layout = QtWidgets.QHBoxLayout()
        text_layout.addWidget(QtWidgets.QLabel("Text:"))
        self.text_edit = QtWidgets.QLineEdit()
        self.text_edit.textChanged.connect(self.on_text_changed)
        text_layout.addWidget(self.text_edit, 1)
        layout.addLayout(text_layout)
        
        # 字体和大小
        font_layout = QtWidgets.QHBoxLayout()
        font_layout.addWidget(QtWidgets.QLabel("Font:"))
        self.font_combo = QtWidgets.QFontComboBox()
        self.font_combo.currentFontChanged.connect(self.on_font_changed)
        font_layout.addWidget(self.font_combo, 2)
        
        font_layout.addWidget(QtWidgets.QLabel("Size:"))
        self.spin_size = QtWidgets.QSpinBox()
        self.spin_size.setRange(6, 500)
        self.spin_size.valueChanged.connect(self.on_font_changed)
        font_layout.addWidget(self.spin_size)
        layout.addLayout(font_layout)
        
        # 颜色和透明度
        color_layout = QtWidgets.QHBoxLayout()
        color_layout.addWidget(QtWidgets.QLabel("Color:"))
        self.color_btn = QtWidgets.QPushButton()
        self.color_btn.setFixedWidth(40)
        self.color_btn.clicked.connect(self.on_pick_color)
        color_layout.addWidget(self.color_btn)
        
        color_layout.addWidget(QtWidgets.QLabel("Opacity:"))
        self.opacity_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.opacity_slider.setRange(0, 100)
        self.opacity_slider.valueChanged.connect(self.on_opacity_changed)
        color_layout.addWidget(self.opacity_slider)
        layout.addLayout(color_layout)
        
        # 预设位置按钮
        position_layout = QtWidgets.QHBoxLayout()
        for key, (x, y, tooltip) in PRESET_POSITIONS.items():
            btn = QtWidgets.QPushButton(key)
            btn.setToolTip(tooltip)
            btn.clicked.connect(lambda checked, k=key: self.on_preset_position(k))
            position_layout.addWidget(btn)
        layout.addLayout(position_layout)
        
        # 模板控制
        template_layout = QtWidgets.QHBoxLayout()
        self.tmpl_name = QtWidgets.QLineEdit()
        self.tmpl_name.setPlaceholderText("Template name")
        template_layout.addWidget(self.tmpl_name)
        
        btn_save_tmpl = QtWidgets.QPushButton("Save")
        btn_load_tmpl = QtWidgets.QPushButton("Load")
        btn_del_tmpl = QtWidgets.QPushButton("Delete")
        
        btn_save_tmpl.clicked.connect(self.on_save_template)
        btn_load_tmpl.clicked.connect(self.on_load_template)
        btn_del_tmpl.clicked.connect(self.on_delete_template)
        
        template_layout.addWidget(btn_save_tmpl)
        template_layout.addWidget(btn_load_tmpl)
        template_layout.addWidget(btn_del_tmpl)
        layout.addLayout(template_layout)
        
        # 模板列表
        self.tmpl_combo = QtWidgets.QComboBox()
        layout.addWidget(self.tmpl_combo)
        self._refresh_template_list()
        
        return frame
    
    # ==================== 事件处理 ====================
    
    def dragEnterEvent(self, event):
        """拖入事件"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
    
    def dropEvent(self, event):
        """拖放事件"""
        urls = event.mimeData().urls()
        paths = [Path(u.toLocalFile()) for u in urls if u.isLocalFile()]
        
        for path in paths:
            if path.is_dir():
                self._add_folder(path)
            elif path.is_file():
                self._add_files([path])
        
        if paths:
            self.status.showMessage(f"Imported {len(paths)} items", 3000)
    
    def on_add_files(self):
        """添加文件按钮点击"""
        files, _ = QtWidgets.QFileDialog.getOpenFileNames(
            self, "Select image files", str(Path.home()), 
            f"Images (*{' *'.join(SUPPORTED_FORMATS)})"
        )
        if files:
            self._add_files([Path(f) for f in files])
    
    def on_add_folder(self):
        """添加文件夹按钮点击"""
        folder = QtWidgets.QFileDialog.getExistingDirectory(
            self, "Select folder", str(Path.home())
        )
        if folder:
            self._add_folder(Path(folder))
    
    def on_clear_images(self):
        """清空图片列表"""
        self.list_widget.clear()
        self.image_list = []
        self.current_index = None
        
        # 移除当前pixmap
        if self.current_pixmap_item:
            try:
                self.graphics_scene.removeItem(self.current_pixmap_item)
            except Exception:
                pass
            self.current_pixmap_item = None
        
        # 重置场景
        self.graphics_scene.setSceneRect(0, 0, *DEFAULT_SCENE_SIZE)
        self.original_image_size = (800, 600)
        self.preview_scale = 1.0
        
        # 重新应用水印设置
        self._apply_watermark_settings()
        
        # 重置水印位置
        rect = self.graphics_scene.sceneRect()
        br = self.watermark_item.boundingRect()
        self.watermark_item.setPos(
            rect.center().x() - br.width() / 2,
            rect.center().y() - br.height() / 2
        )
        
        self.status.showMessage("Cleared all images", 2000)
    
    def on_list_selection_changed(self):
        """列表选择改变"""
        items = self.list_widget.selectedItems()
        if not items:
            return
        
        path = Path(items[0].data(QtCore.Qt.UserRole))
        idx = next((i for i, d in enumerate(self.image_list) if d["path"] == str(path)), None)
        
        if idx is not None:
            self.current_index = idx
            self._load_preview(idx)
    
    def on_text_changed(self, text):
        """文本改变"""
        self.watermark_item.setPlainText(text)
    
    def on_font_changed(self):
        """字体或大小改变"""
        self._apply_watermark_settings()
    
    def on_pick_color(self):
        """选择颜色"""
        current_color = self.color_btn.palette().button().color()
        color = QtWidgets.QColorDialog.getColor(current_color, self, "Pick watermark color")
        
        if color.isValid():
            palette = self.color_btn.palette()
            palette.setColor(QtGui.QPalette.Button, color)
            self.color_btn.setAutoFillBackground(True)
            self.color_btn.setPalette(palette)
            self.color_btn.update()
            self._apply_watermark_settings()
    
    def on_opacity_changed(self):
        """透明度改变"""
        self._apply_watermark_settings()
    
    def on_preset_position(self, key):
        """预设位置按钮点击"""
        x, y, _ = PRESET_POSITIONS[key]
    
        # 获取场景和水印尺寸
        rect = self.graphics_scene.sceneRect()
        br = self.watermark_item.boundingRect()
    
        # 计算水印的实际可用范围（确保不超出边界）
        # 水印中心点的最小/最大位置
        min_x = br.width() / 2
        max_x = rect.width() - br.width() / 2
        min_y = br.height() / 2
        max_y = rect.height() - br.height() / 2
    
        # 根据预设相对位置计算目标位置
        target_x = rect.left() + rect.width() * x
        target_y = rect.top() + rect.height() * y
    
        # 限制在有效范围内
        target_x = max(min_x, min(target_x, max_x))
        target_y = max(min_y, min(target_y, max_y))
    
        # 计算实际的相对位置（用于保存）
        actual_rel_x = target_x / rect.width() if rect.width() > 0 else 0.5
        actual_rel_y = target_y / rect.height() if rect.height() > 0 else 0.5
    
        self._ui_rel_x = actual_rel_x
        self._ui_rel_y = actual_rel_y
    
        # 设置水印位置（减去半个宽高，因为 setPos 设置的是左上角）
        self.watermark_item.setPos(
            target_x - br.width() / 2,
            target_y - br.height() / 2
        )
    
        self.on_watermark_moved(actual_rel_x, actual_rel_y)
    
    def on_watermark_moved(self, rel_x, rel_y):
        """水印移动"""
        self._ui_rel_x = rel_x
        self._ui_rel_y = rel_y
    
    def on_save_template(self):
        """保存模板"""
        name = self.tmpl_name.text().strip()
        if not name:
            self.status.showMessage("Template name required", 3000)
            return
        
        settings = self._gather_ui_settings()
        if self.template_manager.save_template(name, settings):
            self._refresh_template_list()
            self.status.showMessage(f"Saved template '{name}'", 3000)
        else:
            self.status.showMessage("Failed to save template", 3000)
    
    def on_load_template(self):
        """加载模板"""
        name = self.tmpl_combo.currentText()
        if not name:
            self.status.showMessage("No template selected", 3000)
            return
        
        settings = self.template_manager.load_template(name)
        if settings:
            self._apply_settings_to_ui(settings)
            self._apply_watermark_settings()
            self.status.showMessage(f"Loaded template '{name}'", 3000)
        else:
            self.status.showMessage("Failed to load template", 3000)
    
    def on_delete_template(self):
        """删除模板"""
        name = self.tmpl_combo.currentText()
        if not name:
            return
        
        if self.template_manager.delete_template(name):
            self._refresh_template_list()
            self.status.showMessage(f"Deleted template '{name}'", 3000)
    
    def on_choose_output_folder(self):
        """选择输出文件夹"""
        folder = QtWidgets.QFileDialog.getExistingDirectory(
            self, "Choose output folder", str(Path.home())
        )
        if folder:
            self.output_folder_edit.setText(folder)
    
    def on_export_all(self):
        """导出所有图片"""
        if not self.image_list:
            self.status.showMessage("No images to export", 3000)
            return
        
        out_folder = Path(self.output_folder_edit.text().strip())
        if not out_folder or not str(out_folder):
            self.status.showMessage("Please set an output folder", 3000)
            return
        
        out_folder.mkdir(parents=True, exist_ok=True)
        
        allow_overwrite = self.chk_allow_overwrite.isChecked()
        prefix = self.edit_prefix.text()
        suffix = self.edit_suffix.text()
        fmt = self.format_combo.currentText()
        settings = self._gather_ui_settings()
        
        failures = []
        for idx, info in enumerate(self.image_list):
            src_path = Path(info["path"])
            
            # 确定输出文件夹
            if not allow_overwrite and src_path.parent.resolve() == out_folder.resolve():
                target_folder = out_folder / "watermarked"
                target_folder.mkdir(exist_ok=True)
            else:
                target_folder = out_folder
            
            # 生成输出文件名
            ext = ".png" if fmt == "PNG" else ".jpg"
            out_path = target_folder / f"{prefix}{src_path.stem}{suffix}{ext}"
            
            # 导出
            if not self.image_processor.add_watermark(src_path, out_path, settings, fmt):
                failures.append(str(src_path))
            
            self.status.showMessage(f"Exported {idx + 1}/{len(self.image_list)}", 1000)
            QtWidgets.QApplication.processEvents()
        
        # 保存上次设置
        self._save_last_settings()
        
        if failures:
            self.status.showMessage(f"Finished with {len(failures)} failures", 5000)
        else:
            self.status.showMessage("All images exported successfully", 3000)
    
    # ==================== 辅助方法 ====================
    
    def _add_files(self, paths):
        """添加文件到列表"""
        new_count = 0
        for path in paths:
            if path.suffix.lower() not in SUPPORTED_FORMATS:
                continue
            if any(d["path"] == str(path) for d in self.image_list):
                continue
            
            thumbnail = self.image_processor.create_thumbnail(path, THUMBNAIL_SIZE)
            if thumbnail.isNull():
                continue
            
            item = QtWidgets.QListWidgetItem(path.name)
            item.setIcon(QtGui.QIcon(thumbnail))
            item.setData(QtCore.Qt.UserRole, str(path))
            self.list_widget.addItem(item)
            
            self.image_list.append({"path": str(path), "thumbnail": thumbnail})
            new_count += 1
        
        if new_count:
            if self.current_index is None:
                self.list_widget.setCurrentRow(0)
            self.status.showMessage(f"Imported {new_count} image(s)", 3000)
    
    def _add_folder(self, folder):
        """添加文件夹中的所有图片"""
        files = []
        for ext in SUPPORTED_FORMATS:
            files.extend(folder.rglob(f"*{ext}"))
        
        if files:
            self._add_files(sorted(set(files)))
    
    def _load_preview(self, idx):
        """加载预览"""
        info = self.image_list[idx]
        path = Path(info["path"])
        
        pixmap, original_size = self.image_processor.load_image_as_pixmap(path)
        if pixmap.isNull():
            self.status.showMessage(f"Failed to load {path.name}", 3000)
            return
        
        self.original_image_size = original_size
        
        # 移除旧的pixmap
        if self.current_pixmap_item:
            try:
                self.graphics_scene.removeItem(self.current_pixmap_item)
            except Exception:
                pass
        
        # 缩放pixmap以适应视图
        view_size = self.graphics_view.viewport().size()
        original_width = pixmap.width()
        
        if not view_size.isEmpty():
            pixmap = pixmap.scaled(view_size, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
        
        # 计算缩放比例
        self.preview_scale = pixmap.width() / original_width if original_width > 0 else 1.0
        
        # 设置场景
        self.graphics_scene.setSceneRect(0, 0, pixmap.width(), pixmap.height())
        self.current_pixmap_item = self.graphics_scene.addPixmap(pixmap)
        self.current_pixmap_item.setZValue(0)
        
        # 确保水印在场景中
        if self.watermark_item.scene() is None:
            self.graphics_scene.addItem(self.watermark_item)
        self.watermark_item.setZValue(1)
        
        # 应用水印设置
        self._apply_watermark_settings()
        
        # 设置水印位置
        rect = QtCore.QRectF(0, 0, pixmap.width(), pixmap.height())
        self.watermark_item.set_pixmap_rect(rect)
        
        bx = rect.left() + rect.width() * self._ui_rel_x
        by = rect.top() + rect.height() * self._ui_rel_y
        br = self.watermark_item.boundingRect()
        self.watermark_item.setPos(bx - br.width() / 2, by - br.height() / 2)
        
        self.graphics_view.fitInView(self.graphics_scene.itemsBoundingRect(), QtCore.Qt.KeepAspectRatio)
    
    def _apply_watermark_settings(self):
        """应用水印设置到预览"""
        text = self.text_edit.text()
        self.watermark_item.setPlainText(text if text else "")
        
        qfont = self.font_combo.currentFont()
        size = self.spin_size.value()
        scaled_size = int(size * self.preview_scale)
        
        font = QtGui.QFont(qfont.family(), scaled_size)
        self.watermark_item.setFont(font)
        
        color = self.color_btn.palette().button().color()
        opacity = self.opacity_slider.value() / 100.0
        color.setAlphaF(opacity)
        self.watermark_item.setDefaultTextColor(color)
    
    def _gather_ui_settings(self):
        """收集UI设置"""
        return {
            "text": self.text_edit.text(),
            "font_family": self.font_combo.currentFont().family(),
            "font_size": self.spin_size.value(),
            "color": self.color_btn.palette().button().color().name(),
            "opacity": self.opacity_slider.value(),
            "rel_x": self._ui_rel_x,
            "rel_y": self._ui_rel_y,
        }
    
    def _apply_settings_to_ui(self, settings):
        """应用设置到UI"""
        self.text_edit.setText(settings.get("text", ""))
        
        family = settings.get("font_family", "Arial")
        self.font_combo.setCurrentFont(QtGui.QFont(family))
        
        self.spin_size.setValue(settings.get("font_size", 40))
        
        color = QtGui.QColor(settings.get("color", "#FFFFFF"))
        palette = self.color_btn.palette()
        palette.setColor(QtGui.QPalette.Button, color)
        self.color_btn.setAutoFillBackground(True)
        self.color_btn.setPalette(palette)
        
        self.opacity_slider.setValue(settings.get("opacity", 40))
        
        self._ui_rel_x = settings.get("rel_x", 0.5)
        self._ui_rel_y = settings.get("rel_y", 0.5)
    
    def _refresh_template_list(self):
        """刷新模板列表"""
        self.tmpl_combo.clear()
        templates = self.template_manager.list_templates()
        self.tmpl_combo.addItems(templates)
    
    def _load_last_settings(self):
        """加载上次设置"""
        if LAST_SETTINGS_FILE.exists():
            try:
                with open(LAST_SETTINGS_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return self.template_manager.get_default_template()
    
    def _save_last_settings(self):
        """保存当前设置"""
        try:
            with open(LAST_SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(self._gather_ui_settings(), f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存设置失败: {e}")
    
    def closeEvent(self, event):
        """关闭事件"""
        self._save_last_settings()
        super().closeEvent(event)