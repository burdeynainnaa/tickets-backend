# Eventify - Платформа для купівлі квитків на події

## 👥 Команда розробників
- Бурдейна Інна
- Матійцьо Вікторія
- Муратова Олександра

---

## 📖 Опис та бізнес-логіка сайту

**Eventify** - це вебсервіс для зручного пошуку, вибору місць та купівлі електронних квитків на культурні й концертно-розважальні заходи (концерти, стендапи, фестивалі, театральні вистави). Платформа допомагає відвідувачам швидко знаходити події, бронювати конкретні місця на інтерактивній схемі залу й отримувати квитки на пошту, а персоналу та адміністраторам - керувати подіями й валідувати QR-коди на вході.

### Основний функціонал та особливості проєкту:
- **Каталог та пошук подій:** головна сторінка зі списком заходів, пошуком за назвою, фільтрацією (за категорією, майданчиком, артистом, містом, датою, ціною).
- **Інтерактивна схема залу та бронювання місць:** візуальний вибір місць у залі із динамічним відображенням статусу (`AVAILABLE` / `RESERVED` на 15 хвилин / `SOLD`) та коефіцієнтами цін за категоріями (`Standard`, `VIP`, `Інклюзивне`).
- **Сторінки артистів та майданчиків:** окремі розділи виконавців і локацій із переліком усіх запланованих на них подій.
- **Авторизація та особистий кабінет:** реєстрація, вхід за JWT, редагування профілю, історія замовлень та перегляд придбаних квитків.
- **Кошик і оформлення замовлень:** додавання як вхідних квитків без місць, так і конкретних місць із залу, оформлення замовлення в один клік.
- **Генерація та валідація QR-кодів:** створення унікального `qr_token` для кожного квитка, завантаження PDF у кабінеті та сканування на вході персоналом.
- **Автоматична розсилка на Email:** надсилання PDF-квитків із QR-кодами на електронну пошту користувача одразу після оформлення замовлення.
- **Чат-бот підтримки в Discord:** інтеграція з ботом у Discord (перехід за посиланням із вебінтерфейсу) для швидких відповідей на часті запитання користувачів (FAQ щодо купівлі та повернення квитків, оплати, правил відвідування заходів тощо).

### Ролі користувачів:
- **Гість:** перегляд каталогу подій, артистів і майданчиків, пошук і фільтрація, перегляд схеми залу, реєстрація та вхід.
- **Авторизований користувач:** увесь функціонал Гостя, вибір місць на схемі залу, робота з кошиком та оформлення замовлень, отримання PDF-квитків на email, перегляд історії замовлень і завантаження PDF у кабінеті, редагування профілю.
- **Персонал / Контролер (`is_staff`):** валідація та погашення електронних квитків за QR-кодом на вході (`VALID` / `ALREADY_USED` / `INVALID`).
- **Адміністратор (`is_staff` / `is_superuser`):** повний доступ до керування подіями, артистами, майданчиками, залами та користувачами через API і Django Admin.

---

## 🔐 Аутентифікація, Авторизація та JWT

Для доступу до захищених ендпоінтів використовується **JWT (JSON Web Token)** механізм автентифікації. 

### Як передавати токен у заголовках (Headers):
Усі захищені запити вимагають наявності заголовка `Authorization` у такому форматі:
```http
Authorization: Bearer <ваш_access_token>
```

--- 

## ⚙️ Архітектура REST API

Усі запити та відповіді передаються у форматі **JSON**.

### 📌 Endpoint: Події (Events)
- **GET `/api/events`**
  - *Опис:* Отримати список усіх подій (підтримується пошук та фільтрація за категорією, артистом, майданчиком і датою).
  - *Response Status:* 200 OK
  - *Response Body:* 
    ```json
    [
      {
        "id": 3,
        "title": "Чуттєвий виступ Нікова",
        "description": "Ліричні треки та атмосферний вокал у затишному залі.",
        "price": "550.00",
        "date": "2026-11-04T19:00:00Z",
        "category": {
          "id": 1,
          "name": "Концерти"
        },
        "artist": {
          "id": 1,
          "name": "Ніков",
          "description": "Молодий український виконавець, автор чуттєвих треків.",
          "events": [
            {
              "id": 3,
              "title": "Чуттєвий виступ Нікова",
              "date": "2026-11-04T19:00:00Z",
              "price": "550.00"
            },
            {
              "id": 36,
              "title": "Молодіжний музичний марафон",
              "date": "2026-11-28T16:00:00Z",
              "price": "450.00"
            }
          ]
        },
        "venue": {
          "id": 5,
          "name": "Bel Etage",
          "description": "Затишний концертний зал у центрі міста.",
          "city": "Київ",
          "address": "вул. Шота Руставелі, 16а",
          "events": [
            {
              "id": 3,
              "title": "Чуттєвий виступ Нікова",
              "date": "2026-11-04T19:00:00Z",
              "price": "550.00"
            },
            {
              "id": 10,
              "title": "Акустичний концерт Wellboy",
              "date": "2026-11-21T19:00:00Z",
              "price": "600.00"
            },
            {
              "id": 20,
              "title": "Вечірній живий стендап",
              "date": "2026-11-27T19:00:00Z",
              "price": "400.00"
            },
            {
              "id": 24,
              "title": "Сучасна хореографічна вистава",
              "date": "2026-11-12T19:00:00Z",
              "price": "550.00"
            },
            {
              "id": 27,
              "title": "Поетичний вечір-вистава",
              "date": "2026-11-22T18:30:00Z",
              "price": "450.00"
            }
          ]
        }
      },
    ]
    ```

- **GET `/api/events/{id}`**
  - *Опис:* Отримати детальну інформацію про конкретну подію за її ID.
  - *Response Status:* 200 OK 
  - *Response Body:*
    ```json
    {
      "id": 1,
      "title": "Великий сольний концерт Океану Ельзи",
      "description": "Незабутнє шоу на головній арені країни з улюбленими хітами.",
      "price": "1200.00",
      "date": "2026-11-01T19:00:00Z",
      "category": {
        "id": 1,
        "name": "Концерти"
      },
      "artist": {
        "id": 12,
        "name": "Океан Ельзи",
        "description": "Головний рок-гурт країни на чолі з Святославом Вакарчуком.",
        "events": [
          {
            "id": 1,
            "title": "Великий сольний концерт Океану Ельзи",
            "date": "2026-11-01T19:00:00Z",
            "price": "1200.00"
          }
        ]
      },
      "venue": {
        "id": 1,
        "name": "Palace of Sports",
        "description": "Головна крита арена для масштабних концертів.",
        "city": "Київ",
        "address": "Спортивна площа, 1",
        "events": [
          {
            "id": 1,
            "title": "Великий сольний концерт Океану Ельзи",
            "date": "2026-11-01T19:00:00Z",
            "price": "1200.00"
          },
          {
            "id": 5,
            "title": "Масштабне шоу Дорофеєвої",
            "date": "2026-11-09T19:00:00Z",
            "price": "1100.00"
          },
          {
            "id": 51,
            "title": "Новий сольний концерт",
            "date": "2026-11-20T19:00:00Z",
            "price": "850.00"
          }
        ]
      }
    }
    ```

- **POST `/api/events`**
  - *Опис:* Додати нову подію.
  - *Request Body:*
    ```json
      {
        "title": "Новий сольний концерт",
        "description": "Презентація нового альбому",
        "price": 850.00,
        "date": "2026-11-20T19:00:00Z",
        "category_id": 1,
        "artist_id": 1,
        "venue_id": 1
      }
    ```
  - *Response Status:* 201 Created

- **PUT `/api/events/{id}`**
  - *Опис:* Оновити інформацію про подію.
  - *Request Body:* 
    ```json
    {
      "title": "сольний концерт",
      "description": "Презентація альбому",
      "price": 800.00,
      "date": "2026-11-20T19:00:00Z",
      "category_id": 1,
      "artist_id": 1,
      "venue_id": 1
    }
    ```
  - *Response Status:* 200 OK

- **DELETE `/api/events/{id}`**
  - *Опис:* Видалити подію.
  - *Response Status:* 204 No Content

---

### 📌 Endpoint: Артисти (Artists)
- **GET `/api/artists`** - отримати список усіх артистів. *(Status: 200 OK)*
- **GET `/api/artists/{id}`** - отримати деталі артиста та список його подій. *(Status: 200 OK)*
- **POST `/api/artists`** - додати нового артиста. *(Status: 201 Created)*
- **PUT `/api/artists/{id}`** - оновити дані артиста. *(Status: 200 OK)*
- **DELETE `/api/artists/{id}`** - видалити артиста. *(Status: 204 No Content)*

---

### 📌 Endpoint: Майданчики (Venues)
- **GET `/api/venues`** - отримати список усіх майданчиків. *(Status: 200 OK)*
- **GET `/api/venues/{id}`** - отримати деталі майданчика та події на ньому. *(Status: 200 OK)*
- **POST `/api/venues`** - додати новий майданчик. *(Status: 201 Created)*
- **PUT `/api/venues/{id}`** - оновити майданчик. *(Status: 200 OK)*
- **DELETE `/api/venues/{id}`** - видалити майданчик. *(Status: 204 No Content)*

---

### 📌 Endpoint: Схема залу та місця (Halls & Seats)
- **GET `/api/events/{id}/seats`** - oтримати карту місць для конкретної події з координатами (`x`, `y`), рядами, ціновими коефіцієнтами та актуальним статусом (`available`, `reserved`, `sold`).

### 📌 Endpoint: Реєстрація та авторизація (Auth)
- **POST `/api/auth/register`**
  - *Опис:* Реєстрація нового користувача з перевіркою валідації полів та збігу паролів.
  - *Request Body:* 
    ```json
    {
      "username": "viktoria",
      "first_name": "Вікторія",
      "email": "viktoria@example.com",
      "password": "Qwerty123!",
      "password_confirmation": "Qwerty123!"
    }
    ```
  - *Response Body:*
    ```json
    {
      "id": 4,
      "username": "viktoria",
      "first_name": "Вікторія",
      "last_name": "",
      "email": "viktoria@example.com"
    }
    ```
  - *Response Status:* 201 Created
- **POST `/api/auth/login`**
  - *Опис:* Авторизація користувача та отримання токенів.
  - *Request Body:* 
    ```json
    {
      "username": "viktoria",
      "password": "Qwerty123!"
    }
    ```
  - *Response Body:*
    ```json
    {
      "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoicmVmcmVzaCIsImV4cCI6MTc5Mzk5Mzk1NSwiaWF0IjoxNzkzOTA3NTU1LCJqdGkiOiI5NWQzZjAxNWM0OGU0Y2NiYjI4MjVmYmE3Y2Y3ZmJmMCIsInVzZXJfaWQiOjR9.3zP4X-P6EBlrXZQiJyrobKz3sKZ9_HP9on6FXxyA8Hg",
      "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzkzOTExMTU1LCJpYXQiOjE3OTM5MDc1NTUsImp0aSI6ImI0MTJhYThiYzgxNTRhNTJiYjMxMjgzNjgwYzYyYjY3IiwidXNlcl9pZCI6NH0.nQEXJRo8xuY4D0cbrVzTrxNxSGgcgoIN7f_fxJ91_Hc"
    }
    ```
  - *Response Status:* 200 OK 
- **POST `api/auth/token/refresh`**
  - *Опис:* Оновлення `access`-токена за допомогою `refresh`-токена.
  - *Request Body:* 
    ```json
    {
      "refresh": "<ваш_refresh_токен>"
    }
    ```
  - *Response Body:*
    ```json
    {
      "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzkzOTEyMTU5LCJpYXQiOjE3OTM5MDg1NTksImp0aSI6IjQ0ZWE5ZWQ2NGNlMjQ5NDdhMWU2OTA2Y2RmODg3OTI4IiwidXNlcl9pZCI6NH0.rDO8amDl267Zw4tHvDyhYiBDe7bR-5ajXwEC4l6On-Q"
    }
    ```
  - *Response Status:* 200 OK 

---

### 📌 Endpoint: Профіль (Users)
- **GET `/api/auth/users/{id}`**
  - *Опис:* Отримати профіль користувача за ID (вимагає авторизації).
  - *Headers:* `Authorization: Bearer <token>`
  - *Response Body:*
    ```json
    {
      "id": 4,
      "username": "viktoria",
      "first_name": "Вікторія",
      "last_name": "",
      "email": "viktoria@example.com"
    }
    ```
  - *Response Status:* 200 OK
- **PUT `/api/auth/users/{id}`**
  - *Опис:* Оновити дані профілю користувача (перевіряє, чи редагує користувач власний профіль).
  - *Headers:* `Authorization: Bearer <token>`
  - *Request Body:* 
    ```json
    {
      "username": "viktoria",
      "first_name": "Вікторія",
      "email": "vika@example.com"
    }
    ```
  - *Response Body:*
    ```json
    {
      "id": 4,
      "username": "viktoria",
      "first_name": "Вікторія",
      "last_name": "",
      "email": "vika@example.com"
    }
    ```
  - *Response Status:* 200 OK

---

### 📌 Endpoint: Кошик (Cart) 
- **GET `/api/cart`**
  - *Опис:* Переглянути позиції в кошику авторизованого користувача та час до завершення 15-хвилинного резерву.
  - *Headers:* `Authorization: Bearer <token>`
  - *Response Status:* 200 OK
- **POST `/api/cart`**
  - *Опис:* Додати місце/квиток у кошик із фіксацією тимчасового резерву (`reserved_until`).
  - *Headers:* `Authorization: Bearer <token>`
  - *Request Body:* `{"event_id": 50, "amount": 1, "seat_id": 2105}`
  - *Response Status:* 201 Created
  - *Response Body:*
    ```json
    {
    "id": 23,
    "user_id": 2,
    "event": {
        "id": 50,
        "title": "Грандіозна новорічна передноворічна тусовка",
        "date": "2026-12-12T21:00:00Z",
        "price": "1200.00"
    },
    "seat": {
        "id": 2105,
        "sector": "Партер",
        "row": 1,
        "number": 1,
        "x": 111,
        "y": 95,
        "category": "standard",
        "price": "1200.00",
        "status": "RESERVED",
        "is_available": false
    },
    "amount": 1
    }
    ```json
- **DELETE `/api/cart/{id}`**
  - *Опис:* Видалити позицію з кошика та звільнити місце (`available`).
  - *Headers:* `Authorization: Bearer <token>`
  - *Response Status:* 204 No Content

---

### 📌 Endpoint: Замовлення (Orders)
- **POST `/api/orders/`** - створити замовлення на основі кошика: переводить місця у статус `SOLD`, генерує квитки з QR-кодами та надсилає PDF-квитки на email користувача. *(201 Created)*
- **GET `/api/orders/`** - переглянути історію замовлень авторизованого користувача. *(200 OK)*

---

### 📌 Endpoint: Електронні квитки та верифікація (Tickets)
- **GET `/api/tickets/my/`** - отримати список усіх придбаних квитків поточного користувача. *(200 OK)*
- **GET `/api/tickets/{id}/qr/`** - завантажити QR-код квитка у форматі PNG. *(200 OK)*
- **GET `/api/tickets/{id}/pdf/`** - завантажити персональний PDF-квиток із QR-кодом. *(200 OK)*
- **POST `/api/tickets/verify/`** - перевірити та погасити квиток за QR-токеном на вході (`{"token": "<qr_token>"}`, доступно лише для `is_staff=True`). *(200 OK / 404 Not Found / 403 Forbidden)*

---

## 🛡️ Права доступу (Permissions)

У проєкті реалізовано надійне розмежування прав:
- **Публічні ендпоінти (`AllowAny`):** перегляд списків і деталей подій, артистів, майданчиків та схеми місць доступний усім відвідувачам (гостям).
- **Користувацькі ендпоінти (`IsAuthenticated`):** кошик, оформлення замовлень, перегляд власних квитків та завантаження PDF/QR доступні лише авторизованим користувачам.
- **Перевірка власності:** перегляд і редагування профілю та доступ до файлів квитків дозволені лише їхньому власнику.
- **Адміністративні та службові ендпоінти (`IsAdminUser` / `is_staff`):** операції створення (`POST`), редагування (`PUT`) та видалення (`DELETE`) ресурсів каталогу, а також верифікація QR-кодів на вході (`/api/tickets/verify/`) дозволені виключно персоналу та адміністраторам.
- **Статуси помилок доступу:**
  - `401 Unauthorized` - токен відсутній або протермінований.
  - `403 Forbidden` - недостатньо прав (ролі) для виконання дії або спроба доступу до чужих даних.
---

## 📝 Логування

У проєкті налаштовано логування (`LOGGING` у `config/settings.py`) з виводом у консоль:

| Рівень | Що логується |
|---|---|
| `DEBUG` | запити на читання (GET) |
| `INFO` | створення, оновлення та видалення об'єктів |
| `WARNING` | відмови (403), конфлікти при видаленні (409), помилки валідації |

Паролі, токени та інші чутливі дані в логи не потрапляють: логуються лише `id` користувачів і об'єктів та причини відмов.

---

## 🗃️ Схема бази даних

![Схема бази даних](images/Eventify_db_scheme.png)

---

## 🚀 Як запустити проєкт

Щоб розгорнути та запустити бекенд-частину проєкту локально на комп'ютері, виконайте такі кроки:

### 1. Клонування репозиторію
Склонуйте репозиторій через термінал:
```bash
git clone <посилання-на-репозиторій>
```

### 2. Створення та активація віртуального середовища

Створіть віртуальне середовище Python та активуйте його:

- **Windows**:
```bash
python -m venv .venv
.venv\Scripts\activate
```

- **macOS / Linux**:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Встановлення залежностей

Встановіть усі необхідні бібліотеки з файлу `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 4. Налаштування змінних середовища

Скопіюйте файл-приклад та створіть власний `.env`:

- **Windows**:
```bash
copy .env.example .env
```

- **macOS / Linux**:
```bash
cp .env.example .env
```

Згенеруйте новий секретний ключ і вставте його в `.env`:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

| Змінна | Опис | Приклад |
|---|---|---|
`SECRET_KEY` | Секретний ключ Django (унікальний для кожного середовища) | `your-secret-key` |
| `DEBUG` | Режим налагодження: `True` для розробки, `False` для продакшену | `True` |
| `ALLOWED_HOSTS` | Дозволені хости через кому, без пробілів | `localhost,127.0.0.1` |
| `EMAIL_BACKEND` | Бекенд відправки листів (SMTP або консольний для локальної перевірки) | `django.core.mail.backends.smtp.EmailBackend` |
| `EMAIL_HOST` | SMTP-сервер поштового провайдера | `smtp.gmail.com` |
| `EMAIL_PORT` | Порт SMTP-сервера | `587` |
| `EMAIL_USE_TLS` | Використання шифрування TLS | `True` |
| `EMAIL_HOST_USER` | Адреса електронної пошти відправника | `eventify@example.com` |
| `EMAIL_HOST_PASSWORD` | Пароль додатка (App Password) для SMTP | `your-app-password` |
| `DEFAULT_FROM_EMAIL` | Адреса відправника за замовчуванням | `Eventify <eventify@example.com>` |

> Файл `.env` містить секрети і додано до `.gitignore`, тому він не потрапляє в репозиторій. У репозиторії лежить лише `.env.example` із заглушками.

### 5. Запуск міграцій бази даних

Створіть структуру бази даних за допомогою міграцій Django:

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Запуск локального сервера

Запустіть сервер для розробки:

```bash
python manage.py runserver
```

Після цього бекенд буде доступний за адресою: `http://127.0.0.1:8000/`

---

## 🧪 Тестування

Тести написані з використанням `pytest`, `pytest-django` та фікстур. Покрито ресурс користувачів (реєстрація, профіль) та ресурси подій: позитивні й негативні сценарії (400, 401, 403, 404).

**Запуск усіх тестів:**

```bash
pytest
```

**Запуск тестів окремої апки:**

```bash
pytest users/tests
pytest backend/tests
pytest cart/tests
pytest orders/tests
pytest tickets/tests
```

### Покриття тестами

```bash
pytest --cov --cov-report=term-missing
```

---

## 📚 Документація API (OpenAPI)

Документація генерується автоматично за допомогою `drf-spectacular`. Після запуску сервера вона доступна за адресами:

- **Swagger UI:** http://127.0.0.1:8000/api/docs/
- **ReDoc:** http://127.0.0.1:8000/api/redoc/
- **OpenAPI-схема:** http://127.0.0.1:8000/api/schema/

Щоб отримати схему у вигляді файлу:

```bash
python manage.py spectacular --file schema.yml
```

Для перевірки захищених ендпоінтів у Swagger UI натисніть **Authorize** і вставте access-токен, отриманий через `POST /api/auth/login/`.

---

### 📮 Postman-колекція
Готова колекція запитів для тестування всіх ендпоінтів доступна у файлі `postman/eventify.postman_collection.json`.

Щоб скористатися нею, відкрийте Postman → **Import** → перетягніть файл із папки `postman/`.