"""채팅 메시지 저장(chat_room POST, reservation_decide 시스템 메시지) 확인

실행: (apps/be에서) python -m pytest test_chat.py
test_wanted.py의 FakeDb를 chat.db와 my.db에 주입해서 채팅방의 last_message, last_at을 확인한다.
"""

import pytest

from core import app
# 헤더의 url_for가 찾는 라우트를 모두 등록한다 (app.py와 같은 import)
from routes import auction, auth, chat, my, product, review, wanted  # noqa: F401
from test_wanted import FakeDb

client = app.test_client()


@pytest.fixture(autouse=True)
def fake_db():
    original_dbs = (chat.db, my.db)
    fake_db = FakeDb()
    chat.db = my.db = fake_db
    fake_db.child("chat_rooms").child("room1").set({
        "product_name": "미니 냉장고",
        "seller": "seller",
        "buyer": "buyer",
        "last_message": None,
        "last_at": None,
    })
    yield fake_db
    chat.db, my.db = original_dbs


def login(user_id):
    with client.session_transaction() as sess:
        sess["id"] = user_id


def test_user_message_updates_last_message(fake_db):
    login("buyer")

    client.post("/chat", data={"room_id": "room1", "text": "안녕하세요"})

    room = fake_db.store["chat_rooms"]["room1"]
    assert room["last_message"] == "안녕하세요"
    assert room["last_at"] is not None


def test_accept_system_message_updates_last_message(fake_db):
    fake_db.child("reservations").child("r1").set({
        "product_name": "미니 냉장고",
        "seller": "seller",
        "buyer": "buyer",
        "state": "pending",
    })
    login("seller")

    client.post("/reservation/decide", data={"reservation_id": "r1", "decision": "accepted"})

    room = fake_db.store["chat_rooms"]["room1"]
    messages = list(fake_db.store["chat_messages"]["room1"].values())
    assert room["last_message"] == "판매자가 약속을 수락했어요."
    assert room["last_at"] == messages[0]["created_at"]
