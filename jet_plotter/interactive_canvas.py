"""
Jet Data Plotter v5.0
Модуль интерактивности графика
"""

import tkinter as tk
from tkinter import messagebox, ttk
import matplotlib.dates as mdates
from typing import Optional, List, Dict
from data_plotter import JetDataPlotter


class InteractiveCanvas:
    """Класс для управления интерактивностью графика."""
    
    def __init__(self, figure, canvas, plotter: JetDataPlotter, parent_window):
        self.figure = figure
        self.canvas = canvas
        self.plotter = plotter
        self.axes_list = figure.get_axes()
        self.parent_window = parent_window
        
        self.pressed = False
        self.xpress_data = {}
        self.ypress_data = {}
        
        # Сохраняем исходные границы для КАЖДОЙ оси независимо
        self.original_limits = []
        for ax in self.axes_list:
            self.original_limits.append({
                'xlim': ax.get_xlim(),
                'ylim': ax.get_ylim()
            })
        
        self.zoom_history = []
        for ax in self.axes_list:
            self.zoom_history.append([{
                'xlim': ax.get_xlim(),
                'ylim': ax.get_ylim()
            }])
        
        self.hover_annotations = {}
        self.pinned_annotations = {}
        
        self._connect_events()
    
    def _connect_events(self):
        """Подключить события мыши и клавиатуры."""
        self.canvas.mpl_connect('button_press_event', self.on_button_press)
        self.canvas.mpl_connect('button_release_event', self.on_button_release)
        self.canvas.mpl_connect('motion_notify_event', self.on_motion)
        self.canvas.mpl_connect('scroll_event', self.on_scroll)
        self.canvas.mpl_connect('key_press_event', self.on_key_press)
    
    def on_button_press(self, event):
        """Обработка нажатия кнопки мыши."""
        if event.inaxes is None:
            return
        
        if event.button == 1:  # ЛКМ - панорама
            self.pressed = True
            ax_id = id(event.inaxes)
            self.xpress_data[ax_id] = (event.xdata, event.inaxes.get_xlim())
            self.ypress_data[ax_id] = (event.ydata, event.inaxes.get_ylim())
        
        elif event.button == 3:  # ПКМ - добавить аннотацию
            if event.inaxes and event.xdata is not None and event.ydata is not None:
                self.add_pinned_annotation(event.inaxes, event.xdata, event.ydata)
    
    def on_button_release(self, event):
        """Отпускание кнопки мыши."""
        self.pressed = False
        self.xpress_data.clear()
        self.ypress_data.clear()
    
    def on_motion(self, event):
        """Движение мыши - панорама и подсказки."""
        if event.inaxes is None:
            self._clear_hover_annotations()
            return
        
        if self.pressed:
            if event.xdata is None or event.ydata is None:
                return
            
            ax_id = id(event.inaxes)
            if ax_id not in self.xpress_data or ax_id not in self.ypress_data:
                return
            
            xpress_val, cur_xlim = self.xpress_data[ax_id]
            ypress_val, cur_ylim = self.ypress_data[ax_id]
            
            dx = event.xdata - xpress_val
            dy = event.ydata - ypress_val
            
            new_xlim = [cur_xlim[0] - dx, cur_xlim[1] - dx]
            new_ylim = [cur_ylim[0] - dy, cur_ylim[1] - dy]
            
            # Применяем ко всем осям
            for ax in self.axes_list:
                ax.set_xlim(new_xlim)
                ax.set_ylim(new_ylim)
            
            self.canvas.draw_idle()
        else:
            self._show_hover_values(event)
    
    def _show_hover_values(self, event):
        """Показать значения всех линий при наведении."""
        ax = event.inaxes
        if not ax or event.xdata is None:
            self._clear_hover_annotations()
            return
        
        x_pos = event.xdata
        lines = ax.get_lines()
        info_text = f"Время: {self._format_time(x_pos)}\n"
        
        nearest_idx = self._find_nearest_time_index(x_pos)
        if nearest_idx is not None and nearest_idx < len(self.plotter.data):
            for line in lines:
                xdata = line.get_xdata()
                ydata = line.get_ydata()
                
                if len(xdata) > nearest_idx:
                    label = line.get_label()
                    y_val = ydata[nearest_idx]
                    
                    if not label.startswith('_'):
                        try:
                            info_text += f"{label}: {y_val:.3f}\n"
                        except:
                            pass
        
        self._clear_hover_annotations()
        
        if info_text.count('\n') > 1:
            annotation = ax.annotate(info_text,
                                    xy=(x_pos, event.ydata),
                                    xytext=(10, 10),
                                    textcoords='offset points',
                                    bbox=dict(boxstyle='round,pad=0.5',
                                             facecolor='lightyellow',
                                             alpha=0.9,
                                             edgecolor='gray'),
                                    fontsize=8)
            
            ax_id = id(ax)
            self.hover_annotations[ax_id] = annotation
            self.canvas.draw_idle()
    
    def add_pinned_annotation(self, ax, x, y):
        """Добавить закреплённую аннотацию."""
        from dialogs import AnnotationDialog
        
        dialog = AnnotationDialog(self.parent_window, self.plotter, x, y)
        self.parent_window.wait_window(dialog.dialog)
        
        if dialog.result:
            result = dialog.result
            display_text = result['text']
            
            position_map = {
                'top_left': (-50, 50),
                'top_right': (10, 50),
                'bottom_left': (-50, -50),
                'bottom_right': (10, -50),
                'upper_center': (0, 50),
                'lower_center': (0, -50)
            }
            
            xytext = position_map.get(result['position'], (10, 10))
            
            annotation = ax.annotate(display_text,
                                    xy=(x, y),
                                    xytext=xytext,
                                    textcoords='offset points',
                                    bbox=dict(boxstyle='round,pad=0.8',
                                             facecolor=result['color'],
                                             alpha=0.95,
                                             edgecolor='black',
                                             linewidth=1.5),
                                    fontsize=9,
                                    weight='bold',
                                    arrowprops=dict(arrowstyle='->', 
                                                  color='black',
                                                  lw=1.5))
            
            ann_id = len(self.pinned_annotations)
            self.pinned_annotations[ann_id] = {
                'annotation': annotation,
                'ax': ax,
                'x': x,
                'y': y,
                'text': display_text,
                'color': result['color'],
                'position': result['position']
            }
            
            self.canvas.draw_idle()
    
    def _format_time(self, timestamp_val):
        """Форматировать временное значение."""
        try:
            if isinstance(timestamp_val, (int, float)):
                dt = mdates.num2date(timestamp_val)
                return dt.strftime('%H:%M:%S')
        except:
            pass
        return str(timestamp_val)
    
    def _find_nearest_time_index(self, x_pos) -> Optional[int]:
        """Найти индекс ближайшей точки по времени."""
        if not self.plotter.data:
            return None
        
        timestamps = [entry['timestamp'] for entry in self.plotter.data]
        
        try:
            dt = mdates.num2date(x_pos)
            
            min_diff = float('inf')
            nearest_idx = None
            
            for i, ts in enumerate(timestamps):
                diff = abs((dt - ts).total_seconds())
                if diff < min_diff:
                    min_diff = diff
                    nearest_idx = i
            
            return nearest_idx
        except:
            return None
    
    def _clear_hover_annotations(self):
        """Очистить подсказки при наведении."""
        for annotation in self.hover_annotations.values():
            try:
                annotation.remove()
            except:
                pass
        self.hover_annotations.clear()
    
    def on_scroll(self, event):
        """Прокрутка мыши для зума."""
        if event.inaxes is None:
            return
        
        ax_idx = self.axes_list.index(event.inaxes) if event.inaxes in self.axes_list else 0
        ax = event.inaxes
        cur_xlim = ax.get_xlim()
        cur_ylim = ax.get_ylim()
        
        xdata = event.xdata
        ydata = event.ydata
        
        if event.button == 'up':
            scale_factor = 0.7
        elif event.button == 'down':
            scale_factor = 1.3
        else:
            return
        
        new_width = (cur_xlim[1] - cur_xlim[0]) * scale_factor
        new_height = (cur_ylim[1] - cur_ylim[0]) * scale_factor
        
        relx = (cur_xlim[1] - xdata) / (cur_xlim[1] - cur_xlim[0])
        rely = (cur_ylim[1] - ydata) / (cur_ylim[1] - cur_ylim[0])
        
        new_xlim = [xdata - new_width * (1 - relx), xdata + new_width * relx]
        new_ylim = [ydata - new_height * (1 - rely), ydata + new_height * rely]
        
        # Применяем ко всем осям X, но НЕЗАВИСИМО по Y
        for a_idx, a in enumerate(self.axes_list):
            a.set_xlim(new_xlim)
            if a_idx == ax_idx:
                a.set_ylim(new_ylim)
        
        # Добавляем в историю для каждой оси
        for a_idx in range(len(self.axes_list)):
            limits = {
                'xlim': (new_xlim[0], new_xlim[1]),
                'ylim': self.axes_list[a_idx].get_ylim() if a_idx != ax_idx else (new_ylim[0], new_ylim[1])
            }
            self.zoom_history[a_idx].append(limits)
        
        self.canvas.draw_idle()
    
    def on_key_press(self, event):
        """Обработка нажатий клавиш."""
        if event.key == 'z':
            self.zoom_back()
        elif event.key == 'r':
            self.reset_zoom()
        elif event.key == 'delete':
            self.delete_selected_annotation()
        elif event.key == 'h':
            self.show_help()
    
    def delete_selected_annotation(self):
        """Удалить последнюю аннотацию."""
        if self.pinned_annotations:
            ann_id = max(self.pinned_annotations.keys())
            ann_data = self.pinned_annotations.pop(ann_id)
            try:
                ann_data['annotation'].remove()
                self.canvas.draw_idle()
                messagebox.showinfo("Успех", "Аннотация удалена")
            except:
                pass
    
    def zoom_back(self):
        """Вернуться к предыдущему зуму."""
        for ax_idx, ax in enumerate(self.axes_list):
            if len(self.zoom_history[ax_idx]) > 1:
                self.zoom_history[ax_idx].pop()
                prev = self.zoom_history[ax_idx][-1]
                ax.set_xlim(prev['xlim'])
                ax.set_ylim(prev['ylim'])
        
        self.canvas.draw_idle()
    
    def reset_zoom(self):
        """Сброс зума - восстанавливает оригинальные пределы для каждой оси."""
        for ax_idx, ax in enumerate(self.axes_list):
            original = self.original_limits[ax_idx]
            ax.set_xlim(original['xlim'])
            ax.set_ylim(original['ylim'])
            
            # Сбрасываем историю
            self.zoom_history[ax_idx] = [{'xlim': original['xlim'], 'ylim': original['ylim']}]
        
        self.canvas.draw_idle()
    
    def show_help(self):
        """Показать справку."""
        help_text = """УПРАВЛЕНИЕ ГРАФИКОМ:

НАВЕДЕНИЕ: видите значения всех параметров

ЗУМИРОВАНИЕ:
  • Скрутка вверх - приблизить
  • Скрутка вниз - отдалить

ПАНОРАМА:
  • ЛКМ + движение - перетащить

АННОТАЦИИ:
  • ПКМ - добавить заметку или параметры
  • Delete - удалить последнюю

ГОРЯЧИЕ КЛАВИШИ:
  • Z - Назад (undo)
  • R - Сброс (оригинальные масштабы)
  • Delete - Удалить аннотацию
  • H - Справка"""
        messagebox.showinfo("Справка", help_text)
