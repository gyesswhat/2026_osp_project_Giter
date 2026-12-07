"""채팅 라우트: 채팅방 조회, 생성, 메시지 전송"""

from datetime import datetime

from flask import (
    abort,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from core import app, db

def format_room_time(time_string):
    """채팅방 목록의 마지막 메시지 시간을 화면 표시용으로 변환한다."""

    if not time_string:
        return ""

    try:
        target = datetime.fromisoformat(time_string).astimezone()
        now = datetime.now().astimezone()

        if target.date() == now.date():
            return format_korean_time(target)

        if (now.date() - target.date()).days == 1:
            return "어제"

        return f"{target.month}월 {target.day}일"

    except (ValueError, TypeError):
        return time_string


def format_message_time(time_string):
    """채팅 메시지의 작성 시간을 화면 표시용으로 변환한다."""

    if not time_string:
        return ""

    try:
        target = datetime.fromisoformat(time_string).astimezone()
        now = datetime.now().astimezone()

        time_text = format_korean_time(target)

        if target.date() == now.date():
            return time_text

        if (now.date() - target.date()).days == 1:
            return f"어제 {time_text}"

        return f"{target.month}월 {target.day}일 {time_text}"

    except (ValueError, TypeError):
        return time_string


def format_korean_time(target):
    """시간을 오전/오후 형식으로 변환한다."""

    period = "오전" if target.hour < 12 else "오후"
    hour = target.hour % 12 or 12

    return f"{period} {hour}:{target.minute:02d}"


def get_or_create_product_chat_room(product_name, seller, buyer, now=None):
    """(상품명, 구매자) 조합으로 채팅방을 조회하고, 없으면 생성한다."""

    if db is None:
        raise RuntimeError("데이터베이스에 연결할 수 없습니다.")

    now = now or datetime.now().astimezone().isoformat(timespec="seconds")

    # 기존 채팅방 조회
    rooms = db.child("chat_rooms").get().val() or {}

    for room_id, room in rooms.items():
        if not isinstance(room, dict):
            continue

        if (
            room.get("product_name") == product_name
            and room.get("buyer") == buyer
        ):
            return room_id

    # 기존 채팅방이 없으면 새로 생성
    new_room = {
        "product_name": product_name,
        "wanted_id": None,
        "seller": seller,
        "buyer": buyer,
        "last_message": None,
        "last_at": None,
        "created_at": now,
    }

    result = db.child("chat_rooms").push(new_room)
    room_id = result.get("name") if isinstance(result, dict) else None

    if not room_id:
        raise RuntimeError("채팅방 생성에 실패했습니다.")

    return room_id


def get_room_reservation(room_data):
    """현재 채팅방의 상품, 판매자, 구매자에 해당하는 예약을 조회한다."""

    reservations = db.child("reservations").get().val() or {}
    matched_reservations = []

    for reservation_id, data in reservations.items():
        if not isinstance(data, dict):
            continue

        if (
            data.get("product_name") == room_data.get("product_name")
            and data.get("seller") == room_data.get("seller")
            and data.get("buyer") == room_data.get("buyer")
        ):
            matched_reservations.append({
                **data,
                "id": reservation_id,
            })

    if not matched_reservations:
        return None

    # pending 예약이 있으면 우선 선택하고, 없으면 가장 최근 예약 선택
    matched_reservations.sort(
        key=lambda reservation: (
            reservation.get("state") == "pending",
            reservation.get("created_at") or "",
        ),
        reverse=True,
    )

    return matched_reservations[0]


def get_user_chat_rooms(user_id):
    """로그인 사용자가 참여 중인 채팅방 목록을 조회한다."""

    stored_rooms = db.child("chat_rooms").get().val() or {}
    rooms = []

    for room_id, data in stored_rooms.items():
        if not isinstance(data, dict):
            continue

        seller = data.get("seller")
        buyer = data.get("buyer")

        if user_id not in (seller, buyer):
            continue

        # 상대방 아이디
        partner = buyer if seller == user_id else seller

        rooms.append({
            **data,
            "id": room_id,
            "partner": partner,
        })

    # 화면 표시용 시간으로 변환하기 전에 원본 시간 기준으로 정렬
    rooms.sort(
        key=lambda room: room.get("last_at") or room.get("created_at") or "",
        reverse=True
    )

    # 화면에 전달할 마지막 메시지 시간 변환
    for room in rooms:
        room["last_at"] = format_room_time(room.get("last_at"))
    return rooms


@app.route("/chat", methods=["GET", "POST"])
def chat_room():
    """채팅방 목록 및 메시지 조회, 메시지 전송"""

    user_id = session.get("id")

    if user_id is None:
        flash("로그인이 필요해요.", "error")
        return redirect(url_for("auth_login"))

    if db is None:
        flash("데이터베이스에 연결할 수 없어요.", "error")
        return redirect(url_for("product_list"))

    # POST: 메시지 전송
    if request.method == "POST":
        room_id = (request.form.get("room_id") or "").strip()
        message_text = (request.form.get("text") or "").strip()

        if not room_id:
            abort(400)

        # 메시지가 공백이거나 500자를 초과하면 저장하지 않음
        if not message_text or len(message_text) > 500:
            flash("메시지는 공백일 수 없으며 500자 이내로 입력해 주세요.", "error")
            return redirect(url_for("chat_room", room_id=room_id))

        room = db.child("chat_rooms").child(room_id).get().val()

        if not isinstance(room, dict):
            abort(404)

        if user_id not in (room.get("seller"), room.get("buyer")):
            abort(403)

        now = datetime.now().astimezone().isoformat(timespec="seconds")

        message = {
            "kind": "user",
            "sender": user_id,
            "text": message_text,
            "created_at": now,
        }

        save_message(room_id, message)

        return redirect(url_for("chat_room", room_id=room_id))

    # GET: 채팅방 목록 및 선택한 방 조회
    product_name = (request.args.get("name") or "").strip()

    if product_name:
        from routes.product import get_stored_product

        product = get_stored_product(product_name)

        if product is None:
            abort(404)

        seller = product.get("seller")

        if seller == user_id:
            abort(403)

        if not seller:
            abort(404)

        room_id = get_or_create_product_chat_room(
            product_name=product_name,
            seller=seller,
            buyer=user_id,
        )

        return redirect(url_for("chat_room", room_id=room_id))

    rooms = get_user_chat_rooms(user_id)

    # 판매자와 채팅 버튼으로 진입한 경우
    product_name = (request.args.get("product") or "").strip()
    
    if product_name:
        from routes.product import get_stored_product

        product = get_stored_product(product_name)

        if product is None:
            abort(404)
            
        if product.get("seller") == user_id:
            flash("본인의 상품에는 채팅을 시작할 수 없어요.", "error")
            
            return redirect(url_for("product_detail", name=product_name))
        
        room_id = get_or_create_product_chat_room(product_name, product["seller"], user_id)
        
        return redirect(url_for("chat_room", room_id=room_id))

    room_id = (request.args.get("room_id") or "").strip()

    if not room_id:
        if rooms:
            room_id = rooms[0]["id"]
        else:
            return render_template(
                "chat/room.html",
                rooms=[],
                room_id=None,
                messages=[],
                product=None,
                reservation=None,
                mode=None,
            )

    room_data = db.child("chat_rooms").child(room_id).get().val()

    if not isinstance(room_data, dict):
        abort(404)

    if user_id not in (room_data.get("seller"), room_data.get("buyer")):
        abort(403)

    room = {
        **room_data,
        "id": room_id,
    }

    from routes.product import get_stored_product

    product = get_stored_product(room_data.get("product_name"))

    if product is None:
        product = {}

    reservation = get_room_reservation(room_data)

    stored_messages = (
        db.child("chat_messages")
        .child(room_id)
        .get()
        .val() or {}
    )

    messages = []

    for message_id, data in stored_messages.items():
        if not isinstance(data, dict):
            continue

        messages.append({
            **data,
            "id": message_id,
        })

    # 오래된 메시지부터 표시
    messages.sort(
        key=lambda message: message.get("created_at") or ""
    )

    # 화면 표시용 시간으로 변환
    for message in messages:
        message["created_at"] = format_message_time(
            message.get("created_at")
        )

    return render_template(
        "chat/room.html",
        rooms=rooms,
        room=room,
        messages=messages,
        product=product,
        reservation=reservation,
        mode=None,
    )


def save_message(room_id, message):
    """메시지를 저장하고 채팅방 목록에 보여 줄 last_message, last_at을 갱신한다."""
    db.child("chat_messages").child(room_id).push(message)
    db.child("chat_rooms").child(room_id).update({
        "last_message": message["text"],
        "last_at": message["created_at"],
    })
