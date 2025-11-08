"""
Jet Data Plotter v5.0
Модуль для чтения и обработки данных телеметрии
"""

import json
from datetime import datetime
from typing import List, Dict, Set, Tuple, Optional


class JetDataPlotter:
    """Класс для чтения и обработки данных телеметрии двигателя."""
    
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.data = []
        self.markers = []
        self.available_fields = set()
        self.all_data = []
    
    def load_data(self) -> None:
        """Загрузка данных из файла."""
        with open(self.filepath, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                    
                try:
                    entry = json.loads(line)
                    
                    if entry.get('type') == 'MARK':
                        self.markers.append({
                            'timestamp': datetime.fromisoformat(entry['timestamp'].replace('Z', '+00:00')),
                            'comment': entry.get('comment', ''),
                            'elapsed': entry.get('elapsed', '')
                        })
                    else:
                        entry['timestamp'] = datetime.fromisoformat(entry['timestamp'].replace('Z', '+00:00'))
                        self.all_data.append(entry)
                        self.data.append(entry)
                        
                        for key in entry.keys():
                            if key not in ['timestamp', 'systime', 'elapsed']:
                                self.available_fields.add(key)
                                
                except json.JSONDecodeError:
                    continue
    
    def get_available_fields(self) -> List[str]:
        """Возвращает список доступных полей для построения графиков."""
        return sorted(self.available_fields)
    
    def get_time_range(self) -> Tuple[Optional[datetime], Optional[datetime]]:
        """Получить диапазон времени в данных."""
        if not self.all_data:
            return None, None
        return self.all_data[0]['timestamp'], self.all_data[-1]['timestamp']
    
    def filter_by_time_range(self, start_time: datetime, end_time: datetime) -> None:
        """Фильтровать данные по временному диапазону."""
        self.data = [entry for entry in self.all_data 
                    if start_time <= entry['timestamp'] <= end_time]
    
    def reset_filter(self) -> None:
        """Сбросить фильтр и показать все данные."""
        self.data = self.all_data.copy()
    
    def _get_fields_set(self, data: List[Dict]) -> Set[str]:
        """Получить набор доступных полей в данных."""
        fields = set()
        for entry in data:
            for key in entry.keys():
                if key not in ['timestamp', 'systime', 'elapsed']:
                    fields.add(key)
        return fields
    
    def _evaluate_condition(self, values: List, operator: str, threshold: float) -> List[bool]:
        """Вычислить условие для списка значений."""
        result = []
        for v in values:
            if v is None:
                result.append(False)
            else:
                try:
                    v = float(v)
                    if operator == '>':
                        result.append(v > threshold)
                    elif operator == '<':
                        result.append(v < threshold)
                    elif operator == '>=':
                        result.append(v >= threshold)
                    elif operator == '<=':
                        result.append(v <= threshold)
                    elif operator == '==':
                        result.append(v == threshold)
                    elif operator == '!=':
                        result.append(v != threshold)
                    else:
                        result.append(False)
                except (ValueError, TypeError):
                    result.append(False)
        return result
    
    def _find_regions(self, mask: List[bool], timestamps: List[datetime]) -> List[Tuple]:
        """Найти диапазоны времени, где маска истинна."""
        regions = []
        start_idx = None
        
        for i, is_true in enumerate(mask):
            if is_true and start_idx is None:
                start_idx = i
            elif not is_true and start_idx is not None:
                regions.append((timestamps[start_idx], timestamps[i - 1]))
                start_idx = None
        
        if start_idx is not None:
            regions.append((timestamps[start_idx], timestamps[-1]))
        
        return regions
    
    def _evaluate_condition_group(self, cond: Dict, data: List[Dict]) -> List[bool]:
        """Вычислить группу условий с логическими операторами."""
        conditions = cond.get('sub_conditions', [])
        logic = cond.get('logic', 'AND')
        
        if not conditions:
            return [False] * len(data)
        
        all_masks = []
        for sub_cond in conditions:
            field = sub_cond.get('field')
            operator = sub_cond.get('operator', '>')
            value = sub_cond.get('value', 0)
            
            if field not in self._get_fields_set(data):
                all_masks.append([False] * len(data))
                continue
            
            field_values = [entry.get(field, None) for entry in data]
            mask = self._evaluate_condition(field_values, operator, value)
            all_masks.append(mask)
        
        if not all_masks:
            return [False] * len(data)
        
        if logic == 'AND':
            result = [all(mask[i] for mask in all_masks) for i in range(len(data))]
        else:
            result = [any(mask[i] for mask in all_masks) for i in range(len(data))]
        
        return result
