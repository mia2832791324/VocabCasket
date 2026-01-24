"""
配置管理模块
管理应用程序设置，如主题、窗口大小等
"""

import os
import json
from typing import Any, Optional


class Config:
    """应用配置管理类"""
    
    # 默认配置
    DEFAULTS = {
        'theme': 'light',           # 主题: light / dark
        'window_width': 1000,
        'window_height': 700,
        'font_size': 10,
        'auto_translate': True,     # 自动翻译
        'auto_pronounce': False,    # 自动发音
        'sidebar_visible': True,    # 侧边栏可见
        'stats_visible': True,      # 统计面板可见
    }
    
    def __init__(self, config_path: str = None):
        """
        初始化配置
        
        Args:
            config_path: 配置文件路径，默认为用户目录下的 word_notebook_config.json
        """
        if config_path is None:
            config_path = os.path.join(
                os.path.expanduser("~"), 
                "word_notebook_config.json"
            )
        
        self.config_path = config_path
        self._config = self.DEFAULTS.copy()
        self._load()
    
    def _load(self):
        """从文件加载配置"""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    saved_config = json.load(f)
                    # 合并配置，保留默认值中的新配置项
                    self._config.update(saved_config)
            except Exception as e:
                print(f"加载配置失败: {e}")
    
    def _save(self):
        """保存配置到文件"""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"保存配置失败: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置项"""
        return self._config.get(key, default)
    
    def set(self, key: str, value: Any):
        """设置配置项"""
        self._config[key] = value
        self._save()
    
    def get_theme(self) -> str:
        """获取当前主题"""
        return self._config.get('theme', 'light')
    
    def set_theme(self, theme: str):
        """设置主题"""
        if theme in ('light', 'dark'):
            self.set('theme', theme)
    
    def toggle_theme(self) -> str:
        """切换主题"""
        current = self.get_theme()
        new_theme = 'dark' if current == 'light' else 'light'
        self.set_theme(new_theme)
        return new_theme
    
    def is_dark_theme(self) -> bool:
        """是否为深色主题"""
        return self.get_theme() == 'dark'


# 单例实例
_config_instance: Optional[Config] = None


def get_config() -> Config:
    """获取配置单例实例"""
    global _config_instance
    if _config_instance is None:
        _config_instance = Config()
    return _config_instance
