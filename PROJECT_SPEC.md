# FunPay AI Seller — Спецификация проекта

## Executive Summary

SaaS-сервис «AI-продавец для FunPay», который автоматически отвечает покупателям 24/7 без участия продавца. Система читает контекст товара, анализирует историю диалогов и генерирует релевантные ответы с помощью LLM. Бизнес-модель: подписка для продавцов FunPay.

---

## 0) Проблема и цели

### Проблема
Продавцы FunPay вынуждены постоянно быть на телефоне и отвечать покупателям максимально быстро. Это отнимает время и не масштабируется — невозможно быть 24/7 онлайн.

### Решение
AI-бот, который автоматически отвечает на сообщения покупателей, читая контекст товара и предыдущие диалоги. В отличие от обычных ботов с командами — полноценный ИИ-ответ.

### Бизнес-модель
- **SaaS-сервис по подписке** — продавцы регистрируются, подключают свой аккаунт FunPay и получают автоответчик.
- Мультиаккаунтность — **ядро MVP**, а не будущее развитие.
- Прототип для дальнейшего расширения на другие платформы (пока фокус на FunPay).

### Критерии успеха MVP
| Метрика | Целевое значение |
|---|---|
| Доступность | 24/7 |
| Время ответа | < 10 секунд |
| Автоответ без эскалации | 90% сообщений |
| Количество продавцов (тест) | 2 |

---

## 1) Пользователи и роли

### Роли

| Роль | Описание | Доступ |
|---|---|---|
| **Суперадмин** | Владелец платформы | Видит все данные всех продавцов, управляет системой |
| **Продавец** | Клиент SaaS | Видит только свои диалоги, настройки, статистику |

### Пользовательский путь

**Регистрация продавца (самосервис):**
1. Продавец заходит на сайт → регистрация (email + пароль, **без верификации email** на MVP)
2. Вводит `golden_key` и `user_agent` своего FunPay-аккаунта
3. Система проверяет подключение → статус "подключён"
4. Бот начинает автоматически отвечать на сообщения

**Эскалация на продавца:**
- Если покупатель задаёт нестандартный вопрос, на который бот не может уверенно ответить → бот НЕ отвечает, вместо этого отправляет **уведомление в панель** продавца
- В будущем: уведомления через Telegram / другие мессенджеры

**Ручное управление:**
- Нет кнопки "пауза автоответа" — если нужно ответить вручную, продавец просто отвечает через FunPay, бот не пересылает собственные сообщения

---

## 2) Ограничения и принципы безопасности

1. Сервис работает **только с аккаунтом, ключ которого ввёл пользователь**. Никаких функций для получения чужих куков/доступов.
2. Секреты (`golden_key`, токены LLM) **не логировать**, хранить в БД **зашифрованными** (Fernet).
3. **Policy-фильтр** (минимальный):
   - запрещать генерацию/отправку контактных данных и призывов "уйти в Telegram/Discord/телефон"
   - запрещать призыв к оплате/передаче товара вне FunPay
   - если покупатель просит запрещённое — отвечать нейтральной формулировкой
4. **Rate limiting**: не более X автоответов в минуту, анти-петля (не отвечать на собственные сообщения).
5. **Изоляция данных**: каждый продавец видит только свои данные. Суперадмин видит всё.

---

## 3) Технологии (стек)

### Backend
- Python 3.11+
- FastAPI + Uvicorn
- SQLAlchemy 2.x + Alembic
- Postgres 15+ + расширение **pgvector**
- Redis (опционально) — в MVP можно без него
- Логирование: structlog или стандартный logging (JSON)

### Worker
- Отдельный процесс Python, который:
  - подключается к FunPay через **FunPayAPI**
  - слушает события `Runner.listen()`
  - вызывает LLM
  - отправляет ответы обратно в FunPay
  - пишет всё в Postgres
- **Архитектура**: на MVP — один процесс обслуживает 2 аккаунта (по потоку/таске на аккаунт)

### Frontend (панель)
- Next.js (React) + TypeScript
- UI: shadcn/ui или минимальный tailwind
- Авторизация: через backend (JWT в httpOnly cookie)

### LLM
- **Pluggable-архитектура**: интерфейс `LLMProvider`, чтобы в будущем легко подключить другую модель
- На MVP: **GigaChat** (через API/SDK)
- Fallback: `MockProvider` для локальных тестов

### Embeddings (для RAG)
- В MVP: локальный embedding provider (sentence-transformers) или заглушка
- Хранение эмбеддингов: pgvector

### Хостинг
- MVP: **локально** (ноутбук/десктоп)
- Продакшн: **Yandex Cloud** (или аналогичный)

---

## 4) Архитектура (высокоуровневая)

```mermaid
graph TB
    subgraph "Frontend (Next.js)"
        A[Панель Суперадмина]
        B[Панель Продавца]
    end

    subgraph "Backend (FastAPI)"
        C[Auth API]
        D[Settings API]
        E[Dialogs API]
        F[Analytics API]
        G[Notifications API]
    end

    subgraph "Worker Process"
        H[FunPay Listener - Account 1]
        I[FunPay Listener - Account 2]
        J[RAG Pipeline]
        K[LLM Provider]
        L[Policy Filter]
    end

    subgraph "Storage"
        M[(Postgres + pgvector)]
    end

    subgraph "External"
        N[FunPay API]
        O[GigaChat API]
    end

    A & B --> C & D & E & F & G
    C & D & E & F & G --> M
    H & I --> N
    H & I --> J --> K --> O
    K --> L --> H & I
    J --> M
```

### Компоненты:

1. **API (FastAPI)**
   - auth (регистрация/логин, суперадмин + продавцы)
   - управление FunPay-сессией (golden_key, user-agent)
   - CRUD настроек бота
   - просмотр диалогов/сообщений
   - аналитика
   - уведомления (эскалация)
   - health/status воркера

2. **Worker (python process)**
   - Обслуживает несколько аккаунтов параллельно
   - Для каждого аккаунта:
     - инициализирует FunPayAPI `Account(golden_key).get()`
     - запускает `Runner(acc)`
     - цикл `for event in runner.listen(requests_delay=N): ...`
   - На событие NEW_MESSAGE:
     - сохраняет сообщение в БД
     - подтягивает контекст лота/чата
     - делает retrieval похожих диалогов (pgvector)
     - оценивает уверенность — если низкая → эскалация (уведомление продавцу)
     - генерирует ответ через LLM
     - прогоняет ответ через policy-фильтр
     - отправляет ответ в FunPay
     - сохраняет "bot_message" в БД и метрики

3. **Web (Next.js)**
   - Страницы с разделением по ролям (суперадмин / продавец)

---

## 5) Репозиторий: структура

```
funpay-ai-seller/
  backend/
    app/
      main.py
      core/
        config.py
        security.py
        crypto.py
        logging.py
      db/
        base.py
        session.py
        models/
          user.py              # + поле role (superadmin/seller)
          funpay_account.py
          chat.py
          message.py
          lot.py
          llm_run.py
          setting.py
          notification.py      # [NEW] уведомления об эскалации
          subscription.py      # [NEW] подписка (заглушка на MVP)
        migrations/            # alembic
      funpay/
        client.py              # обёртка над FunPayAPI
        sync.py                # первичная синхронизация чатов/лотов
        parsers.py             # парсинг ссылок/ID лотов
      rag/
        embeddings.py          # embedding provider интерфейс + реализация
        retrieve.py            # поиск похожих сообщений/диалогов
      llm/
        provider.py            # LLMProvider интерфейс (pluggable)
        gigachat.py            # реализация GigaChat
        mock.py                # MockProvider для тестов
        prompts.py             # шаблоны промптов
        policy.py              # фильтр/санитайзер ответа
      worker/
        run_worker.py          # entrypoint
        manager.py             # [NEW] управление несколькими аккаунтами
        handlers.py            # обработчики событий FunPay
        escalation.py          # [NEW] логика эскалации
        scheduler.py           # периодические задачи
      api/
        deps.py
        routers/
          auth.py              # регистрация + логин
          funpay.py
          dialogs.py
          settings.py
          analytics.py
          worker.py
          notifications.py     # [NEW]
    pyproject.toml
    alembic.ini
    Dockerfile (опционально)
  frontend/
    app/                       # Next.js App Router
      layout.tsx
      page.tsx
      login/
      register/                # [NEW] самосервис регистрация
      dashboard/
      dialogs/
      settings/
      analytics/
      notifications/           # [NEW] страница уведомлений
    components/
    lib/
      api.ts                   # клиент к backend
      auth.ts
    next.config.js
    package.json
  docker-compose.yml           # postgres (+ optional redis)
  .env.example
  README.md
```

---

## 6) База данных (Postgres + pgvector)

### Расширения
- `pgvector` включить миграцией.

### Таблицы

**users**
- id (uuid)
- email (unique)
- password_hash
- role (enum: **superadmin** / **seller**) ← [NEW]
- created_at

**subscriptions** ← [NEW] (заглушка на MVP)
- id (uuid)
- user_id (fk users)
- plan (enum: free / basic / pro) — на MVP только одно значение
- status (enum: active / expired / cancelled)
- expires_at (nullable)
- created_at

**funpay_accounts**
- id (uuid)
- owner_user_id (fk users)
- username (nullable)
- user_agent (text)
- golden_key_encrypted (text) ← шифруем Fernet
- status (enum: active / invalid)
- last_connected_at

**chats**
- id (uuid)
- funpay_chat_id (text unique)
- funpay_account_id (fk)
- title / counterparty_name (text)
- looking_link (text nullable)
- looking_text (text nullable)
- last_message_at
- created_at

**lots**
- id (uuid)
- funpay_lot_id (text unique)
- funpay_account_id (fk)
- title
- description
- price
- currency
- raw_json (jsonb)
- updated_at

**messages**
- id (uuid)
- chat_id (fk)
- funpay_message_id (text unique)
- direction (enum: inbound / outbound)
- author_id (text)
- text (text)
- created_at
- embedding (vector(N)) ← pgvector
- meta (jsonb)

**llm_runs**
- id (uuid)
- message_id (fk messages)
- model_name
- prompt_tokens (int nullable)
- completion_tokens (int nullable)
- latency_ms (int nullable)
- policy_flags (jsonb)
- created_at

**settings**
- id (uuid)
- funpay_account_id (fk)
- autopilot_enabled (bool, default true)
- requests_delay_sec (int, default 4)
- max_reply_len (int, default 600)
- tone (text) — стиль общения
- forbidden_patterns (jsonb) — список запретов
- confidence_threshold (float, default 0.7) ← [NEW] порог уверенности для эскалации
- updated_at

**notifications** ← [NEW]
- id (uuid)
- user_id (fk users)
- type (enum: escalation / system / info)
- title (text)
- body (text)
- chat_id (fk chats, nullable) — ссылка на чат для быстрого перехода
- is_read (bool, default false)
- created_at

---

## 7) Интеграция с FunPay (через FunPayAPI)

### Библиотека
Использовать **FunPayAPI** (как в экосистеме FunPay Cardinal).

### Подключение
- В панели продавец вводит:
  - `FUNPAY_GOLDEN_KEY`
  - `FUNPAY_USER_AGENT`
- Worker:
  - `acc = Account(golden_key).get()`
  - `runner = Runner(acc)`
  - `for event in runner.listen(requests_delay=settings.requests_delay_sec): ...`

### Мультиаккаунтность (Worker Manager)
- Worker запускает **по одному listener на каждый активный FunPay-аккаунт**
- На MVP (2 аккаунта): asyncio tasks или threading
- `WorkerManager` отвечает за:
  - загрузку всех активных аккаунтов из БД при старте
  - запуск/остановку listener-ов
  - переподключение при ошибках

### Обработка событий
- NEW_MESSAGE:
  - если `event.message.author_id == acc.id` → игнор (это мы)
  - иначе:
    - persist inbound message
    - retrieve контекст чата/лота
    - retrieve похожие кейсы
    - оценить уверенность → если ниже порога → эскалация (notification) + не отвечать
    - generate reply → policy sanitize → send_message
    - save outbound + llm_run metrics

### Синхронизация диалогов
- Периодически (раз в 10 минут): обновить список чатов и подтянуть историю

### Контекст лота
- Использовать `Chat.looking_link / looking_text` как указатель
- Функция `parse_lot_id(looking_link: str) -> Optional[str]` (заглушка с TODO)

---

## 8) RAG по диалогам

### Цель
Бот "помнит", как в похожих ситуациях отвечали раньше.

### Индексация
- Для каждого `message` считаем embedding → сохраняем в `messages.embedding`.

### Retrieval стратегия (MVP)
На новое inbound сообщение:
1. Считаем embedding `q`
2. Ищем top-K похожих **inbound** сообщений (косинусная близость):
   - фильтр по тому же аккаунту
   - исключить текущий message_id
3. Для найденных K подтягиваем:
   - 1–3 последующих outbound сообщения
   - короткий контекст (пара предыдущих сообщений)

### Формирование контекста для LLM
- `RecentChatContext`: последние N сообщений текущего чата
- `LotContext`: данные лота (если есть)
- `SimilarCases`: 3–5 кейсов "покупатель → продавец"
- `BotSettings`: тон, ограничения, длина

---

## 9) LLM слой + промпты

### Pluggable-архитектура
```python
class LLMProvider(ABC):
    async def generate_reply(self, input: GenerateInput) -> GenerateOutput: ...
```

Реализации:
- `GigaChatProvider` — основной
- `MockProvider` — для тестов (возвращает шаблонный ответ)
- В будущем: любой другой провайдер (YandexGPT, OpenAI, etc.)

### GenerateInput (Pydantic)
- `chat_history: list[{role, text, ts}]`
- `lot_context: {title, description, price, ...} | null`
- `similar_cases: list[{buyer_text, seller_reply}]`
- `settings: {tone, max_reply_len, ...}`
- `language = "ru"`

### Prompt template
**System:**
- Ты продавец на FunPay.
- Отвечай кратко, дружелюбно, по делу.
- Не выдавай контакты и не уводи общение из FunPay.
- Не предлагай оплату/сделку вне FunPay.
- Если не хватает данных — задай 1–2 уточняющих вопроса.
- Всегда веди к следующему шагу (оформление заказа/уточнение деталей).
- Если не уверен в ответе — ответь `[ESCALATE]`.

**User:**
- Лот: ...
- История: ...
- Похожие кейсы: ...
- Напиши ответ.

### Логика эскалации
- Если LLM возвращает `[ESCALATE]` в ответе → не отправлять, создать **notification** продавцу
- Если confidence ниже порога → эскалация

### Policy filter (policy.py)
- `validate_and_sanitize(reply: str) -> (reply: str, flags: dict)`
- Вырезать контакты/паттерны (tg, discord, телефон, "напиши в")
- Если нашли — заменить на безопасную фразу

---

## 10) Backend API (FastAPI)

### Auth
- POST `/api/auth/register` — **открытая регистрация** (самосервис, без верификации email)
- POST `/api/auth/login` → JWT в httpOnly cookie
- POST `/api/auth/logout`
- GET `/api/auth/me`

### FunPay account
- POST `/api/funpay/account` — создать/обновить golden_key + user_agent
- GET `/api/funpay/account`
- POST `/api/funpay/test-connection` — проверка: Account(token).get()

### Settings
- GET `/api/settings`
- PUT `/api/settings` (autopilot, requests_delay, тон, запреты, confidence_threshold)

### Dialogs
- GET `/api/dialogs` — список чатов (фильтр по owner)
- GET `/api/dialogs/{chat_id}` — сообщения
- POST `/api/dialogs/{chat_id}/send` — ручная отправка (для тестов)

### Notifications ← [NEW]
- GET `/api/notifications` — список уведомлений (непрочитанные первыми)
- PUT `/api/notifications/{id}/read` — отметить прочитанным
- GET `/api/notifications/unread-count` — счётчик для badge

### Analytics
- GET `/api/analytics/overview`
  - messages_inbound_count (24h/7d)
  - messages_outbound_count
  - avg_reply_latency_ms
  - escalation_count
  - worker_status

### Worker status
- GET `/api/worker/status`

### Admin-only (суперадмин)
- GET `/api/admin/users` — список всех продавцов
- GET `/api/admin/users/{id}/dialogs` — диалоги конкретного продавца
- GET `/api/admin/stats` — общая статистика платформы

---

## 11) Панель (Next.js)

### Страницы продавца:

| Страница | Описание |
|---|---|
| `/login` | Вход |
| `/register` | Регистрация (самосервис) |
| `/dashboard` | Статус бота, входящие/исходящие за 24ч, непрочитанные уведомления |
| `/dialogs` | Список чатов, фильтр, поиск |
| `/dialogs/[id]` | Лента сообщений |
| `/settings` | golden_key, autopilot, тон, ограничения |
| `/notifications` | Уведомления об эскалациях |

### Страницы суперадмина (дополнительно):

| Страница | Описание |
|---|---|
| `/admin/users` | Список всех продавцов и их аккаунтов |
| `/admin/users/[id]` | Детали продавца, его диалоги |
| `/admin/stats` | Общая статистика платформы |

Frontend общается только с backend API, никаких прямых секретов в браузер.

---

## 12) Локальный запуск

### docker-compose.yml
- postgres (порт 5432) с pgvector
- (опц.) redis

### Команды
**Backend:**
```bash
cd backend
cp ../.env.example .env
poetry install  # или pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

**Worker:**
```bash
cd backend
python -m app.worker.run_worker
```

**Frontend:**
```bash
cd frontend
npm i
npm run dev
```

---

## 13) .env.example

```env
DATABASE_URL=postgresql+psycopg://user:pass@localhost:5432/funpay_ai
JWT_SECRET=change-me
ENCRYPTION_KEY=...              # Fernet key
GIGACHAT_API_KEY=...
GIGACHAT_MODEL=...
EMBEDDINGS_PROVIDER=local|mock
EMBEDDINGS_DIM=384
LOG_LEVEL=INFO
```

---

## 14) Worker: ключевой алгоритм

```
WorkerManager:
1) Загрузить все активные FunPay-аккаунты из БД
2) Для каждого аккаунта запустить listener (asyncio task):
   a) Проверить соединение Account(token).get()
   b) Запустить Runner(acc)
   c) Для каждого event:
      - if NEW_MESSAGE and author != acc.id:
        - save inbound message
        - ensure chat record exists
        - sync lot context if possible
        - build RAG context (embed → retrieve similar → fetch replies)
        - evaluate confidence
        - if confidence < threshold:
            → create notification (escalation)
            → skip reply
        - else:
            → call LLM
            → if response contains [ESCALATE] → notify, skip
            → policy sanitize
            → send_message
            → save outbound + llm_run metrics
3) Переподключать listener при ошибках
```

**Дедупликация:**
- unique constraint на `funpay_message_id`

**Антиспам:**
- не отвечать чаще чем 1 раз в X секунд в один chat_id
- если LLM упал — не отправлять, только логировать

---

## 15) Acceptance (что должно быть "готово")

- [ ] Репозиторий собирается и запускается локально
- [ ] Есть миграции alembic + pgvector
- [ ] Регистрация и логин работают (два роли: superadmin, seller)
- [ ] Продавец может подключить FunPay-аккаунт
- [ ] Worker запускается и обслуживает несколько аккаунтов
- [ ] Worker обрабатывает NEW_MESSAGE (с заглушками embeddings/LLM)
- [ ] Эскалация: при низкой уверенности создаётся notification
- [ ] Панель: регистрация, логин, dashboard, dialogs, settings, notifications
- [ ] Изоляция данных: продавец видит только свои данные
- [ ] Policy filter блокирует запрещённые паттерны

---

## 16) Out of Scope (не в MVP)

- Верификация email
- Интеграция с платёжной системой (подписки — заглушка)
- Алерты/мониторинг для суперадмина
- Детальные логи worker'а в панели
- Уведомления через Telegram / мессенджеры
- Мультиплатформенность (другие маркетплейсы)
- Интенты/классификатор сообщений
- Экспорт датасетов для дообучения

---

## 17) План развития (после MVP)

1. Верификация email + восстановление пароля
2. Интеграция с платёжной системой (ЮKassa / CloudPayments)
3. Уведомления через Telegram-бот
4. Реальный embeddings provider + полноценный retrieval
5. Интенты/классификатор сообщений (FAQ / торг / сроки / гарантия / конфликт)
6. "Safe autopilot": автопост только на разрешённые категории
7. Мониторинг и алерты для суперадмина
8. Экспорт датасета диалогов для дообучения своей модели
9. Расширение на другие платформы

---

## 18) Findings из Discovery Interview

### Ключевые решения, принятые в ходе интервью:

| # | Вопрос | Решение | Влияние на архитектуру |
|---|---|---|---|
| 1 | Мультиаккаунтность | Ядро MVP (SaaS), не будущее | WorkerManager, роли, изоляция данных |
| 2 | Регистрация | Самосервис, без email verification | Открытый `/register` endpoint |
| 3 | Монетизация | Подписка (заглушка на MVP) | Таблица `subscriptions` |
| 4 | Перехват управления | Не нужен — эскалация при неуверенности | Система уведомлений |
| 5 | Время ответа | < 10 секунд допустимо | Не нужна агрессивная оптимизация |
| 6 | LLM провайдер | Pluggable (GigaChat первый) | Интерфейс `LLMProvider` |
| 7 | Уведомления | В панели (MVP), позже мессенджеры | Таблица `notifications`, API |
| 8 | Хостинг | Локально → Yandex Cloud | Docker-ready архитектура |
| 9 | Мониторинг | Не нужен на MVP | — |
| 10 | Нагрузка | ~200 msgs/day (2 продавца) | Один worker process достаточно |
