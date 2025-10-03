# LocalWatermarker

一个基于 PySide6 和 Pillow 的本地图片水印应用程序。

## 功能特性

- ✅ 支持拖拽或文件对话框导入图片（单个/多个/文件夹）
- ✅ 缩略图列表预览
- ✅ 实时预览可拖拽的文本水印
- ✅ 自定义水印文本、字体、大小、颜色、透明度
- ✅ 九宫格预设位置 + 手动拖拽
- ✅ 批量导出，支持 PNG/JPEG 格式
- ✅ 模板保存/加载/删除功能
- ✅ 自动保存上次使用的设置

## 项目结构

```
watermarker/
├── main.py                 # 程序入口
├── config.py              # 配置文件
├── ui/                    # UI模块
│   ├── __init__.py
│   ├── main_window.py     # 主窗口
│   └── draggable_text.py  # 可拖拽文本组件
├── core/                  # 核心功能模块
│   ├── __init__.py
│   ├── image_processor.py # 图片处理
│   ├── template_manager.py # 模板管理
│   └── font_utils.py      # 字体工具
├── data/                  # 数据目录
│   └── templates/         # 模板存储文件夹
└── README.md
```

## 安装依赖

```bash
pip install PySide6 Pillow
```

## 运行程序

```bash
python main.py
```

## 使用说明

### 1. 导入图片
- 点击 "Add Files" 选择单个或多个图片
- 点击 "Add Folder" 导入整个文件夹
- 或直接拖拽文件/文件夹到窗口

### 2. 设置水印
- 在右侧控制面板输入水印文本
- 选择字体、大小、颜色和透明度
- 使用预设位置按钮或直接在预览区拖动水印

### 3. 保存模板
- 设置好水印样式后，在 "Template name" 输入框输入名称
- 点击 "Save" 保存当前设置为模板
- 下次可从下拉列表选择并点击 "Load" 快速应用

### 4. 导出图片
- 设置输出文件夹
- 配置文件名前缀/后缀（可选）
- 选择输出格式（PNG 或 JPEG）
- 点击 "Export All" 批量导出

## 配置说明

### 用户配置目录
- Windows: `C:\Users\<用户名>\.localwatermarker\`
- macOS: `/Users/<用户名>/.localwatermarker/`
- Linux: `/home/<用户名>/.localwatermarker/`

### 模板存储位置
模板文件以 JSON 格式存储在：
```
项目目录/data/templates/
```

每个模板是一个单独的 `.json` 文件，包含：
- 文本内容
- 字体家族
- 字体大小
- 颜色
- 透明度
- 相对位置

## 支持的图片格式

- JPEG (.jpg, .jpeg)
- PNG (.png)
- BMP (.bmp)
- TIFF (.tif, .tiff)

## 开发说明

### 架构设计

项目采用分层架构：
- **UI层** (`ui/`): 负责界面展示和用户交互
- **核心层** (`core/`): 负责业务逻辑和数据处理
- **配置层** (`config.py`): 全局配置和常量

### 扩展功能

如需添加新功能，建议：
1. UI相关：在 `ui/` 模块添加新组件
2. 业务逻辑：在 `core/` 模块添加新处理器
3. 配置项：在 `config.py` 添加新常量

## 常见问题

### Q: 中文水印无法显示？
A: 程序会自动查找系统中文字体。如果仍无法显示，请确保系统已安装中文字体。

### Q: 预览和导出效果不一致？
A: 程序已针对此问题进行优化，预览会根据缩放比例调整字体大小，确保与导出效果一致。

### Q: 如何备份我的模板？
A: 直接复制 `data/templates/` 文件夹即可。

## 许可证

MIT License

## 作者

LocalWatermarker Team