"""demo/data.json 검사. 데모 데이터가 앱의 상태 규칙을 지키는지 확인한다."""

import json
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent / "demo" / "data.json"


def test_hold_products_have_confirmed_reservation():
    # 판매자가 약속을 수락하면 hold가 되고(schema.dbml reservations), my_manage는 confirmed 약속이 있는 hold 상품만 거래 완료로 바꾼다
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    reserved = {item["product_name"] for item in data["reservations"] if item["state"] == "confirmed"}
    for item in data["products"] + data["auctions"]:
        product = item["product"]
        if product["sale_status"] == "hold":
            assert product["name"] in reserved, product["name"]
