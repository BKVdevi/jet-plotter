"""
Jet Data Plotter v5.0 - Модульная версия (ПОЛНАЯ ВЕРСИЯ)
Главный GUI модуль с подписями осей
"""

import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from config_manager import ConfigManager
from data_plotter import JetDataPlotter
from plot_renderer import PlotRenderer
from interactive_canvas import InteractiveCanvas
from dialogs import ConditionDialog, EditPlotDialog


class JetDataPlotterGUI:
    """Главный класс интерфейса приложения."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Jet Data Plotter v5.0 - Модульная версия")
        self.root.geometry("1700x1000")
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.plotter = None
        self.renderer = None
        self.current_figure = None
        self.canvas = None
        self.interactive_canvas = None
        
        self.plot_configs = []
        self.auto_update_job = None
        
        self.config_manager = ConfigManager()
        
        self.create_widgets()
        self.refresh_config_list()
    
    def on_closing(self):
        """Обработка закрытия окна."""
        if self.auto_update_job:
            self.root.after_cancel(self.auto_update_job)
        self.root.destroy()
        sys.exit(0)
    
    def create_widgets(self):
        """Создание элементов интерфейса."""
        
        # Верхняя панель
        top_frame = ttk.Frame(self.root)
        top_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        
        ttk.Button(top_frame, text="Открыть файл", command=self.open_file).pack(side=tk.LEFT, padx=5)
        ttk.Button(top_frame, text="Сохранить", command=self.save_figure).pack(side=tk.LEFT, padx=5)
        ttk.Button(top_frame, text="Справка", command=self.show_help).pack(side=tk.LEFT, padx=5)
        
        ttk.Separator(top_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        ttk.Label(top_frame, text="Конфигурации:").pack(side=tk.LEFT, padx=5)
        self.config_var = tk.StringVar()
        self.config_combo = ttk.Combobox(top_frame, textvariable=self.config_var, state='readonly', width=20)
        self.config_combo.pack(side=tk.LEFT, padx=5)
        self.config_combo.bind('<<ComboboxSelected>>', self.load_selected_config)
        
        ttk.Button(top_frame, text="Загрузить", command=self.load_selected_config).pack(side=tk.LEFT, padx=2)
        ttk.Button(top_frame, text="Сохр. как", command=self.save_config_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(top_frame, text="Удалить", command=self.delete_config_dialog).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(top_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        ttk.Label(top_frame, text="Авто:").pack(side=tk.LEFT, padx=5)
        self.auto_update_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(top_frame, variable=self.auto_update_var, command=self.toggle_auto_update).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(top_frame, text="Очистить", command=self.clear_all).pack(side=tk.LEFT, padx=5)
        
        self.status_label = ttk.Label(top_frame, text="Файл не загружен", relief=tk.SUNKEN)
        self.status_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        # Основная область
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Левая панель
        left_frame = ttk.Frame(main_frame, width=420)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 5))
        left_frame.pack_propagate(False)
        
        self.create_left_panel(left_frame)
        
        # Правая панель
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.canvas_frame = ttk.Frame(right_frame)
        self.canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        self.interactive_status = ttk.Label(right_frame, 
                                           text="ПКМ=аннотация | Наведение=значения | Скрутка=Зум | ЛКМ+Движение=Панорама | Delete=удалить | Z,R,H=клавиши",
                                           relief=tk.SUNKEN, font=('TkDefaultFont', 8), wraplength=900)
        self.interactive_status.pack(fill=tk.X, padx=5, pady=5)
    
    def create_left_panel(self, parent):
        """Создать левую панель с настройками."""
        
        # Фильтр времени
        time_group = ttk.LabelFrame(parent, text="Фильтр времени", padding=10)
        time_group.pack(fill=tk.X, pady=5)
        
        time_frame = ttk.Frame(time_group)
        time_frame.pack(fill=tk.X)
        
        ttk.Label(time_frame, text="Начало (HH:MM:SS):").pack(anchor=tk.W)
        self.start_time_var = tk.StringVar(value="00:00:00")
        ttk.Entry(time_frame, textvariable=self.start_time_var).pack(anchor=tk.W, fill=tk.X, pady=(0, 5))
        
        ttk.Label(time_frame, text="Окончание (HH:MM:SS):").pack(anchor=tk.W)
        self.end_time_var = tk.StringVar(value="23:59:59")
        ttk.Entry(time_frame, textvariable=self.end_time_var).pack(anchor=tk.W, fill=tk.X, pady=(0, 5))
        
        ttk.Button(time_frame, text="Применить", command=self.apply_time_filter).pack(anchor=tk.W, fill=tk.X, pady=(5, 0))
        ttk.Button(time_frame, text="Сбросить", command=self.reset_time_filter).pack(anchor=tk.W, fill=tk.X, pady=2)
        
        # Параметры графиков
        settings_group = ttk.LabelFrame(parent, text="Параметры графиков", padding=10)
        settings_group.pack(fill=tk.X, pady=5)
        
        settings_frame = ttk.Frame(settings_group)
        settings_frame.pack(fill=tk.X)
        
        ttk.Label(settings_frame, text="Размер (Шир x Выс):").pack(anchor=tk.W)
        size_frame = ttk.Frame(settings_frame)
        size_frame.pack(fill=tk.X)
        ttk.Label(size_frame, text="Ш:").pack(side=tk.LEFT)
        self.figsize_w_var = tk.IntVar(value=14)
        ttk.Spinbox(size_frame, from_=5, to=30, textvariable=self.figsize_w_var, width=5, command=self.schedule_redraw).pack(side=tk.LEFT, padx=5)
        ttk.Label(size_frame, text="В:").pack(side=tk.LEFT)
        self.figsize_h_var = tk.IntVar(value=10)
        ttk.Spinbox(size_frame, from_=5, to=30, textvariable=self.figsize_h_var, width=5, command=self.schedule_redraw).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(settings_frame, text="Заголовок:").pack(anchor=tk.W, pady=(10, 0))
        self.title_var = tk.StringVar(value="Телеметрия двигателя")
        ttk.Entry(settings_frame, textvariable=self.title_var).pack(anchor=tk.W, fill=tk.X)
        self.title_var.trace('w', lambda *args: self.schedule_redraw())
        
        ttk.Label(settings_frame, text="Показывать сетку:").pack(anchor=tk.W, pady=(10, 0))
        self.grid_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(settings_frame, variable=self.grid_var, command=self.schedule_redraw).pack(anchor=tk.W)
        
        # Маркеры событий
        markers_group = ttk.LabelFrame(parent, text="Маркеры событий", padding=10)
        markers_group.pack(fill=tk.X, pady=5)
        
        marker_frame = ttk.Frame(markers_group)
        marker_frame.pack(fill=tk.X)
        
        ttk.Label(marker_frame, text="Показывать:").pack(anchor=tk.W)
        self.show_markers_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(marker_frame, variable=self.show_markers_var, command=self.schedule_redraw).pack(anchor=tk.W)
        
        ttk.Label(marker_frame, text="Цвет:").pack(anchor=tk.W, pady=(10, 0))
        self.marker_color_var = tk.StringVar(value='red')
        ttk.Combobox(marker_frame, textvariable=self.marker_color_var, 
                    values=['red', 'blue', 'green', 'orange', 'purple', 'black'], 
                    state='readonly', width=15).pack(anchor=tk.W)
        self.marker_color_var.trace('w', lambda *args: self.schedule_redraw())
        
        # Список полей
        fields_group = ttk.LabelFrame(parent, text="Доступные параметры", padding=10)
        fields_group.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.fields_listbox = tk.Listbox(fields_group, height=6)
        self.fields_listbox.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(fields_group, orient=tk.VERTICAL, command=self.fields_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.fields_listbox.config(yscrollcommand=scrollbar.set)
        
        # Кнопки управления графиками
        buttons_frame = ttk.Frame(parent)
        buttons_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(buttons_frame, text="Добавить график", command=self.add_plot_dialog).pack(fill=tk.X, pady=2)
        ttk.Button(buttons_frame, text="Удалить график", command=self.remove_plot).pack(fill=tk.X, pady=2)
        ttk.Button(buttons_frame, text="Редактировать", command=self.edit_plot).pack(fill=tk.X, pady=2)
        ttk.Button(buttons_frame, text="Условия раскраски", command=self.manage_conditions).pack(fill=tk.X, pady=2)
        ttk.Button(buttons_frame, text="Список графиков", command=self.show_plots_list).pack(fill=tk.X, pady=2)
    
    def schedule_redraw(self):
        """Запланировать перерисовку графика."""
        if self.auto_update_var.get():
            if self.auto_update_job:
                self.root.after_cancel(self.auto_update_job)
            self.auto_update_job = self.root.after(500, self.plot_graphs)
    
    def toggle_auto_update(self):
        """Переключить автообновление."""
        if self.auto_update_var.get() and self.plot_configs:
            self.schedule_redraw()
    
    def show_help(self):
        """Показать справку."""
        help_text = """JET DATA PLOTTER v5.0

УПРАВЛЕНИЕ ГРАФИКОМ:
  • Наведение мыши - видите значения всех параметров
  • Скрутка вверх/вниз - приблизить/отдалить
  • ЛКМ + движение - перетащить график
  • ПКМ на графике - добавить аннотацию
  • Delete - удалить последнюю аннотацию

ГОРЯЧИЕ КЛАВИШИ:
  • Z - Назад (undo зум)
  • R - Сброс (оригинальные масштабы)
  • H - Справка

РЕДАКТИРОВАНИЕ ГРАФИКОВ:
  • Параметры для левой и правой оси
  • Цвет линии
  • Стиль линии (сплошная, пунктир и т.д.)
  • Толщина линии
  • Маркер (точка, квадрат и т.д.)
  • Подписи левой и правой оси

АННОТАЦИИ:
  • Текстовый комментарий
  • Автоматические параметры + время
  • 6 вариантов расположения
  • Выбор цвета фона

УСЛОВИЯ РАСКРАСКИ:
  • Логические операторы AND/OR
  • Диапазоны значений
  • Множественные условия
  • Сплошная и штрихованная заливка

СОХРАНЕНИЕ:
  • Сохранить конфигурацию
  • Загрузить сохранённую конфигурацию
  • Переиспользование настроек"""
        messagebox.showinfo("Справка", help_text)
    
    def save_config_dialog(self):
        """Сохранить конфигурацию."""
        name = simpledialog.askstring("Сохранить конфигурацию", "Введите имя конфигурации:")
        if name:
            config = {
                'plot_configs': self.plot_configs,
                'figsize_w': self.figsize_w_var.get(),
                'figsize_h': self.figsize_h_var.get(),
                'title': self.title_var.get(),
                'grid': self.grid_var.get(),
                'show_markers': self.show_markers_var.get(),
                'marker_color': self.marker_color_var.get(),
            }
            
            if self.config_manager.save_config(name, config):
                messagebox.showinfo("Успех", f"Конфигурация '{name}' сохранена")
                self.refresh_config_list()
            else:
                messagebox.showerror("Ошибка", "Не удалось сохранить конфигурацию")
    
    def load_selected_config(self, event=None):
        """Загрузить выбранную конфигурацию."""
        name = self.config_var.get()
        if not name:
            return
        
        config = self.config_manager.load_config(name)
        if config:
            self.plot_configs = config.get('plot_configs', [])
            self.figsize_w_var.set(config.get('figsize_w', 14))
            self.figsize_h_var.set(config.get('figsize_h', 10))
            self.title_var.set(config.get('title', 'Телеметрия двигателя'))
            self.grid_var.set(config.get('grid', True))
            self.show_markers_var.set(config.get('show_markers', True))
            self.marker_color_var.set(config.get('marker_color', 'red'))
            
            messagebox.showinfo("Успех", f"Конфигурация '{name}' загружена")
            self.schedule_redraw()
        else:
            messagebox.showerror("Ошибка", "Не удалось загрузить конфигурацию")
    
    def delete_config_dialog(self):
        """Удалить конфигурацию."""
        name = self.config_var.get()
        if not name:
            messagebox.showwarning("Предупреждение", "Выберите конфигурацию")
            return
        
        if messagebox.askyesno("Подтверждение", f"Удалить конфигурацию '{name}'?"):
            if self.config_manager.delete_config(name):
                messagebox.showinfo("Успех", "Конфигурация удалена")
                self.refresh_config_list()
            else:
                messagebox.showerror("Ошибка", "Не удалось удалить")
    
    def refresh_config_list(self):
        """Обновить список конфигураций."""
        configs = self.config_manager.list_configs()
        self.config_combo['values'] = configs
        if configs and (not self.config_var.get() or self.config_var.get() not in configs):
            self.config_var.set(configs[0])
    
    def manage_conditions(self):
        """Управление условиями раскраски."""
        if not self.plot_configs:
            messagebox.showwarning("Предупреждение", "Сначала добавьте график")
            return
        
        if not self.plotter:
            messagebox.showwarning("Предупреждение", "Сначала загрузите файл")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Управление условиями")
        dialog.geometry("500x400")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Выберите график:").pack(anchor=tk.W, padx=10, pady=(10, 0))
        
        plots_listbox = tk.Listbox(dialog, height=6)
        plots_listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        for idx, config in enumerate(self.plot_configs):
            conditions_count = len(config.get('conditions', []))
            plots_listbox.insert(tk.END, f"{idx + 1}. {config['title']} ({conditions_count} условий)")
        
        def manage_plot_conditions():
            selected = plots_listbox.curselection()
            if not selected:
                messagebox.showwarning("Предупреждение", "Выберите график")
                return
            
            idx = selected[0]
            self.edit_conditions_for_plot(idx)
            dialog.destroy()
        
        ttk.Button(dialog, text="Управлять условиями", command=manage_plot_conditions).pack(fill=tk.X, padx=10, pady=10)
    
    def edit_conditions_for_plot(self, plot_idx: int):
        """Редактировать условия для конкретного графика."""
        conditions_dialog = tk.Toplevel(self.root)
        conditions_dialog.title(f"Условия: {self.plot_configs[plot_idx]['title']}")
        conditions_dialog.geometry("600x400")
        conditions_dialog.transient(self.root)
        conditions_dialog.grab_set()
        
        ttk.Label(conditions_dialog, text="Условия раскраски:").pack(anchor=tk.W, padx=10, pady=(10, 0))
        
        conditions_listbox = tk.Listbox(conditions_dialog, height=8)
        conditions_listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        conditions = self.plot_configs[plot_idx].get('conditions', [])
        
        def refresh_list():
            conditions_listbox.delete(0, tk.END)
            for c_idx, cond in enumerate(conditions):
                op_count = len(cond.get('sub_conditions', []))
                logic = cond.get('logic', 'AND')
                color = cond.get('fill_color', 'blue')
                conditions_listbox.insert(tk.END, f"{c_idx + 1}. {color}, {op_count} операций, {logic}")
        
        refresh_list()
        
        button_frame = ttk.Frame(conditions_dialog)
        button_frame.pack(fill=tk.X, padx=10, pady=5)
        
        def add_condition():
            cond_dialog = ConditionDialog(conditions_dialog, self.plotter.get_available_fields())
            conditions_dialog.wait_window(cond_dialog.dialog)
            
            if cond_dialog.result:
                conditions.append(cond_dialog.result)
                refresh_list()
                self.schedule_redraw()
        
        def edit_condition():
            selected_cond = conditions_listbox.curselection()
            if not selected_cond:
                messagebox.showwarning("Предупреждение", "Выберите условие")
                return
            
            c_idx = selected_cond[0]
            cond_dialog = ConditionDialog(conditions_dialog, 
                                         self.plotter.get_available_fields(),
                                         conditions[c_idx])
            conditions_dialog.wait_window(cond_dialog.dialog)
            
            if cond_dialog.result:
                conditions[c_idx] = cond_dialog.result
                refresh_list()
                self.schedule_redraw()
        
        def delete_condition():
            selected_cond = conditions_listbox.curselection()
            if not selected_cond:
                messagebox.showwarning("Предупреждение", "Выберите условие")
                return
            
            c_idx = selected_cond[0]
            conditions.pop(c_idx)
            refresh_list()
            self.schedule_redraw()
        
        ttk.Button(button_frame, text="Добавить", command=add_condition).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Редактировать", command=edit_condition).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Удалить", command=delete_condition).pack(side=tk.LEFT, padx=5)
    
    def open_file(self):
        """Открыть файл с данными."""
        filepath = filedialog.askopenfilename(
            title="Выберите файл с данными",
            filetypes=[("Markdown files", "*.md"), ("All files", "*.*")]
        )
        
        if not filepath:
            return
        
        try:
            self.plotter = JetDataPlotter(filepath)
            self.plotter.load_data()
            self.renderer = PlotRenderer(self.plotter)
            
            fields = self.plotter.get_available_fields()
            self.fields_listbox.delete(0, tk.END)
            for field in fields:
                self.fields_listbox.insert(tk.END, field)
            
            start_time, end_time = self.plotter.get_time_range()
            if start_time and end_time:
                self.start_time_var.set(start_time.strftime('%H:%M:%S'))
                self.end_time_var.set(end_time.strftime('%H:%M:%S'))
            
            self.status_label.config(text=f"Загружено: {len(self.plotter.data)} записей, {len(self.plotter.markers)} маркеров")
            self.schedule_redraw()
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить файл:\n{e}")
    
    def apply_time_filter(self):
        """Применить фильтр по времени."""
        if not self.plotter:
            messagebox.showwarning("Предупреждение", "Сначала загрузите файл")
            return
        
        try:
            start_str = self.start_time_var.get()
            end_str = self.end_time_var.get()
            
            start_parts = start_str.split(':')
            end_parts = end_str.split(':')
            
            if len(start_parts) != 3 or len(end_parts) != 3:
                raise ValueError("Формат должен быть HH:MM:SS")
            
            start_time = self.plotter.all_data[0]['timestamp'].replace(
                hour=int(start_parts[0]),
                minute=int(start_parts[1]),
                second=int(start_parts[2]),
                microsecond=0
            )
            
            end_time = self.plotter.all_data[0]['timestamp'].replace(
                hour=int(end_parts[0]),
                minute=int(end_parts[1]),
                second=int(end_parts[2]),
                microsecond=0
            )
            
            self.plotter.filter_by_time_range(start_time, end_time)
            self.status_label.config(text=f"Фильтр применен. Данных: {len(self.plotter.data)}")
            self.schedule_redraw()
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при применении фильтра:\n{e}")
    
    def reset_time_filter(self):
        """Сбросить фильтр по времени."""
        if self.plotter:
            self.plotter.reset_filter()
            self.status_label.config(text=f"Фильтр сброшен. Данных: {len(self.plotter.data)}")
            self.schedule_redraw()
    
    def add_plot_dialog(self):
        """Диалог добавления графика."""
        if not self.plotter:
            messagebox.showwarning("Предупреждение", "Сначала загрузите файл")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить график")
        dialog.geometry("500x550")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Название графика:").pack(anchor=tk.W, padx=10, pady=(10, 0))
        title_entry = ttk.Entry(dialog)
        title_entry.pack(fill=tk.X, padx=10, pady=5)
        title_entry.insert(0, f"График {len(self.plot_configs) + 1}")
        
        # ЛЕВАЯ ОСЬ
        left_frame = ttk.LabelFrame(dialog, text="ЛЕВАЯ ОСЬ (Y)", padding=10)
        left_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        ttk.Label(left_frame, text="Подпись оси Y:").pack(anchor=tk.W)
        left_label_entry = ttk.Entry(left_frame)
        left_label_entry.pack(fill=tk.X, pady=(0, 10))
        left_label_entry.insert(0, "Левая ось")
        
        left_listbox = tk.Listbox(left_frame, selectmode=tk.MULTIPLE, height=6)
        left_listbox.pack(fill=tk.BOTH, expand=True)
        left_scroll = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=left_listbox.yview)
        left_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        left_listbox.config(yscrollcommand=left_scroll.set)
        
        for field in self.plotter.get_available_fields():
            left_listbox.insert(tk.END, field)
        
        # ПРАВАЯ ОСЬ
        right_frame = ttk.LabelFrame(dialog, text="ПРАВАЯ ОСЬ (Y2)", padding=10)
        right_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        ttk.Label(right_frame, text="Подпись оси Y2:").pack(anchor=tk.W)
        right_label_entry = ttk.Entry(right_frame)
        right_label_entry.pack(fill=tk.X, pady=(0, 10))
        right_label_entry.insert(0, "Правая ось")
        
        right_listbox = tk.Listbox(right_frame, selectmode=tk.MULTIPLE, height=6)
        right_listbox.pack(fill=tk.BOTH, expand=True)
        right_scroll = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=right_listbox.yview)
        right_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        right_listbox.config(yscrollcommand=right_scroll.set)
        
        for field in self.plotter.get_available_fields():
            right_listbox.insert(tk.END, field)
        
        def add_graph():
            title = title_entry.get()
            left_label = left_label_entry.get()
            right_label = right_label_entry.get()
            left_indices = left_listbox.curselection()
            right_indices = right_listbox.curselection()
            
            if not left_indices and not right_indices:
                messagebox.showwarning("Предупреждение", "Выберите хотя бы один параметр")
                return
            
            left_fields = [left_listbox.get(i) for i in left_indices]
            right_fields = [right_listbox.get(i) for i in right_indices]
            all_fields = left_fields + right_fields
            
            fields_config = {}
            for field in all_fields:
                fields_config[field] = {
                    'color': 'blue' if field in left_fields else 'green',
                    'linestyle': '-',
                    'linewidth': 2,
                    'marker': ''
                }
            
            self.plot_configs.append({
                'title': title,
                'fields': all_fields,
                'left_axis_fields': left_fields,
                'right_axis_fields': right_fields,
                'left_axis_label': left_label,
                'right_axis_label': right_label,
                'fields_config': fields_config,
                'conditions': []
            })
            
            messagebox.showinfo("Успех", f"График '{title}' добавлен ({len(all_fields)} параметров)")
            self.schedule_redraw()
            dialog.destroy()
        
        ttk.Button(dialog, text="Добавить", command=add_graph).pack(fill=tk.X, padx=10, pady=10)
    
    def edit_plot(self):
        """Редактировать график."""
        if not self.plot_configs:
            messagebox.showwarning("Предупреждение", "Нет графиков для редактирования")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Выберите график")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Выберите график для редактирования:").pack(anchor=tk.W, padx=10, pady=(10, 0))
        
        plots_listbox = tk.Listbox(dialog, height=10)
        plots_listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        for idx, config in enumerate(self.plot_configs):
            plots_listbox.insert(tk.END, f"{idx + 1}. {config['title']}")
        
        def edit_selected():
            selected = plots_listbox.curselection()
            if not selected:
                messagebox.showwarning("Предупреждение", "Выберите график")
                return
            
            plot_idx = selected[0]
            edit_dialog = EditPlotDialog(self.root, self.plot_configs[plot_idx], plot_idx, self.plotter, self.schedule_redraw)
            self.root.wait_window(edit_dialog.dialog)
            dialog.destroy()
        
        ttk.Button(dialog, text="Редактировать", command=edit_selected).pack(fill=tk.X, padx=10, pady=10)
    
    def remove_plot(self):
        """Удалить график."""
        if not self.plot_configs:
            messagebox.showwarning("Предупреждение", "Нет графиков для удаления")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Удалить график")
        dialog.geometry("350x300")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Выберите график для удаления:").pack(anchor=tk.W, padx=10, pady=(10, 0))
        
        plots_listbox = tk.Listbox(dialog, height=10)
        plots_listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        for idx, config in enumerate(self.plot_configs):
            plots_listbox.insert(tk.END, f"{idx + 1}. {config['title']}")
        
        def remove_selected():
            selected = plots_listbox.curselection()
            if not selected:
                messagebox.showwarning("Предупреждение", "Выберите график")
                return
            
            idx = selected[0]
            removed = self.plot_configs.pop(idx)
            messagebox.showinfo("Успех", f"График '{removed['title']}' удалён")
            self.schedule_redraw()
            dialog.destroy()
        
        ttk.Button(dialog, text="Удалить", command=remove_selected).pack(fill=tk.X, padx=10, pady=10)
    
    def show_plots_list(self):
        """Показать список графиков."""
        if not self.plot_configs:
            messagebox.showinfo("Информация", "Графики не добавлены")
            return
        
        message = "Настроенные графики:\n\n"
        for idx, config in enumerate(self.plot_configs):
            message += f"{idx + 1}. {config['title']}\n"
            message += f"   Левая ось: {config.get('left_axis_label', 'нет')} - {', '.join(config['left_axis_fields']) if config['left_axis_fields'] else 'нет параметров'}\n"
            message += f"   Правая ось: {config.get('right_axis_label', 'нет')} - {', '.join(config['right_axis_fields']) if config['right_axis_fields'] else 'нет параметров'}\n"
            message += f"   Условий: {len(config.get('conditions', []))}\n\n"
        
        messagebox.showinfo("Список графиков", message)
    
    def plot_graphs(self):
        """Построить графики."""
        if not self.renderer or not self.plot_configs:
            return
        
        try:
            if self.canvas:
                self.canvas.get_tk_widget().destroy()
            
            fig = self.renderer.create_plots(
                plot_configs=self.plot_configs,
                show_markers=self.show_markers_var.get(),
                marker_color=self.marker_color_var.get(),
                marker_style='--',
                marker_alpha=0.7,
                figsize=(self.figsize_w_var.get(), self.figsize_h_var.get()),
                title=self.title_var.get(),
                grid=self.grid_var.get()
            )
            
            self.current_figure = fig
            
            self.canvas = FigureCanvasTkAgg(fig, master=self.canvas_frame)
            self.canvas.draw()
            self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            
            self.interactive_canvas = InteractiveCanvas(fig, self.canvas, self.plotter, self.root)
            
            self.status_label.config(text=f"Графиков: {len(self.plot_configs)}")
            
        except Exception as e:
            self.status_label.config(text=f"Ошибка: {str(e)[:50]}")
    
    def save_figure(self):
        """Сохранить график."""
        if not self.current_figure:
            messagebox.showwarning("Предупреждение", "Сначала постройте графики")
            return
        
        filepath = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("PDF", "*.pdf"), ("SVG", "*.svg")]
        )
        
        if filepath:
            try:
                self.current_figure.savefig(filepath, dpi=300, bbox_inches='tight')
                messagebox.showinfo("Успех", f"График сохранён в:\n{filepath}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при сохранении:\n{e}")
    
    def clear_all(self):
        """Очистить всё."""
        if messagebox.askyesno("Подтверждение", "Удалить все графики?"):
            self.plot_configs = []
            if self.canvas:
                self.canvas.get_tk_widget().destroy()
                self.canvas = None
            self.interactive_canvas = None
            self.status_label.config(text="Графики очищены")


def main():
    """Запуск приложения."""
    root = tk.Tk()
    app = JetDataPlotterGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
