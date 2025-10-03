"""
模板管理模块 - 负责模板的保存、加载和管理
"""
import json
from pathlib import Path
from typing import Dict, List, Optional
from config import TEMPLATES_DIR, DEFAULT_TEMPLATE


class TemplateManager:
    """水印模板管理器"""
    
    def __init__(self):
        self.templates_dir = TEMPLATES_DIR
        self.templates_dir.mkdir(parents=True, exist_ok=True)
    
    def save_template(self, name: str, settings: Dict) -> bool:
        """
        保存模板
        
        Args:
            name: 模板名称
            settings: 模板设置字典
            
        Returns:
            是否保存成功
        """
        try:
            template_file = self.templates_dir / f"{name}.json"
            with open(template_file, "w", encoding="utf-8") as f:
                json.dump(settings, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存模板失败: {e}")
            return False
    
    def load_template(self, name: str) -> Optional[Dict]:
        """
        加载模板
        
        Args:
            name: 模板名称
            
        Returns:
            模板设置字典，如果失败返回None
        """
        try:
            template_file = self.templates_dir / f"{name}.json"
            if not template_file.exists():
                return None
            
            with open(template_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"加载模板失败: {e}")
            return None
    
    def delete_template(self, name: str) -> bool:
        """
        删除模板
        
        Args:
            name: 模板名称
            
        Returns:
            是否删除成功
        """
        try:
            template_file = self.templates_dir / f"{name}.json"
            if template_file.exists():
                template_file.unlink()
                return True
            return False
        except Exception as e:
            print(f"删除模板失败: {e}")
            return False
    
    def list_templates(self) -> List[str]:
        """
        列出所有模板名称
        
        Returns:
            模板名称列表
        """
        try:
            templates = []
            for file in self.templates_dir.glob("*.json"):
                templates.append(file.stem)
            return sorted(templates)
        except Exception as e:
            print(f"列出模板失败: {e}")
            return []
    
    def get_default_template(self) -> Dict:
        """
        获取默认模板设置
        
        Returns:
            默认模板设置字典
        """
        return DEFAULT_TEMPLATE.copy()