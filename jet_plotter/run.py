"""
Jet Data Plotter v5.0
Файл быстрого запуска
"""

# Простой скрипт для быстрого запуска приложения

if __name__ == '__main__':
    try:
        from main import main
        print("=" * 60)
        print("JET DATA PLOTTER v5.0 - Модульная версия")
        print("=" * 60)
        print("\nЗапуск приложения...")
        print("\nСтруктура модулей:")
        print("  ✓ config_manager.py  - Управление конфигурациями")
        print("  ✓ data_plotter.py    - Чтение и обработка данных")
        print("  ✓ plot_renderer.py   - Отрисовка графиков")
        print("  ✓ interactive_canvas.py - Интерактивность")
        print("  ✓ dialogs.py         - Диалоговые окна")
        print("  ✓ main.py            - Главный GUI модуль")
        print("\n" + "=" * 60)
        print("\nУправление:")
        print("  • ПКМ на графике - добавить аннотацию")
        print("  • Наведение - видеть значения")
        print("  • Прокрутка - зум")
        print("  • ЛКМ + движение - панорама")
        print("  • Delete - удалить аннотацию")
        print("  • Z - назад, R - сброс, H - справка")
        print("\n" + "=" * 60 + "\n")
        
        main()
        
    except ImportError as e:
        print("\n" + "=" * 60)
        print("ОШИБКА: Не удалось импортировать модули")
        print("=" * 60)
        print(f"\nДетали: {e}")
        print("\nУбедитесь что все файлы находятся в одной папке:")
        print("  - main.py")
        print("  - config_manager.py")
        print("  - data_plotter.py")
        print("  - plot_renderer.py")
        print("  - interactive_canvas.py")
        print("  - dialogs.py")
        print("\nИ установлены зависимости:")
        print("  pip install matplotlib numpy")
        print("\n" + "=" * 60)
        input("\nНажмите Enter для выхода...")
        
    except Exception as e:
        print("\n" + "=" * 60)
        print("ОШИБКА")
        print("=" * 60)
        print(f"\n{e}")
        print("\n" + "=" * 60)
        input("\nНажмите Enter для выхода...")
