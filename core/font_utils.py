"""
字体工具模块 - 负责字体查找和加载
"""
import sys
from pathlib import Path


def find_system_font_ttf(family_name: str):
    """
    查找系统字体文件
    
    Args:
        family_name: 字体家族名称
        
    Returns:
        字体文件路径，如果未找到返回None
    """
    candidates = []
    
    # 根据操作系统收集字体文件
    if sys.platform.startswith("win"):
        candidates += list(Path("C:/Windows/Fonts").glob("**/*.ttf"))
        candidates += list(Path("C:/Windows/Fonts").glob("**/*.ttc"))
    elif sys.platform == "darwin":
        candidates += list(Path("/System/Library/Fonts").glob("**/*.ttf"))
        candidates += list(Path("/System/Library/Fonts").glob("**/*.ttc"))
        candidates += list(Path("/Library/Fonts").glob("**/*.ttf"))
        candidates += list(Path("/Library/Fonts").glob("**/*.ttc"))
        candidates += list(Path.home().joinpath("Library/Fonts").glob("**/*.ttf"))
        candidates += list(Path.home().joinpath("Library/Fonts").glob("**/*.ttc"))
    else:  # Linux
        candidates += list(Path("/usr/share/fonts").glob("**/*.ttf"))
        candidates += list(Path("/usr/share/fonts").glob("**/*.ttc"))
        candidates += list(Path.home().joinpath(".fonts").glob("**/*.ttf"))
        candidates += list(Path.home().joinpath(".fonts").glob("**/*.ttc"))

    fname_lower = family_name.lower()
    
    # 优先查找匹配的字体
    for p in candidates:
        name = p.stem.lower()
        if fname_lower in name or name in fname_lower:
            return str(p)
    
    # 如果没找到，尝试使用系统默认中文字体
    chinese_font = _find_chinese_font()
    if chinese_font:
        return chinese_font
    
    # 最后的fallback：返回第一个找到的字体
    return str(candidates[0]) if candidates else None


def _find_chinese_font():
    """
    查找系统默认的中文字体
    
    Returns:
        中文字体路径，如果未找到返回None
    """
    if sys.platform.startswith("win"):
        chinese_fonts = ["msyh.ttc", "simhei.ttf", "simsun.ttc", "微软雅黑.ttf"]
        for font_name in chinese_fonts:
            font_path = Path("C:/Windows/Fonts") / font_name
            if font_path.exists():
                return str(font_path)
                
    elif sys.platform == "darwin":
        chinese_fonts = ["PingFang.ttc", "STHeiti Light.ttc", "Hiragino Sans GB.ttc"]
        for font_name in chinese_fonts:
            for base_dir in [Path("/System/Library/Fonts"), Path("/Library/Fonts")]:
                for p in base_dir.rglob(font_name):
                    if p.exists():
                        return str(p)
                        
    else:  # Linux
        for p in Path("/usr/share/fonts").rglob("*.ttf"):
            if any(cf.lower() in p.name.lower() for cf in ["wqy", "droid", "noto", "cjk"]):
                return str(p)
    
    return None