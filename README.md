# AI-ASL-Translator
## Запуск бэкенда

Из корня репозитория в активном окружении Python 3.11+:

```bash
cd sign-language-translator
python -m pip install -r requirements.txt
python -m ml.svc_model
python -m uvicorn backend.main:app
```

Обучение сохраняет SVC и StandardScaler в `models/svc.joblib`. После обновления
датасета или зависимостей переобучи модель и перезапусти сервер.

Документация API доступна на [localhost:8000/docs](http://127.0.0.1:8000/docs).
`GET /health` проверяет, что сервер запущен. Для `POST /predict` отправь JSON
с полем `landmarks`: это ровно 21 точка **одной** руки в порядке MediaPipe.
У каждой точки должны быть числовые поля `x`, `y`, `z`. Передавай координаты
MediaPipe как есть. Сервер нормализует их и возвращает JSON вида `{"label":"B"}`.
