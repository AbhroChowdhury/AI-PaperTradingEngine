import uuid
import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict


class TradeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    symbol: str
    side: str
    quantity: Decimal
    price: Decimal
    timestamp: datetime.datetime
