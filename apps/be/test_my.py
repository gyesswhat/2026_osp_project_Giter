"""마이 라우트(my_index) 확인

실행: (apps/be에서) python -m pytest test_my.py
test_wanted.py의 FakeDb를 my.db에 주입해서 약속 카드의 채팅방 링크를 확인한다.
"""

import pytest

from core import app
# 헤더의 url_for가 찾는 라우트를 모두 등록한다 (app.py와 같은 import)
from routes import auction, auth, chat, my, product, review, wanted  # noqa: F401
from test_wanted import FakeDb

client = app.test_client()


@pytest.fixture(autouse=True)
def fake_db():
    original_db = my.db
    fake_db = FakeDb()
    my.db = fake_db
    fake_db.child("users").child("buyer").set({"email": "buyer@ewhain.net"})
    with client.session_transaction() as sess:
        sess["id"] = "buyer"
    yield fake_db
    my.db = original_db


def seed_deal(fake_db, product_name):
    fake_db.child("reservations").push({
        "product_name": product_name,
        "seller": "seller",
        "buyer": "buyer",
        "state": "confirmed",
        "price": 10000,
        "created_at": "2026-12-07T10:00:00+09:00",
    })


def seed_room(fake_db, product_name):
    result = fake_db.child("chat_rooms").push({
        "product_name": product_name,
        "seller": "seller",
        "buyer": "buyer",
    })
    return result["name"]


def test_deal_links_its_own_chat_room(fake_db):
    fridge_room = seed_room(fake_db, "미니 냉장고")
    keyboard_room = seed_room(fake_db, "키보드")
    seed_deal(fake_db, "미니 냉장고")

    html = client.get("/my").get_data(as_text=True)

    assert f"/chat?room_id={fridge_room}" in html
    assert f"/chat?room_id={keyboard_room}" not in html


def test_deal_without_room_hides_chat_link(fake_db):
    seed_deal(fake_db, "미니 냉장고")

    html = client.get("/my").get_data(as_text=True)

    assert "채팅 열기" not in html
