## Проект FOODGRAM
Нарпавлен на создание коммьюнити поваров-самоучек, которые публикуют свои рецепты и делятся ими с другими участниками портала.
Пользователи могут опубликовывать рецепты, следить за авторами, управлять собственным профилем и формировать корзун для покупок.
+ Домен проекта: https://duckfoodgram.duckdns.org/

## Основные роли и уровни доступа

### Для администраторов:
+ Полный доступ

### Для авторизованных пользователей:
+ Доступна главная страница.
+ Доступна страница другого пользователя.
+ Доступна страница отдельного рецепта.
+ Доступна страница «Мои подписки»:
+ Доступна страница «Избранное»:
+ Доступна страница «Список покупок»:
+ Доступна страница «Создать рецепт»:
+ Доступна возможность изменить пароль.
+ Доступна возможность изменить/удалить изображение профиля.
+ Доступна возможность выйти из системы.

### Для неавторизованных пользователей:
+ Доступна главная страница.
+ Доступна страница отдельного рецепта.
+ Доступна страница любого пользователя.
+ Доступна и работает форма входа.
+ Доступна и работает форма регистрации.

## Стек технологий
+ Python
+ Django
+ Django REST Framework
+ Djoser
+ Docker
+ PostgreSQL


## Как запустить проект
### Клонировать репозиторий
```
https://github.com/log-msmir/foodgram.git
```
### Установить docker для своей операционной системы
```
https://www.docker.com/products/docker-desktop/
```
### В директории foodgram запустить сборку контейнеров
```
docker-compose up -d
```
### Создать суперпользователя
```
docker-compose exec backend python manage.py createsuperuser
```
### Заполненить БД тестовыми данными
```
docker-compose exec backend python manage.py import_csv
```
### Перейти на ресурс
```
http://127.0.0.1:9999/
```

## Техническое описание проекта Foodgram
У проекта есть документация со всеми эндпоинтами по адресу: http://127.0.0.1:9999/api/docs/

## Пример запросов и ответов
### Регистрация пользователя
**POST**  http://127.0.0.1:9999/api/users/
#### Request
```
{
    "email": "vpupkin@yandex.ru",
    "username": "vasya.pupkin",
    "first_name": "Вася",
    "last_name": "Иванов",
    "password": "Qwerty123"
}
```
#### Response
```
{
    "email": "vpupkin@yandex.ru",
    "id": 0,
    "username": "vasya.pupkin",
    "first_name": "Вася",
    "last_name": "Иванов"
}
```
### Список рецептов
**GET** http://127.0.0.1:9999/api/recipes/
#### Response
```
{
  "count": 123,
  "next": "http://foodgram.example.org/api/recipes/?page=4",
  "previous": "http://foodgram.example.org/api/recipes/?page=2",
  "results": [
    {
      "id": 0,
      "tags": [
        {
          "id": 0,
          "name": "Завтрак",
          "slug": "breakfast"
        }
      ],
      "author": {
        "email": "user@example.com",
        "id": 0,
        "username": "string",
        "first_name": "Вася",
        "last_name": "Иванов",
        "is_subscribed": false,
        "avatar": "http://foodgram.example.org/media/users/image.png"
      },
      "ingredients": [
        {
          "id": 0,
          "name": "Картофель отварной",
          "measurement_unit": "г",
          "amount": 1
        }
      ],
      "is_favorited": true,
      "is_in_shopping_cart": true,
      "name": "string",
      "image": "http://foodgram.example.org/media/recipes/images/image.png",
      "text": "string",
      "cooking_time": 1
    }
  ]
}
```
# Авторство
+ **Михаил Смирнов** [log-msmir](https://github.com/log-msmir)