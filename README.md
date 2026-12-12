# AI-ASL-Translator

Распознавание статичных букв по 21 точке одной руки. В CSV есть 24 буквы ASL.
J и Z требуют движения. Фронтенд пока не отправляет точки в API.

## Запуск

Нужен Python 3.14 для t-строк. Команды выполняются из sign-language-translator.

```bash
cd sign-language-translator
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python -m uvicorn backend.main:app
```

В PowerShell для активации используй `.venv\Scripts\Activate.ps1`, для копирования настроек `Copy-Item .env.example .env`.
В Linux для MediaPipe может понадобиться системная библиотека libgles2.

Открой http://127.0.0.1:8000/docs. POST /predict принимает landmarks — список из 21 объекта с x, y, z в порядке MediaPipe. Передавай исходные координаты. Сервер сам нормализует их. При первом запросе SVC обучается на session_01. После изменения CSV или .env перезапусти сервер.

Запускай скрипты как модули. Тогда Python видит backend без правок sys.path.
Для запуска отдельного файла из IDE подключи .env к конфигурации запуска с рабочей папкой sign-language-translator. PYTHONPATH должен попасть в окружение до старта Python. Остальные настройки читает backend/config.py через python-dotenv.

## Сбор данных

Запусти `python -m test.hand`. Покажи одну руку. Для ASL нажимай маленькие латинские буквы. Выход — Shift+Q. Индекс камеры задаёт CAMERA_INDEX.

Для русской дактильной азбуки задай в .env LANGUAGE_CODE=rsl, SESSION_ID=session_01 и RSL_LETTER=А. Пробел сохраняет один пример в data/rsl_xyz.csv. При смене буквы измени RSL_LETTER и перезапусти сбор. Запиши несколько разных примеров каждой буквы. Для запуска SVC нужны хотя бы два класса. Для KNN нужно минимум пять обучающих примеров.

Повтори сбор тех же букв в другой сессии с SESSION_ID=session_02 для проверки. Для итогового теста отложи session_03. Скрипты ниже используют только первые две сессии.

В репозитории нет обучающих данных РЖЯ. Один кадр не передаёт движение, мимику и жесты двух рук. Используй только различимые статичные позы. Не заменяй латинские метки на кириллицу в старом CSV.

## Сравнение моделей

```bash
python -m ml.knn_model
python -m ml.rf_model
python -m ml.svc_model
```

RF при запуске перезаписывает random_forest.pkl для ASL или rsl_rf.pkl для РЖЯ в MODELS_DIR. Для экспериментов можно указать другую папку.

Подробнее о голосовании в [конспекте](ENSEMBLE.md).
