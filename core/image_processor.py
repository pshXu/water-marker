"""
图片处理模块 - 负责图片加载、水印添加等核心功能
"""
import io
from pathlib import Path
from typing import Tuple, Dict
from PIL import Image, ImageDraw, ImageFont
from PySide6 import QtGui
from core.font_utils import find_system_font_ttf


class ImageProcessor:
    """图片处理器"""
    
    @staticmethod
    def create_thumbnail(image_path: Path, size: Tuple[int, int] = (240, 180)) -> QtGui.QPixmap:
        """
        创建缩略图
        
        Args:
            image_path: 图片路径
            size: 缩略图尺寸
            
        Returns:
            QPixmap缩略图对象
        """
        try:
            im = Image.open(image_path).convert("RGBA")
            im.thumbnail(size, Image.LANCZOS)
            bio = io.BytesIO()
            im.save(bio, format="PNG")
            pixmap = QtGui.QPixmap()
            pixmap.loadFromData(bio.getvalue(), "PNG")
            return pixmap
        except Exception as e:
            print(f"创建缩略图失败 {image_path}: {e}")
            return QtGui.QPixmap()
    
    @staticmethod
    def load_image_as_pixmap(image_path: Path) -> Tuple[QtGui.QPixmap, Tuple[int, int]]:
        """
        加载图片为QPixmap
        
        Args:
            image_path: 图片路径
            
        Returns:
            (QPixmap对象, 原始尺寸(width, height))
        """
        try:
            pil_image = Image.open(image_path).convert("RGBA")
            original_size = pil_image.size
            
            bio = io.BytesIO()
            pil_image.save(bio, format="PNG")
            pixmap = QtGui.QPixmap()
            pixmap.loadFromData(bio.getvalue(), "PNG")
            
            return pixmap, original_size
        except Exception as e:
            print(f"加载图片失败 {image_path}: {e}")
            return QtGui.QPixmap(), (0, 0)
    
    @staticmethod
    def add_watermark(image_path: Path, output_path: Path, settings: Dict, output_format: str = "PNG") -> bool:
        """
        给图片添加水印并保存
        
        Args:
            image_path: 源图片路径
            output_path: 输出路径
            settings: 水印设置字典
            output_format: 输出格式 ("PNG" 或 "JPEG")
            
        Returns:
            是否成功
        """
        try:
            # 加载图片
            pil_image = Image.open(image_path).convert("RGBA")
            width, height = pil_image.size
            
            # 创建透明层
            overlay = Image.new("RGBA", (width, height), (255, 255, 255, 0))
            draw = ImageDraw.Draw(overlay)
            
            # 加载字体
            font = ImageProcessor._load_font(settings)
            
            # 获取文本
            text = settings.get("text", "")
            if not text:
                # 如果没有文本，直接保存原图
                if output_format == "JPEG":
                    rgb_image = pil_image.convert("RGB")
                    rgb_image.save(output_path, "JPEG", quality=95)
                else:
                    pil_image.save(output_path, "PNG")
                return True
            
            # 计算文本尺寸和位置
            text_bbox = draw.textbbox((0, 0), text, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_height = text_bbox[3] - text_bbox[1]
            
            rel_x = settings.get("rel_x", 0.5)
            rel_y = settings.get("rel_y", 0.5)
            x = int(width * rel_x - text_width / 2)
            y = int(height * rel_y - text_height / 2)
            
            # 获取颜色和透明度
            color_hex = settings.get("color", "#FFFFFF")
            color_rgb = tuple(int(color_hex.lstrip("#")[i:i+2], 16) for i in (0, 2, 4))
            opacity = int(settings.get("opacity", 40) * 255 / 100)
            rgba = (color_rgb[0], color_rgb[1], color_rgb[2], opacity)
            
            # 绘制文本
            draw.text((x, y), text, fill=rgba, font=font)
            
            # 合成图片
            result = Image.alpha_composite(pil_image, overlay)
            
            # 保存
            if output_format == "JPEG":
                bg = Image.new("RGB", (width, height), (255, 255, 255))
                bg.paste(result, mask=result.split()[3])
                bg.save(output_path, "JPEG", quality=95)
            else:
                result.save(output_path, "PNG")
            
            return True
            
        except Exception as e:
            print(f"添加水印失败 {image_path}: {e}")
            return False
    
    @staticmethod
    def _load_font(settings: Dict) -> ImageFont.FreeTypeFont:
        """
        加载字体
        
        Args:
            settings: 包含字体信息的设置字典
            
        Returns:
            PIL字体对象
        """
        family = settings.get("font_family", "Arial")
        size_px = int(settings.get("font_size", 40))
        
        ttf_path = find_system_font_ttf(family)
        
        try:
            if ttf_path:
                return ImageFont.truetype(ttf_path, size_px)
            else:
                return ImageFont.load_default()
        except Exception:
            return ImageFont.load_default()