# FunPay AI Seller

SaaS-сервис «AI-продавец для FunPay» — автоматически отвечает покупателям 24/7 с помощью LLM, RAG по диалогам и контексту товаров.

## Быстрый старт

### 1. Запуск базы данных

```bash
docker-compose up -d
```

### 2. Backend

```bash
cd backend
cp ../.env.example .env
# Отредактируйте .env при необходимости
pip install -e "."
alembic upgrade head
uvicorn app.main:app --reload
```

Backend доступен на http://localhost:8000 (Swagger UI: http://localhost:8000/docs)

### 3. Worker

```bash
cd backend
python -m app.worker.run_worker
```

Если `FUNPAY_GOLDEN_KEY` не задан — worker работает в dry-run режиме.

### 4. Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend доступен на http://localhost:3000

## Стек

- **Backend**: Python 3.11+, FastAPI, SQLAlchemy 2.x, Alembic
- **Database**: PostgreSQL 15+ с pgvector
- **Worker**: Python process с FunPayAPI
- **LLM**: GigaChat (pluggable — легко заменить)
- **Frontend**: Next.js, TypeScript, shadcn/ui
- **Контейнеры**: Docker Compose

## Структура

```
├── backend/           # FastAPI backend + worker
│   ├── app/
│   │   ├── api/       # REST API роутеры
│   │   ├── core/      # config, security, crypto
│   │   ├── db/        # models, migrations
│   │   ├── funpay/    # FunPay integration
│   │   ├── llm/       # LLM providers
│   │   ├── rag/       # embeddings + retrieval
│   │   └── worker/    # multi-account worker
│   └── tests/
├── frontend/          # Next.js panel
├── docker-compose.yml
└── .env.example
```
