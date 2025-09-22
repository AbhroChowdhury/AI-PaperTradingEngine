# AI Paper Trading Engine

This project is a simple paper trading engine built with FastAPI, SQLAlchemy, and Alembic.

## Demo Flow

1.  **Start API:**

    ```bash
    source .venv/bin/activate && uvicorn app.main:app --reload
    ```

2.  **Seed price:**

    ```bash
    curl -X POST localhost:8000/api/price/seed -H 'Content-Type: application/json' -d '{"symbol":"AAPL","price":"190.00"}'
    ```

3.  **Place BUY:**

    ```bash
    curl -X POST localhost:8000/api/trades -H 'Content-Type: application/json' -d '{"user_id":"<demo-uuid>","symbol":"AAPL","side":"BUY","qty":"5"}'
    ```

4.  **View portfolio:**

    ```bash
    curl 'localhost:8000/api/portfolio?user_id=<demo-uuid>'
    ```

5.  **Get advice:**
    ```bash
    curl 'localhost:8000/api/advice?last_trade_id=1'
    ```
