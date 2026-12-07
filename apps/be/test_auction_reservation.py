"""경매 수락 시 약속 저장 확인 (Firebase 경로, #103)

실행: (apps/be에서) python -m pytest test_auction_reservation.py
test_wanted.py의 FakeDb를 auction.db, product.db, chat.db, my.db에 주입해서 저장 내용을 확인한다.
"""

from datetime import datetime, timedelta

import pytest

from core import app
# 헤더의 url_for가 찾는 라우트를 모두 등록한다 (app.py와 같은 import)
from routes import auction, auth, chat, my, product, review, wanted  # noqa: F401
from test_wanted import FakeDb

client = app.test_client()

NAME = "에어팟 2세대"
MODULES = (auction, product, chat, my)


@pytest.fixture
def fake_db():
    """마감된 pending 경매 하나와 제안 두 개를 저장한 FakeDb를 주입한다."""
    originals = [module.db for module in MODULES]
    fake = FakeDb()
    end_at = (datetime.now().astimezone() - timedelta(hours=1)).isoformat(timespec="seconds")
    fake.store = {
        "products": {
            NAME: {"name": NAME, "kind": "bid", "seller": "seller", "sale_status": "sale", "address": "ECC",
                   "description": "설명", "created_at": "2026-12-01T10:00:00+09:00"},
        },
        "auctions": {
            NAME: {"product_name": NAME, "duration_days": 1, "end_at": end_at, "top_price": 30000,
                   "bid_count": 2, "decision": "pending"},
        },
        "bids": {
            NAME: {
                "-a": {"bidder": "buyer_a", "price": 25000, "created_at": "2026-12-01T11:00:00+09:00"},
                "-b": {"bidder": "buyer_b", "price": 30000, "created_at": "2026-12-01T12:00:00+09:00"},
            },
        },
    }
    for module in MODULES:
        module.db = fake
    yield fake
    for module, original in zip(MODULES, originals):
        module.db = original


def login(user_id):
    with client.session_transaction() as sess:
        sess["id"] = user_id


def test_accept_saves_confirmed_reservation(fake_db):
    login("seller")
    client.post("/auction/decide", data={"name": NAME, "decision": "accepted"})

    decided_at = fake_db.store["auctions"][NAME]["decided_at"]
    assert list(fake_db.store["reservations"].values()) == [{
        "product_name": NAME,
        "seller": "seller",
        "buyer": "buyer_b",
        "source": "auction",
        "place": None,
        "meet_at": None,
        "price": 30000,
        "state": "confirmed",
        "created_at": decided_at,
        "decided_at": decided_at,
    }]
    [room] = fake_db.store["chat_rooms"].values()
    assert (room["seller"], room["buyer"]) == ("seller", "buyer_b")
    [messages] = fake_db.store["chat_messages"].values()
    assert [message["kind"] for message in messages.values()] == ["system"]
    assert room["last_message"] == "판매자가 경매 제안을 수락했어요."

    # 낙찰자의 채팅방은 price가 없는 경매 상품도 약속 가격으로 표시한다
    login("buyer_b")
    response = client.get("/chat")
    assert response.status_code == 200
    assert "30,000원" in response.get_data(as_text=True)
    login("seller")

    # 저장한 약속으로 판매자가 거래 완료를 처리할 수 있다 (my_manage)
    response = client.post("/my/manage?name=" + NAME, data={"sale_status": "done", "description": "설명"})
    assert response.status_code == 302
    assert fake_db.store["products"][NAME]["sale_status"] == "done"
    assert [r["state"] for r in fake_db.store["reservations"].values()] == ["done"]


def test_reject_saves_no_reservation(fake_db):
    login("seller")
    client.post("/auction/decide", data={"name": NAME, "decision": "rejected"})
    assert "reservations" not in fake_db.store and "chat_rooms" not in fake_db.store
