"""마이 라우트: my_index, my_manage

헤더 탭이 url_for('my_index')을 호출하므로 501을 반환하는 스텁을 등록한다. 구현할 때 교체한다.
"""

from flask import flash, redirect, render_template, request, session, url_for, abort

from core import app, db, to_int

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
    
    user = {
        "id": user_id,
        "email": user.get("email", "")
    }

    if not isinstance(user, dict):
        flash("사용자 정보를 찾을 수 없어요.", "error")
        return redirect(url_for("auth_login"))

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

#TODO: product_reserve: 약속 신청 DB 저장