"""마이 라우트: my_index, my_manage"""

from flask import flash, redirect, render_template, request, session, url_for, abort

from core import app, db, to_int

from datetime import datetime

from routes.product import load_products, product_key, get_product, update_product
from routes.wanted import load_wanted


@app.route("/my")
def my_index():
    user_id = session.get("id")

    if user_id is None:
        flash('로그인이 필요해요.', 'error')
        return redirect(url_for('auth_login'))

    if db is None:
        flash('사용자 정보를 찾을 수 없어요.', 'error')
        return redirect(url_for('auth_login'))

    user = db.child("users").child(user_id).get().val()
    
    if not isinstance(user, dict):
        flash("사용자 정보를 찾을 수 없어요.", "error")
        return redirect(url_for("auth_login"))

    user = {
        "id": user_id,
        "email": user.get("email", "")
    }


    # 약속 상품 조회
    all_reservations = db.child('reservations').get().val() or {}

    sent_reservations = []
    received_reservations = []

    for reservation_id, reservation in all_reservations.items():
        if not isinstance(reservation, dict):
            continue

        reservation['id'] = reservation_id

        # 내가 구매자인 경우: 보낸 신청
        if reservation.get('buyer') == user_id:
            sent_reservations.append(reservation)

        # 내가 판매자인 경우: 받은 신청
        if reservation.get('seller') == user_id:
            received_reservations.append(reservation)

    reservations = {
        'sent': sent_reservations,
        'received': received_reservations
    }

    # 내 상품 조회
    all_products = load_products()

    my_products = [p for p in all_products if p.get("seller") == user_id]

    # 내가 작성한 구해요 게시글 조회
    all_wanted = load_wanted()

    my_wanted = [p for p in all_wanted if p.get("writer") == user_id]

    # 내가 찜한 상품 조회
    likes = db.child("likes").child(user_id).get().val() or {}

    my_likes = [p for p in all_products if product_key(p["name"]) in likes]


    deals = reservations['sent'] + reservations['received']

    return render_template(
        'my/index.html',
        user=user,
        deals=deals,
        my_products=my_products,
        my_wanted=my_wanted,
        liked_products=my_likes
    )


@app.route('/my/manage', methods=['GET', 'POST'])
def my_manage():
    user_id = session.get('id')

    if user_id is None:
        flash('로그인이 필요해요.', 'error')
        return redirect(url_for('auth_login'))

    if db is None:
        flash('상품 정보를 불러올 수 없어요.', 'error')
        return redirect(url_for('my_index'))

    name = request.args.get('name', '').strip()

    if not name:
        abort(404)

    product = get_product(name)

    if not product:
        abort(404)

    if product.get('seller') != user_id:
        abort(403)

    if request.method == 'GET':
        return render_template(
            'my/manage.html',
            product=product,
            form={},
            errors={}
        )

    form = request.form.to_dict()

    sale_status = form.get('sale_status', '')
    price_value = form.get('price', '').replace(',', '').strip()
    description = form.get('description', '').strip()

    errors = {}

    if sale_status not in ('sale', 'hold', 'done'):
        errors['sale_status'] = '올바른 판매 상태를 선택해 주세요.'

    if not description:
        errors['description'] = '상세 설명을 입력해 주세요.'

    # 일반 상품(fixed)만 가격 검증
    price = None

    if product.get('kind') == 'fixed':
        price = to_int(price_value)

        if price is None or price <= 0:
            errors['price'] = '가격은 0보다 큰 정수로 입력해 주세요.'

    # 검증 실패 시 입력값을 유지하여 다시 표시
    if errors:
        product['sale_status'] = sale_status
        product['description'] = description

        if product.get('kind') == 'fixed':
            product['price'] = price_value

        return render_template(
            'my/manage.html',
            product=product,
            form=form,
            errors=errors
        ), 400

    changes = {
        'sale_status': sale_status,
        'description': description
    }

    # 일반 상품만 가격 수정
    if product.get('kind') == 'fixed':
        changes['price'] = price

    update_product(name, changes)

    flash('수정했어요.')
    return redirect(url_for('my_index', tab='mine'))


@app.route("/reservation/decide", methods=["POST"])
def reservation_decide():
    """예약 수락, 거절, 거래 완료 처리"""

    user_id = session.get("id")

    if user_id is None:
        flash("로그인이 필요해요.", "error")
        return redirect(url_for("auth_login"))

    if db is None:
        flash("예약 정보를 불러올 수 없어요.", "error")
        return redirect(url_for("my_index", tab="deals"))

    reservation_id = request.form.get("reservation_id")
    decision = request.form.get("decision")

    if not reservation_id:
        abort(400)

    if decision not in ("accepted", "rejected", "done"):
        abort(400)

    reservation_ref = db.child("reservations").child(reservation_id)
    reservation = reservation_ref.get().val()

    if not isinstance(reservation, dict):
        abort(404)

    if reservation.get("seller") != user_id:
        abort(403)

    current_state = reservation.get("state")
    product_name = reservation.get("product_name")

    now = datetime.now().astimezone().isoformat(timespec="seconds")

    try:
        # 예약 수락
        if decision == "accepted":
            if current_state != "pending":
                flash("대기 중인 예약만 수락할 수 있어요.", "error")
                return redirect(url_for("my_index", tab="deals"))

            reservation_ref.update({
                "state": "confirmed",
                "decided_at": now
            })

            if product_name:
                db.child("products").child(
                    product_key(product_name)
                ).update({
                    "sale_status": "hold"
                })

            # 같은 상품의 다른 대기중 예약은 거절
            if product_name:
                all_reservations = db.child("reservations").get().val() or {}

                for other_id, other in all_reservations.items():
                    if (
                        other_id != reservation_id
                        and isinstance(other, dict)
                        and other.get("product_name") == product_name
                        and other.get("state") == "pending"
                    ):
                        db.child("reservations").child(other_id).update({
                            "state": "rejected",
                            "decided_at": now
                        })

            flash("예약을 수락했어요.", "success")

        # 예약 거절
        elif decision == "rejected":
            if current_state != "pending":
                flash("대기 중인 예약만 거절할 수 있어요.", "error")
                return redirect(url_for("my_index", tab="deals"))

            reservation_ref.update({
                "state": "rejected",
                "decided_at": now
            })

            flash("예약을 거절했어요.", "success")

        # 거래 완료
        elif decision == "done":
            if current_state != "confirmed":
                flash("확정된 예약만 거래 완료 처리할 수 있어요.", "error")
                return redirect(url_for("my_index", tab="deals"))

            reservation_ref.update({
                "state": "done",
                "decided_at": now
            })

            # 상품 판매 상태를 거래 완료로 변경
            if product_name:
                db.child("products").child(
                    product_key(product_name)
                ).update({
                    "sale_status": "done"
                })

            flash("거래가 완료되었어요.", "success")

    except Exception as e:
        print(f"[reservation_decide] 오류: {e}")
        flash("예약 상태 변경 중 오류가 발생했어요.", "error")

    return redirect(url_for("my_index", tab="deals"))