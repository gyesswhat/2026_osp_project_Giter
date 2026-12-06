"""메일 인증 유효 시간(auth_verify_code, auth_signup) 확인

실행: (apps/be에서) python -m pytest test_auth.py
auth.datetime을 FakeClock으로 바꿔 현재 시각을 지정하고, auth.db에 FakeDb를 주입한다.
"""

from datetime import datetime, timedelta, timezone

import pytest

from core import app
# 헤더의 url_for가 찾는 라우트를 모두 등록한다 (app.py와 같은 import)
from routes import auction, auth, chat, my, product, review, wanted  # noqa: F401

client = app.test_client()

EMAIL = "tester@ewhain.net"
START = datetime(2026, 12, 4, 12, 0, tzinfo=timezone.utc)


class FakeClock(datetime):
    """auth.py의 datetime.now()가 current를 반환하게 한다."""

    current = START

    @classmethod
    def now(cls, tz=None):
        return cls.current


class FakeSnapshot:
    def __init__(self, value):
        self._value = value

    def val(self):
        return self._value


class FakeDb:
    """auth.py가 사용하는 users 경로의 get()/set()만 에뮬레이션한다."""

    def __init__(self):
        self.users = {}
        self.path = []

    def child(self, key):
        self.path.append(str(key))
        return self

    def get(self):
        path, self.path = self.path, []
        if path == ["users"]:
            return FakeSnapshot(self.users)
        return FakeSnapshot(self.users.get(path[1]))

    def set(self, value):
        path, self.path = self.path, []
        self.users[path[1]] = value


@pytest.fixture(autouse=True)
def fake_env():
    original_db = auth.db
    original_datetime = auth.datetime
    fake_db = FakeDb()
    auth.db = fake_db
    auth.datetime = FakeClock
    FakeClock.current = START
    with client.session_transaction() as sess:
        sess.clear()
    yield fake_db
    auth.db = original_db
    auth.datetime = original_datetime


@pytest.fixture(autouse=True)
def no_mail(monkeypatch):
    """MAIL_USER, MAIL_PASSWORD가 없으면 auth_send_code가 개발용 인증 코드를 반환한다."""
    monkeypatch.delenv("MAIL_USER", raising=False)
    monkeypatch.delenv("MAIL_PASSWORD", raising=False)


def at_minute(minutes):
    FakeClock.current = START + timedelta(minutes=minutes)


def send_code():
    """메일 설정이 없으면 응답 본문 끝에 개발용 인증 코드가 있다."""
    res = client.post("/signup/code", data={"email": EMAIL})
    assert res.status_code == 200
    return res.get_data(as_text=True).rsplit(" ", 1)[-1]


def verify(code):
    return client.post("/signup/verify", data={"email": EMAIL, "auth_code": code})


def signup():
    return client.post("/signup", data={
        "user_id": "tester",
        "password": "abcd1234",
        "password_confirm": "abcd1234",
        "email": EMAIL,
    })


def test_code_entry_after_code_window_is_rejected():
    code = send_code()
    at_minute(auth.CODE_VALID_MINUTES)

    res = verify(code)

    assert res.status_code == 400
    assert "만료" in res.get_data(as_text=True)


def test_signup_after_code_window_succeeds_when_verified(fake_env):
    code = send_code()
    at_minute(4)
    assert verify(code).status_code == 200

    at_minute(6)
    res = signup()

    assert res.status_code == 302
    assert "tester" in fake_env.users


def test_signup_after_signup_window_is_rejected(fake_env):
    code = send_code()
    at_minute(4)
    assert verify(code).status_code == 200

    at_minute(4 + auth.SIGNUP_VALID_MINUTES)
    res = signup()

    assert res.status_code == 400
    assert "이화인 메일 인증을 완료해 주세요." in res.get_data(as_text=True)
    assert fake_env.users == {}
