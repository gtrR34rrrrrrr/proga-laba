# Алгоритмическая обработка числовых рядов (`num_series`)

Модульное консольное приложение на Python для генерации и загрузки числовых рядов, расчёта статистических показателей (включая коэффициент асимметрии по Пирсону, Вариант 9) и сглаживания методами скользящей средней (SMA, CMA, WMA, EMA).

## Примеры запуска

```bash
# генерация синусоиды и расчёт показателей
python main.py --kind sine --n 20 --window 3 --alpha 0.3 --seed 7

# генерация ряда Варианта 9 (random.random() ** 2) и замер производительности
python main.py --kind squared --n 1000 --window 10 --benchmark

# генерация случайного ряда и сохранение в JSON
python main.py --kind random --n 50 --save data/random.json

# загрузка ряда из JSON или CSV и анализ
python main.py --load data/random.json --window 5

# экспорт сгенерированного ряда и скользящих средних в CSV
python main.py --kind trend --n 30 --export out.csv