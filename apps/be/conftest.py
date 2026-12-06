"""pytest 공통 fixture

pytest는 모든 테스트 파일을 한 프로세스에서 실행하므로, 한 파일이 바꾼 dummy 저장소가 다음 파일에 남는다.
routes가 같은 list, dict 객체를 import하므로 객체는 그대로 두고 내용만 테스트 전 값으로 되돌린다.
"""

import copy

import pytest

import dummy


@pytest.fixture(autouse=True)
def restore_dummy():
    products, auctions, bids = copy.deepcopy((dummy.PREVIEW_PRODUCTS, dummy.PREVIEW_AUCTIONS, dummy.PREVIEW_BIDS))
    yield
    dummy.PREVIEW_PRODUCTS[:] = products
    for current, saved in ((dummy.PREVIEW_AUCTIONS, auctions), (dummy.PREVIEW_BIDS, bids)):
        current.clear()
        current.update(saved)
