"""
Jet Data Plotter v5.0
Модуль диалоговых окон (ПОЛНАЯ ВЕРСИЯ со всеми классами)
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import List, Dict, Optional
from data_plotter import JetDataPlotter


class EditPlotDialog:
    """Диалог для редактирования графика с подписями осей и позицией легенды."""
    
    def __init__(self, parent, plot_config: Dict, plot_idx: int, plotter: JetDataPlotter, callback):
        self.plot_config = plot_config
        self.plot_idx = plot_idx
        self.plotter = plotter
        self.callback = callback
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f"Редактировать: {plot_config['title']}")
        self.dialog.geometry("1000x950")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.field_configs = {}
        self.left_fields = set()
        self.right_fields = set()
        self.current_editing_field = None
        self.create_widgets()
    
    def create_widgets(self):
        """Создание элементов диалога."""
        
        # Название
        ttk.Label(self.dialog, text="Название графика:").pack(anchor=tk.W, padx=10, pady=(10, 0))
        self.title_var = tk.StringVar(value=self.plot_config['title'])
        ttk.Entry(self.dialog, textvariable=self.title_var).pack(anchor=tk.W, padx=10, fill=tk.X, pady=(0, 5))
        
        # Подписи осей и расположение легенды
        settings_frame = ttk.LabelFrame(self.dialog, text="ПАРАМЕТРЫ ОТОБРАЖЕНИЯ", padding=10)
        settings_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Подписи осей
        ttk.Label(settings_frame, text="Подпись левой оси (Y):").pack(anchor=tk.W)
        self.left_label_var = tk.StringVar(value=self.plot_config.get('left_axis_label', 'Левая ось'))
        ttk.Entry(settings_frame, textvariable=self.left_label_var).pack(anchor=tk.W, fill=tk.X, pady=(0, 10))
        
        ttk.Label(settings_frame, text="Подпись правой оси (Y2):").pack(anchor=tk.W)
        self.right_label_var = tk.StringVar(value=self.plot_config.get('right_axis_label', 'Правая ось'))
        ttk.Entry(settings_frame, textvariable=self.right_label_var).pack(anchor=tk.W, fill=tk.X, pady=(0, 10))
        
        # Расположение легенды
        ttk.Label(settings_frame, text="Расположение легенды (аннотация):").pack(anchor=tk.W)
        self.legend_loc_var = tk.StringVar(value=self.plot_config.get('legend_location', 'upper left'))
        legend_combo = ttk.Combobox(settings_frame, textvariable=self.legend_loc_var,
                    values=['upper left', 'upper right', 'lower left', 'lower right', 
                           'upper center', 'lower center', 'center left', 'center right', 'center'],
                    state='readonly', width=30)
        legend_combo.pack(anchor=tk.W, fill=tk.X, pady=(0, 5))
        
        ttk.Label(settings_frame, text="Описание позиций:", font=('TkDefaultFont', 8, 'italic')).pack(anchor=tk.W)
        ttk.Label(settings_frame, text="upper left/right - верхний левый/правый угол", font=('TkDefaultFont', 8)).pack(anchor=tk.W)
        ttk.Label(settings_frame, text="lower left/right - нижний левый/правый угол", font=('TkDefaultFont', 8)).pack(anchor=tk.W)
        ttk.Label(settings_frame, text="upper/lower center - верхний/нижний центр", font=('TkDefaultFont', 8)).pack(anchor=tk.W)
        ttk.Label(settings_frame, text="center left/right - центр слева/справа", font=('TkDefaultFont', 8)).pack(anchor=tk.W)
        
        # Основной фрейм с тремя колонками
        main_frame = ttk.Frame(self.dialog)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # ЛЕВАЯ КОЛОНКА - СПИСОК ВСЕХ ПАРАМЕТРОВ
        list_frame = ttk.LabelFrame(main_frame, text="ДОСТУПНЫЕ ПАРАМЕТРЫ", padding=10)
        list_frame.pack(fill=tk.BOTH, expand=True, side=tk.LEFT, padx=(0, 5))
        
        ttk.Label(list_frame, text="Нажимайте для выбора→", font=('TkDefaultFont', 9)).pack(anchor=tk.W)
        
        self.all_listbox = tk.Listbox(list_frame, selectmode=tk.SINGLE, height=18)
        self.all_listbox.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
        
        all_scroll = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.all_listbox.yview)
        all_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.all_listbox.config(yscrollcommand=all_scroll.set)
        self.all_listbox.bind('<<ListboxSelect>>', self.on_field_select)
        
        for field in self.plotter.get_available_fields():
            self.all_listbox.insert(tk.END, field)
        
        # ЦЕНТРАЛЬНАЯ КОЛОНКА - ВЫБРАННЫЕ ПАРАМЕТРЫ
        selected_frame = ttk.Frame(main_frame)
        selected_frame.pack(fill=tk.BOTH, expand=True, side=tk.LEFT, padx=(5, 5))
        
        # ЛЕВАЯ ОСЬ
        left_frame = ttk.LabelFrame(selected_frame, text="📊 ЛЕВАЯ ОСЬ (Y)", padding=10)
        left_frame.pack(fill=tk.BOTH, expand=True, side=tk.TOP, pady=(0, 5))
        
        ttk.Label(left_frame, text="(Синяя линия)", foreground='blue', font=('TkDefaultFont', 9)).pack(anchor=tk.W)
        
        self.left_listbox = tk.Listbox(left_frame, height=8, selectmode=tk.SINGLE)
        self.left_listbox.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
        
        left_scroll = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=self.left_listbox.yview)
        left_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.left_listbox.config(yscrollcommand=left_scroll.set)
        self.left_listbox.bind('<<ListboxSelect>>', self.on_left_select)
        
        # Кнопки для левой оси
        left_btn_frame = ttk.Frame(left_frame)
        left_btn_frame.pack(fill=tk.X, pady=(5, 0))
        ttk.Button(left_btn_frame, text="← Удалить", command=self.remove_left).pack(side=tk.LEFT, padx=2)
        ttk.Button(left_btn_frame, text="▲ ▼", command=self.move_left_up).pack(side=tk.LEFT, padx=2)
        
        # ПРАВАЯ ОСЬ
        right_frame = ttk.LabelFrame(selected_frame, text="📊 ПРАВАЯ ОСЬ (Y2)", padding=10)
        right_frame.pack(fill=tk.BOTH, expand=True, side=tk.BOTTOM, pady=(5, 0))
        
        ttk.Label(right_frame, text="(Зелёная линия)", foreground='green', font=('TkDefaultFont', 9)).pack(anchor=tk.W)
        
        self.right_listbox = tk.Listbox(right_frame, height=8, selectmode=tk.SINGLE)
        self.right_listbox.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
        
        right_scroll = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=self.right_listbox.yview)
        right_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.right_listbox.config(yscrollcommand=right_scroll.set)
        self.right_listbox.bind('<<ListboxSelect>>', self.on_right_select)
        
        # Кнопки для правой оси
        right_btn_frame = ttk.Frame(right_frame)
        right_btn_frame.pack(fill=tk.X, pady=(5, 0))
        ttk.Button(right_btn_frame, text="Удалить →", command=self.remove_right).pack(side=tk.LEFT, padx=2)
        ttk.Button(right_btn_frame, text="▲ ▼", command=self.move_right_up).pack(side=tk.LEFT, padx=2)
        
        # ПРАВАЯ КОЛОНКА - КНОПКИ И РЕДАКТИРОВАНИЕ СТИЛЯ
        right_col_frame = ttk.Frame(main_frame)
        right_col_frame.pack(fill=tk.BOTH, expand=True, side=tk.RIGHT, padx=(5, 0))
        
        # Кнопки добавления
        actions_frame = ttk.LabelFrame(right_col_frame, text="ДЕЙСТВИЯ", padding=10)
        actions_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(actions_frame, text="➕ На левую ось", width=20, command=self.add_to_left).pack(fill=tk.X, pady=3)
        ttk.Button(actions_frame, text="➕ На правую ось", width=20, command=self.add_to_right).pack(fill=tk.X, pady=3)
        
        # Редактирование стиля
        style_frame = ttk.LabelFrame(right_col_frame, text="РЕДАКТИРОВАНИЕ СТИЛЯ", padding=10)
        style_frame.pack(fill=tk.BOTH, expand=True)
        
        # Текущий параметр
        ttk.Label(style_frame, text="Текущий параметр:").pack(anchor=tk.W)
        self.current_field_var = tk.StringVar(value="❌ Не выбран")
        current_label = ttk.Label(style_frame, textvariable=self.current_field_var, 
                 font=('TkDefaultFont', 10, 'bold'), foreground='red')
        current_label.pack(anchor=tk.W, pady=(0, 15))
        
        # Цвет линии
        ttk.Label(style_frame, text="Цвет линии:").pack(anchor=tk.W)
        self.color_var = tk.StringVar(value="blue")
        self.color_combo = ttk.Combobox(style_frame, textvariable=self.color_var,
                    values=['blue', 'red', 'green', 'orange', 'purple', 'cyan', 'magenta', 'brown', 'pink', 'gray', 'black'],
                    state='readonly', width=20)
        self.color_combo.pack(anchor=tk.W, fill=tk.X, pady=(0, 10))
        
        # Стиль линии
        ttk.Label(style_frame, text="Стиль линии:").pack(anchor=tk.W)
        self.linestyle_var = tk.StringVar(value="-")
        self.linestyle_combo = ttk.Combobox(style_frame, textvariable=self.linestyle_var,
                    values=['-', '--', '-.', ':', 'None'],
                    state='readonly', width=20)
        self.linestyle_combo.pack(anchor=tk.W, fill=tk.X, pady=(0, 10))
        
        # Толщина линии
        ttk.Label(style_frame, text="Толщина линии:").pack(anchor=tk.W)
        self.linewidth_var = tk.IntVar(value=2)
        ttk.Spinbox(style_frame, from_=1, to=5, textvariable=self.linewidth_var, width=20).pack(anchor=tk.W, fill=tk.X, pady=(0, 10))
        
        # Маркер
        ttk.Label(style_frame, text="Маркер:").pack(anchor=tk.W)
        self.marker_var = tk.StringVar(value="")
        self.marker_combo = ttk.Combobox(style_frame, textvariable=self.marker_var,
                    values=['', 'o', 's', '^', 'v', '<', '>', 'd', '*', '+', 'x', 'X', 'p'],
                    state='readonly', width=20)
        self.marker_combo.pack(anchor=tk.W, fill=tk.X, pady=(0, 15))
        
        # Кнопка применения стиля
        ttk.Button(style_frame, text="💾 ПРИМЕНИТЬ СТИЛЬ", command=self.apply_style).pack(fill=tk.X, pady=5)
        ttk.Button(style_frame, text="🔄 СБРОСИТЬ", command=self.reset_style).pack(fill=tk.X)
        
        # Загружаем текущие параметры
        self._load_current_axes()
        
        # КНОПКИ ДИАЛОГА
        button_frame = ttk.Frame(self.dialog)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(button_frame, text="✅ СОХРАНИТЬ", command=self.save_click).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="❌ ОТМЕНА", command=self.dialog.destroy).pack(side=tk.LEFT, padx=5)
        
        # Инициализируем хранилище конфигураций
        self._init_field_configs()
    
    def _load_current_axes(self):
        """Загрузить текущие параметры осей."""
        left_fields = self.plot_config.get('left_axis_fields', [])
        right_fields = self.plot_config.get('right_axis_fields', [])
        
        self.left_fields = set(left_fields)
        self.right_fields = set(right_fields)
        
        for field in left_fields:
            self.left_listbox.insert(tk.END, f"🔵 {field}")
        
        for field in right_fields:
            self.right_listbox.insert(tk.END, f"🟢 {field}")
    
    def _init_field_configs(self):
        """Инициализировать хранилище конфигураций полей."""
        fields_config = self.plot_config.get('fields_config', {})
        for field in self.plotter.get_available_fields():
            if field in fields_config:
                self.field_configs[field] = fields_config[field].copy()
            else:
                if field in self.left_fields:
                    color = 'blue'
                elif field in self.right_fields:
                    color = 'green'
                else:
                    color = 'blue'
                
                self.field_configs[field] = {
                    'color': color,
                    'linestyle': '-',
                    'linewidth': 2,
                    'marker': ''
                }
    
    def add_to_left(self):
        """Добавить выбранный параметр на левую ось."""
        selection = self.all_listbox.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите параметр из списка")
            return
        
        field = self.all_listbox.get(selection[0])
        
        if field in self.left_fields:
            messagebox.showinfo("Информация", f"'{field}' уже на левой оси")
            return
        
        if field in self.right_fields:
            self.right_fields.remove(field)
            self._update_right_listbox()
        
        self.left_fields.add(field)
        self._update_left_listbox()
        
        if field not in self.field_configs:
            self.field_configs[field] = {
                'color': 'blue',
                'linestyle': '-',
                'linewidth': 2,
                'marker': ''
            }
        else:
            self.field_configs[field]['color'] = 'blue'
    
    def add_to_right(self):
        """Добавить выбранный параметр на правую ось."""
        selection = self.all_listbox.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите параметр из списка")
            return
        
        field = self.all_listbox.get(selection[0])
        
        if field in self.right_fields:
            messagebox.showinfo("Информация", f"'{field}' уже на правой оси")
            return
        
        if field in self.left_fields:
            self.left_fields.remove(field)
            self._update_left_listbox()
        
        self.right_fields.add(field)
        self._update_right_listbox()
        
        if field not in self.field_configs:
            self.field_configs[field] = {
                'color': 'green',
                'linestyle': '-',
                'linewidth': 2,
                'marker': ''
            }
        else:
            self.field_configs[field]['color'] = 'green'
    
    def remove_left(self):
        """Удалить выбранный параметр с левой оси."""
        selection = self.left_listbox.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите параметр")
            return
        
        idx = selection[0]
        item = self.left_listbox.get(idx)
        field = item.replace("🔵 ", "")
        
        self.left_fields.discard(field)
        self._update_left_listbox()
        self.current_editing_field = None
        self.current_field_var.set("❌ Не выбран")
    
    def remove_right(self):
        """Удалить выбранный параметр с правой оси."""
        selection = self.right_listbox.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите параметр")
            return
        
        idx = selection[0]
        item = self.right_listbox.get(idx)
        field = item.replace("🟢 ", "")
        
        self.right_fields.discard(field)
        self._update_right_listbox()
        self.current_editing_field = None
        self.current_field_var.set("❌ Не выбран")
    
    def move_left_up(self):
        """Переместить параметр вверх/вниз на левой оси."""
        selection = self.left_listbox.curselection()
        if not selection:
            return
        
        idx = selection[0]
        items = list(self.left_listbox.get(0, tk.END))
        if len(items) <= 1:
            return
        
        items[idx], items[(idx + 1) % len(items)] = items[(idx + 1) % len(items)], items[idx]
        
        self.left_listbox.delete(0, tk.END)
        for item in items:
            self.left_listbox.insert(tk.END, item)
    
    def move_right_up(self):
        """Переместить параметр вверх/вниз на правой оси."""
        selection = self.right_listbox.curselection()
        if not selection:
            return
        
        idx = selection[0]
        items = list(self.right_listbox.get(0, tk.END))
        if len(items) <= 1:
            return
        
        items[idx], items[(idx + 1) % len(items)] = items[(idx + 1) % len(items)], items[idx]
        
        self.right_listbox.delete(0, tk.END)
        for item in items:
            self.right_listbox.insert(tk.END, item)
    
    def _update_left_listbox(self):
        """Обновить отображение левой оси."""
        self.left_listbox.delete(0, tk.END)
        for field in sorted(self.left_fields):
            self.left_listbox.insert(tk.END, f"🔵 {field}")
    
    def _update_right_listbox(self):
        """Обновить отображение правой оси."""
        self.right_listbox.delete(0, tk.END)
        for field in sorted(self.right_fields):
            self.right_listbox.insert(tk.END, f"🟢 {field}")
    
    def on_left_select(self, event):
        """Выбор параметра из левой оси."""
        selection = self.left_listbox.curselection()
        if selection:
            item = self.left_listbox.get(selection[0])
            field = item.replace("🔵 ", "")
            self.update_style_controls(field, "левая")
    
    def on_right_select(self, event):
        """Выбор параметра из правой оси."""
        selection = self.right_listbox.curselection()
        if selection:
            item = self.right_listbox.get(selection[0])
            field = item.replace("🟢 ", "")
            self.update_style_controls(field, "правая")
    
    def on_field_select(self, event):
        """Выбор из основного списка."""
        selection = self.all_listbox.curselection()
        if selection:
            field = self.all_listbox.get(selection[0])
            axis = "левая" if field in self.left_fields else "правая" if field in self.right_fields else "не выбрана"
            self.update_style_controls(field, axis)
    
    def update_style_controls(self, field: str, axis: str):
        """Обновить элементы управления стилем для выбранного поля."""
        self.current_editing_field = field
        
        if axis == "левая":
            indicator = "🔵"
        elif axis == "правая":
            indicator = "🟢"
        else:
            indicator = "⚠️"
        
        self.current_field_var.set(f"{indicator} {field} ({axis})")
        
        if field in self.field_configs:
            config = self.field_configs[field]
            self.color_var.set(config.get('color', 'blue'))
            self.linestyle_var.set(config.get('linestyle', '-'))
            self.linewidth_var.set(config.get('linewidth', 2))
            self.marker_var.set(config.get('marker', ''))
    
    def apply_style(self):
        """ПРИМЕНИТЬ И СОХРАНИТЬ стиль для выбранного параметра."""
        if not self.current_editing_field:
            messagebox.showwarning("Предупреждение", "Выберите параметр для редактирования")
            return
        
        field = self.current_editing_field
        
        self.field_configs[field] = {
            'color': self.color_var.get(),
            'linestyle': self.linestyle_var.get(),
            'linewidth': self.linewidth_var.get(),
            'marker': self.marker_var.get()
        }
        
        messagebox.showinfo("✅ Успех", f"Стиль для '{field}' применён и сохранён!")
    
    def reset_style(self):
        """Сбросить стиль для выбранного параметра."""
        if not self.current_editing_field:
            messagebox.showwarning("Предупреждение", "Выберите параметр")
            return
        
        field = self.current_editing_field
        
        if field in self.left_fields:
            default_color = 'blue'
        elif field in self.right_fields:
            default_color = 'green'
        else:
            default_color = 'blue'
        
        self.field_configs[field] = {
            'color': default_color,
            'linestyle': '-',
            'linewidth': 2,
            'marker': ''
        }
        
        self.update_style_controls(field, "левая" if field in self.left_fields else "правая")
        messagebox.showinfo("🔄 Сброс", f"Стиль для '{field}' сброшен!")
    
    def save_click(self):
        """Сохранить все изменения и закрыть диалог."""
        if not self.left_fields and not self.right_fields:
            messagebox.showwarning("Предупреждение", "Выберите хотя бы один параметр")
            return
        
        self.plot_config['title'] = self.title_var.get()
        self.plot_config['left_axis_fields'] = list(self.left_fields)
        self.plot_config['right_axis_fields'] = list(self.right_fields)
        self.plot_config['fields'] = list(self.left_fields) + list(self.right_fields)
        self.plot_config['fields_config'] = self.field_configs.copy()
        self.plot_config['left_axis_label'] = self.left_label_var.get()
        self.plot_config['right_axis_label'] = self.right_label_var.get()
        self.plot_config['legend_location'] = self.legend_loc_var.get()
        
        messagebox.showinfo("✅ Успех", f"График '{self.plot_config['title']}' сохранён!\nВсе стили, подписи и расположение легенды применены.")
        self.callback()
        self.dialog.destroy()


class AnnotationDialog:
    """Диалог для добавления аннотации на график."""
    
    def __init__(self, parent, plotter: JetDataPlotter, x, y):
        self.result = None
        self.plotter = plotter
        self.x = x
        self.y = y
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Добавить аннотацию")
        self.dialog.geometry("500x400")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.create_widgets()
    
    def create_widgets(self):
        """Создание элементов диалога."""
        ttk.Label(self.dialog, text="Тип аннотации:").pack(anchor=tk.W, padx=10, pady=(10, 0))
        self.ann_type_var = tk.StringVar(value="text")
        ttk.Radiobutton(self.dialog, text="Текстовый комментарий", 
                       variable=self.ann_type_var, value="text").pack(anchor=tk.W, padx=20)
        ttk.Radiobutton(self.dialog, text="Текущие параметры + время", 
                       variable=self.ann_type_var, value="values").pack(anchor=tk.W, padx=20)
        
        # Для текста
        self.text_frame = ttk.Frame(self.dialog)
        self.text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 0))
        
        ttk.Label(self.text_frame, text="Текст заметки:").pack(anchor=tk.W)
        self.text_widget = tk.Text(self.text_frame, height=5, width=40)
        self.text_widget.pack(fill=tk.BOTH, expand=True)
        
        # Для параметров
        self.params_frame = ttk.Frame(self.dialog)
        
        ttk.Label(self.params_frame, text="Выберите параметры:").pack(anchor=tk.W, padx=10)
        self.params_listbox = tk.Listbox(self.params_frame, height=6, selectmode=tk.MULTIPLE)
        self.params_listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        for field in self.plotter.get_available_fields():
            self.params_listbox.insert(tk.END, field)
        
        self.ann_type_var.trace('w', self.on_type_change)
        
        # Цвет
        ttk.Label(self.dialog, text="Цвет фона:").pack(anchor=tk.W, padx=10, pady=(10, 0))
        self.color_var = tk.StringVar(value="lightyellow")
        ttk.Combobox(self.dialog, textvariable=self.color_var, 
                    values=['lightyellow', 'lightblue', 'lightgreen', 'lightcoral', 'lightgray', 'white'],
                    state='readonly').pack(anchor=tk.W, padx=10, fill=tk.X)
        
        # Расположение
        ttk.Label(self.dialog, text="Расположение:").pack(anchor=tk.W, padx=10, pady=(10, 0))
        self.position_var = tk.StringVar(value="top_right")
        ttk.Combobox(self.dialog, textvariable=self.position_var,
                    values=['top_left', 'top_right', 'bottom_left', 'bottom_right', 'upper_center', 'lower_center'],
                    state='readonly').pack(anchor=tk.W, padx=10, fill=tk.X)
        
        ttk.Button(self.dialog, text="Добавить", command=self.ok_click).pack(fill=tk.X, padx=10, pady=10)
    
    def on_type_change(self, *args):
        """Переключение типа аннотации."""
        if self.ann_type_var.get() == "text":
            self.params_frame.pack_forget()
            self.text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 0))
        else:
            self.text_frame.pack_forget()
            self.params_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 0))
    
    def ok_click(self):
        """Обработка нажатия OK."""
        import matplotlib.dates as mdates
        
        if self.ann_type_var.get() == "text":
            text = self.text_widget.get("1.0", tk.END).strip()
            if not text:
                messagebox.showwarning("Предупреждение", "Введите текст")
                return
            display_text = text
        else:
            selected_indices = self.params_listbox.curselection()
            if not selected_indices:
                messagebox.showwarning("Предупреждение", "Выберите параметры")
                return
            
            selected_fields = [self.params_listbox.get(i) for i in selected_indices]
            
            # Форматируем время
            try:
                dt = mdates.num2date(self.x)
                time_str = dt.strftime('%H:%M:%S')
            except:
                time_str = str(self.x)
            
            display_text = f"Время: {time_str}\n"
            
            # Находим ближайшую точку
            nearest_idx = self._find_nearest_time_index()
            if nearest_idx is not None and nearest_idx < len(self.plotter.data):
                entry = self.plotter.data[nearest_idx]
                for field in selected_fields:
                    value = entry.get(field)
                    if value is not None:
                        try:
                            display_text += f"{field}: {float(value):.3f}\n"
                        except:
                            display_text += f"{field}: {value}\n"
        
        self.result = {
            'text': display_text,
            'color': self.color_var.get(),
            'position': self.position_var.get()
        }
        self.dialog.destroy()
    
    def _find_nearest_time_index(self) -> Optional[int]:
        """Найти ближайший индекс."""
        import matplotlib.dates as mdates
        
        if not self.plotter.data:
            return None
        
        timestamps = [entry['timestamp'] for entry in self.plotter.data]
        
        try:
            dt = mdates.num2date(self.x)
            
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


class ConditionDialog:
    """Диалог для редактирования условий раскраски."""
    
    def __init__(self, parent, available_fields: List[str], initial_condition: Dict = None):
        self.result = None
        self.available_fields = available_fields
        self.sub_conditions = []
        self.initial_condition = initial_condition
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Редактор условий раскраски")
        self.dialog.geometry("600x700")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.create_widgets()
        
        if initial_condition:
            self.load_condition(initial_condition)
        else:
            self.add_condition()
    
    def create_widgets(self):
        """Создание элементов."""
        ttk.Label(self.dialog, text="Логический оператор:").pack(anchor=tk.W, padx=10, pady=(10, 0))
        self.logic_var = tk.StringVar(value="AND")
        logic_frame = ttk.Frame(self.dialog)
        logic_frame.pack(anchor=tk.W, padx=10)
        ttk.Radiobutton(logic_frame, text="AND (все условия)", 
                       variable=self.logic_var, value="AND").pack(anchor=tk.W)
        ttk.Radiobutton(logic_frame, text="OR (хотя бы одно)", 
                       variable=self.logic_var, value="OR").pack(anchor=tk.W)
        
        # Условия
        ttk.LabelFrame(self.dialog, text="Условия", padding=10).pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 5))
        
        canvas = tk.Canvas(self.dialog)
        scrollbar = ttk.Scrollbar(self.dialog, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        self.conditions_frame = scrollable_frame
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0), pady=5)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 10), pady=5)
        
        ttk.Button(self.dialog, text="Добавить условие", command=self.add_condition).pack(fill=tk.X, padx=10, pady=5)
        
        # Заливка
        ttk.LabelFrame(self.dialog, text="Параметры заливки", padding=10).pack(fill=tk.X, padx=10, pady=5)
        
        fill_frame = ttk.Frame(self.dialog)
        fill_frame.pack(fill=tk.X, padx=10)
        
        ttk.Label(fill_frame, text="Цвет:").pack(anchor=tk.W)
        self.color_var = tk.StringVar(value="blue")
        colors = ['blue', 'red', 'green', 'yellow', 'cyan', 'orange', 'purple', 'magenta', 'brown']
        ttk.Combobox(fill_frame, textvariable=self.color_var, values=colors, state='readonly', width=20).pack(anchor=tk.W, fill=tk.X)
        
        ttk.Label(fill_frame, text="Прозрачность:").pack(anchor=tk.W, pady=(10, 0))
        self.alpha_var = tk.DoubleVar(value=0.2)
        ttk.Scale(fill_frame, from_=0, to=1, variable=self.alpha_var, orient=tk.HORIZONTAL).pack(anchor=tk.W, fill=tk.X)
        
        ttk.Label(fill_frame, text="Тип:").pack(anchor=tk.W, pady=(10, 0))
        self.fill_type_var = tk.StringVar(value="solid")
        ttk.Combobox(fill_frame, textvariable=self.fill_type_var, 
                    values=["solid", "hatch"], state='readonly', width=20).pack(anchor=tk.W, fill=tk.X)
        
        ttk.Label(fill_frame, text="Штриховка:").pack(anchor=tk.W, pady=(10, 0))
        self.hatch_var = tk.StringVar(value="///")
        ttk.Combobox(fill_frame, textvariable=self.hatch_var, 
                    values=["///", "\\\\\\", "|||", "---", "+++", "xxx", "ooo"], state='readonly', width=20).pack(anchor=tk.W, fill=tk.X)
        
        button_frame = ttk.Frame(self.dialog)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(button_frame, text="OK", command=self.ok_click).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Отмена", command=self.dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def add_condition(self):
        """Добавить условие."""
        cond_idx = len(self.sub_conditions)
        
        frame = ttk.LabelFrame(self.conditions_frame, text=f"Условие {cond_idx + 1}", padding=5)
        frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(frame, text="Параметр:").pack(anchor=tk.W)
        field_var = tk.StringVar(value=self.available_fields[0] if self.available_fields else "")
        ttk.Combobox(frame, textvariable=field_var, values=self.available_fields, 
                    state='readonly', width=30).pack(fill=tk.X)
        
        op1_frame = ttk.Frame(frame)
        op1_frame.pack(fill=tk.X, pady=(5, 0))
        
        ttk.Label(op1_frame, text="Условие:").pack(side=tk.LEFT)
        operator1_var = tk.StringVar(value=">")
        ttk.Combobox(op1_frame, textvariable=operator1_var, 
                    values=[">", "<", ">=", "<=", "==", "!="], state='readonly', width=5).pack(side=tk.LEFT, padx=5)
        value1_entry = ttk.Entry(op1_frame, width=10)
        value1_entry.pack(side=tk.LEFT)
        value1_entry.insert(0, "0")
        
        mode_var = tk.StringVar(value="single")
        ttk.Checkbutton(frame, text="Диапазон", 
                       variable=mode_var, onvalue="range", offvalue="single").pack(anchor=tk.W, pady=(5, 0))
        
        op2_frame = ttk.Frame(frame)
        op2_frame.pack_forget()
        
        ttk.Label(op2_frame, text="И меньше").pack(side=tk.LEFT)
        operator2_var = tk.StringVar(value="<")
        ttk.Combobox(op2_frame, textvariable=operator2_var, 
                    values=["<", "<="], state='readonly', width=5).pack(side=tk.LEFT, padx=5)
        value2_entry = ttk.Entry(op2_frame, width=10)
        value2_entry.pack(side=tk.LEFT)
        value2_entry.insert(0, "100")
        
        def toggle_range(*args):
            if mode_var.get() == "range":
                op2_frame.pack(fill=tk.X, pady=(5, 0))
                operator1_var.set(">=")
            else:
                op2_frame.pack_forget()
                operator1_var.set(">")
        
        mode_var.trace('w', toggle_range)
        
        delete_btn = ttk.Button(frame, text="Удалить условие", 
                               command=lambda: self.delete_condition(cond_idx, frame))
        delete_btn.pack(anchor=tk.W, pady=(5, 0))
        
        self.sub_conditions.append({
            'frame': frame,
            'field_var': field_var,
            'operator1_var': operator1_var,
            'value1_entry': value1_entry,
            'operator2_var': operator2_var,
            'value2_entry': value2_entry,
            'mode_var': mode_var,
            'delete_btn': delete_btn
        })
    
    def delete_condition(self, idx: int, frame: ttk.LabelFrame):
        """Удалить условие."""
        frame.destroy()
        if idx < len(self.sub_conditions):
            self.sub_conditions.pop(idx)
        
        for i, cond in enumerate(self.sub_conditions):
            cond['frame'].configure(text=f"Условие {i + 1}")
    
    def load_condition(self, cond: Dict):
        """Загрузить условие."""
        self.logic_var.set(cond.get('logic', 'AND'))
        self.color_var.set(cond.get('fill_color', 'blue'))
        self.alpha_var.set(cond.get('fill_alpha', 0.2))
        self.fill_type_var.set(cond.get('fill_type', 'solid'))
        self.hatch_var.set(cond.get('hatch', '///'))
        
        sub_conds = cond.get('sub_conditions', [])
        for _ in range(max(1, len(sub_conds))):
            self.add_condition()
        
        for i, sub_cond in enumerate(sub_conds):
            if i < len(self.sub_conditions):
                cond_data = self.sub_conditions[i]
                cond_data['field_var'].set(sub_cond.get('field', ''))
                cond_data['operator1_var'].set(sub_cond.get('operator', '>'))
                cond_data['value1_entry'].delete(0, tk.END)
                cond_data['value1_entry'].insert(0, str(sub_cond.get('value', 0)))
    
    def ok_click(self):
        """OK."""
        try:
            sub_conditions_list = []
            
            for cond in self.sub_conditions:
                field = cond['field_var'].get()
                
                if cond['mode_var'].get() == "range":
                    value1 = float(cond['value1_entry'].get())
                    value2 = float(cond['value2_entry'].get())
                    
                    sub_conditions_list.append({
                        'field': field,
                        'operator': '>=',
                        'value': value1
                    })
                    sub_conditions_list.append({
                        'field': field,
                        'operator': '<=',
                        'value': value2
                    })
                else:
                    operator = cond['operator1_var'].get()
                    value = float(cond['value1_entry'].get())
                    
                    sub_conditions_list.append({
                        'field': field,
                        'operator': operator,
                        'value': value
                    })
            
            self.result = {
                'sub_conditions': sub_conditions_list,
                'logic': self.logic_var.get(),
                'fill_color': self.color_var.get(),
                'fill_alpha': self.alpha_var.get(),
                'fill_type': self.fill_type_var.get(),
                'hatch': self.hatch_var.get()
            }
            self.dialog.destroy()
        except ValueError:
            messagebox.showerror("Ошибка", "Значения должны быть числами")
