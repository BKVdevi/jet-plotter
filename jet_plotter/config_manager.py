"""
Jet Data Plotter v5.0 - Модульная версия
Конфигурационный файл и менеджер конфигураций
"""

import json
import os
from typing import Dict, List, Optional


class ConfigManager:
    """Менеджер для сохранения и загрузки конфигураций графиков."""
    
    def __init__(self, config_dir: str = "plot_configs"):
        self.config_dir = config_dir
        if not os.path.exists(config_dir):
            os.makedirs(config_dir)
    
    def save_config(self, name: str, config: Dict) -> bool:
        """Сохранить конфигурацию в JSON файл."""
        try:
            filepath = os.path.join(self.config_dir, f"{name}.json")
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False, default=str)
            return True
        except Exception as e:
            print(f"Ошибка при сохранении конфигурации: {e}")
            return False
    
    def load_config(self, name: str) -> Optional[Dict]:
        """Загрузить конфигурацию из JSON файла."""
        try:
            filepath = os.path.join(self.config_dir, f"{name}.json")
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Ошибка при загрузке конфигурации: {e}")
            return None
    
    def list_configs(self) -> List[str]:
        """Получить список всех сохранённых конфигураций."""
        try:
            configs = []
            for file in os.listdir(self.config_dir):
                if file.endswith('.json'):
                    configs.append(file[:-5])
            return sorted(configs)
        except:
            return []
    
    def delete_config(self, name: str) -> bool:
        """Удалить конфигурацию."""
        try:
            filepath = os.path.join(self.config_dir, f"{name}.json")
            if os.path.exists(filepath):
                os.remove(filepath)
            return True
        except:
            return False
