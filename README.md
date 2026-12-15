# Энергетический расчёт оптической системы
# Лазер → поляризатор → объект → анализатор → фотоприёмник

## Что в проекте

| Файл | Содержание |
|---|---|
| `docs/scheme.svg` | Общая схема оптической системы |
| `docs/algorithm.md` | Алгоритм расчёта |
| `docs/REPORT.md` | Текст для отчёта: модели, обоснование, характеристики |
| `data/components.json` | Параметры выбранных элементов |
| `src/energy_calc.py` | Программа расчёта |

## Запуск

```bash
pip install -r requirements.txt
python src/energy_calc.py
python src/energy_calc.py --phi 45 --tau-obj 0.7 --plot
python src/energy_calc.py --interactive
```

Параметры по умолчанию взяты из документации на элементы для **λ = 635 нм**.
