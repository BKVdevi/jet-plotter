"""
Jet Data Plotter v5.0
Модуль для отрисовки графиков (С ПОДДЕРЖКОЙ РАСПОЛОЖЕНИЯ ЛЕГЕНДЫ)
"""

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from typing import Dict, List
import numpy as np


class PlotRenderer:
    """Класс для отрисовки графиков с условной раскраской и настраиваемой легендой."""
    
    def __init__(self, plotter):
        self.plotter = plotter
    
    def create_plots(self, plot_configs: List[Dict], show_markers: bool = True, 
                    marker_color: str = 'red', marker_style: str = '--', 
                    marker_alpha: float = 0.7, figsize=(14, 10), 
                    title: str = "Графики", grid: bool = True):
        """Создать фигуру с графиками."""
        
        num_plots = len(plot_configs)
        if num_plots == 0:
            return None
        
        fig, axes = plt.subplots(num_plots, 1, figsize=figsize)
        
        if num_plots == 1:
            axes = [axes]
        
        fig.suptitle(title, fontsize=14, fontweight='bold')
        
        for idx, (ax, config) in enumerate(zip(axes, plot_configs)):
            self._plot_single(ax, config, show_markers, marker_color, marker_style, marker_alpha, grid)
        
        plt.tight_layout()
        return fig
    
    def _plot_single(self, ax, config: Dict, show_markers: bool, marker_color: str, 
                    marker_style: str, marker_alpha: float, grid: bool):
        """Отрисовать один график."""
        
        ax.set_title(config['title'], fontsize=12, fontweight='bold')
        
        left_fields = config.get('left_axis_fields', [])
        right_fields = config.get('right_axis_fields', [])
        fields_config = config.get('fields_config', {})
        legend_location = config.get('legend_location', 'upper left')
        
        # ЛЕВАЯ ОСЬ
        ax2 = None
        if left_fields:
            for field in left_fields:
                field_config = fields_config.get(field, {})
                color = field_config.get('color', 'blue')
                linestyle = field_config.get('linestyle', '-')
                linewidth = field_config.get('linewidth', 2)
                marker = field_config.get('marker', '')
                
                # Получаем значения поля из данных
                values = []
                for entry in self.plotter.data:
                    val = entry.get(field)
                    if val is not None:
                        try:
                            values.append(float(val))
                        except:
                            values.append(0)
                    else:
                        values.append(0)
                
                values = np.array(values)
                
                # Получаем временные метки
                timestamps = []
                for entry in self.plotter.data:
                    timestamps.append(mdates.date2num(entry['timestamp']))
                
                timestamps = np.array(timestamps)
                
                # Строим линию
                marker_obj = marker if marker else None
                ax.plot(timestamps, values, label=field, color=color, 
                       linestyle=linestyle, linewidth=linewidth, marker=marker_obj)
            
            # Подпись левой оси
            left_label = config.get('left_axis_label', 'Левая ось')
            ax.set_ylabel(left_label, fontsize=10, fontweight='bold', color='blue')
            ax.tick_params(axis='y', labelcolor='blue')
        
        # ПРАВАЯ ОСЬ
        if right_fields:
            ax2 = ax.twinx()
            for field in right_fields:
                field_config = fields_config.get(field, {})
                color = field_config.get('color', 'green')
                linestyle = field_config.get('linestyle', '-')
                linewidth = field_config.get('linewidth', 2)
                marker = field_config.get('marker', '')
                
                # Получаем значения поля из данных
                values = []
                for entry in self.plotter.data:
                    val = entry.get(field)
                    if val is not None:
                        try:
                            values.append(float(val))
                        except:
                            values.append(0)
                    else:
                        values.append(0)
                
                values = np.array(values)
                
                # Получаем временные метки
                timestamps = []
                for entry in self.plotter.data:
                    timestamps.append(mdates.date2num(entry['timestamp']))
                
                timestamps = np.array(timestamps)
                
                # Строим линию
                marker_obj = marker if marker else None
                ax2.plot(timestamps, values, label=field, color=color, 
                        linestyle=linestyle, linewidth=linewidth, marker=marker_obj)
            
            # Подпись правой оси
            right_label = config.get('right_axis_label', 'Правая ось')
            ax2.set_ylabel(right_label, fontsize=10, fontweight='bold', color='green')
            ax2.tick_params(axis='y', labelcolor='green')
        
        # МАРКЕРЫ СОБЫТИЙ
        if show_markers and self.plotter.markers:
            for marker_time in self.plotter.markers:
                marker_num = mdates.date2num(marker_time)
                ax.axvline(x=marker_num, color=marker_color, linestyle=marker_style, 
                          alpha=marker_alpha, linewidth=1)
        
        # УСЛОВНАЯ РАСКРАСКА
        conditions = config.get('conditions', [])
        self._add_conditional_shading(ax, conditions)
        
        # ФОРМАТИРОВАНИЕ
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        ax.grid(grid)
        
        # ЛЕГЕНДА с настраиваемым расположением
        lines1, labels1 = ax.get_legend_handles_labels()
        if ax2:
            lines2, labels2 = ax2.get_legend_handles_labels()
            ax.legend(lines1 + lines2, labels1 + labels2, loc=legend_location, fontsize=9)
        else:
            if lines1:
                ax.legend(loc=legend_location, fontsize=9)
    
    def _add_conditional_shading(self, ax, conditions: List[Dict]):
        """Добавить условную раскраску."""
        if not conditions or not self.plotter.data:
            return
        
        # Получаем временные метки
        timestamps = []
        for entry in self.plotter.data:
            timestamps.append(mdates.date2num(entry['timestamp']))
        timestamps = np.array(timestamps)
        
        for condition in conditions:
            mask = self._evaluate_condition(condition)
            
            if mask is None or not np.any(mask):
                continue
            
            regions = self._find_regions(mask)
            
            fill_color = condition.get('fill_color', 'blue')
            fill_alpha = condition.get('fill_alpha', 0.2)
            fill_type = condition.get('fill_type', 'solid')
            hatch = condition.get('hatch', '///')
            
            for start_idx, end_idx in regions:
                start_time = timestamps[start_idx]
                end_time = timestamps[end_idx]
                
                if fill_type == 'hatch':
                    ax.axvspan(start_time, end_time, alpha=fill_alpha, color=fill_color, hatch=hatch)
                else:
                    ax.axvspan(start_time, end_time, alpha=fill_alpha, color=fill_color)
    
    def _evaluate_condition(self, condition: Dict):
        """Вычислить маску для условия."""
        sub_conditions = condition.get('sub_conditions', [])
        logic = condition.get('logic', 'AND')
        
        if not sub_conditions or not self.plotter.data:
            return None
        
        masks = []
        for sub_cond in sub_conditions:
            field = sub_cond.get('field')
            operator = sub_cond.get('operator')
            value = sub_cond.get('value')
            
            # Получаем значения поля
            values = []
            for entry in self.plotter.data:
                val = entry.get(field)
                if val is not None:
                    try:
                        values.append(float(val))
                    except:
                        values.append(0)
                else:
                    values.append(0)
            
            values = np.array(values)
            
            if operator == '>':
                mask = values > value
            elif operator == '<':
                mask = values < value
            elif operator == '>=':
                mask = values >= value
            elif operator == '<=':
                mask = values <= value
            elif operator == '==':
                mask = np.isclose(values, value)
            elif operator == '!=':
                mask = ~np.isclose(values, value)
            else:
                continue
            
            masks.append(mask)
        
        if not masks:
            return None
        
        if logic == 'AND':
            return np.all(masks, axis=0)
        else:  # OR
            return np.any(masks, axis=0)
    
    def _find_regions(self, mask):
        """Найти непрерывные регионы где маска True."""
        regions = []
        in_region = False
        start_idx = 0
        
        for i, val in enumerate(mask):
            if val and not in_region:
                start_idx = i
                in_region = True
            elif not val and in_region:
                regions.append((start_idx, i - 1))
                in_region = False
        
        if in_region:
            regions.append((start_idx, len(mask) - 1))
        
        return regions
