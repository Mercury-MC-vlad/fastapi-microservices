FastAPI microservices

В этом проекте сделаны два небольших сервиса на FastAPI. Первый нужен для работы с задачами, второй для создания коротких ссылок.

Для хранения информации используется SQLite. Также использовал Docker, чтобы можно было запускать сервисы в контейнерах.

Что находится в проекте

`todo-service` — сервис для задач.
`short-url-service` — сервис для коротких ссылок.
`README.md` — описание проекта.

Использованные технологии

Python
FastAPI
SQLAlchemy
SQLite
Docker

ToDo Service

Сервис позволяет работать со списком задач.

Что можно делать:

добавлять задачи
смотреть все задачи
получать задачу по ID
изменять задачу
удалять задачу

Основные адреса:
POST `/todos` Добавить задачу
GET `/todos` Показать все задачи
GET `/todos/{todo_id}` Найти задачу
PUT `/todos/{todo_id}` Изменить задачу
DELETE `/todos/{todo_id}` Удалить задачу

Запуск локально:

```bash
cd todo-service
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Документация находится здесь: http://127.0.0.1:8000/docs

Short URL Service

Этот сервис делает короткие ссылки из обычных длинных ссылок.

Возможности:

создание короткой ссылки
переход по короткой ссылке
просмотр всех ссылок
просмотр статистики переходов
удаление ссылки

Основные адреса:

POST `/shorten` Создать ссылку
GET `/urls` Показать все ссылки
GET `/{short_code}` Перейти по короткой ссылке
GET `/stats/{short_code}` Посмотреть статистику 
DELETE `/urls/{short_code}` Удалить ссылку 

Пример данных для создания ссылки:

```json
{
  "original_url": "https://example.com"
}
```

Запуск локально:

```bash
cd short-url-service
pip install -r requirements.txt
uvicorn main:app --reload --port 8001
```

Документация: http://127.0.0.1:8001/docs

Запуск через Docker

Для каждого сервиса есть свой Dockerfile.

ToDo

```bash
docker volume create todo_data
docker build -t todo-service:1.0 ./todo-service
docker run -d --name todo-container -p 8000:8000 -v todo_data:/app/data todo-service:1.0
```

Short URL

```bash
docker volume create short_url_data
docker build -t short-url-service:1.0 ./short-url-service
docker run -d --name short-url-container -p 8001:8001 -v short_url_data:/app/data short-url-service:1.0
```

Базы данных

У каждого сервиса своя база SQLite.

- У ToDo база находится в `data/todos.db`.
- У Short URL база находится в `data/short_urls.db`.

Для хранения данных используются Docker Volumes. Это нужно, чтобы данные не пропадали после удаления или пересоздания контейнера.

Docker Hub

Образы загружены в Docker Hub:

- [todo-service](https://hub.docker.com/r/mercurymcvlad/todo-service) — `mercurymcvlad/todo-service:1.0`
- [short-url-service](https://hub.docker.com/r/mercurymcvlad/short-url-service) — `mercurymcvlad/short-url-service:1.0`

Скачать образы можно командами:

```bash
docker pull mercurymcvlad/todo-service:1.0
docker pull mercurymcvlad/short-url-service:1.0
```
