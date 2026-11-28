"""마이 라우트: my_index, my_manage

헤더 탭이 url_for('my_index')을 호출하므로 501을 반환하는 스텁을 등록한다. 구현할 때 교체한다.
"""

from flask import flash, redirect, render_template, request, session, url_for, abort

from core import app, db


@app.route("/my")
def my_index():
    if 'id' not in session:
        flash('로그인이 필요해요.', 'error')
        return redirect(url_for('auth_login'))

    user_id = session['id']

    tab = request.args.get('tab', 'reservation')

    if tab not in ['reservation', 'product', 'like']:
        tab = 'reservation'

    user = db.child('users').child(user_id).get().val()

    if not user:
        flash('사용자 정보를 찾을 수 없어요.', 'error')
        return redirect(url_for('auth_login'))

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

    # 전체 상품 조회 후 내가 등록한 상품만 필터링
    all_products = db.child('products').get().val() or {}

    products = []

    for product_name, product in all_products.items():
        if not isinstance(product, dict):
            continue

        if product.get('seller') == user_id:
            product['name'] = product_name
            products.append(product)

    # 내가 작성한 구해요 게시글 조회
    all_wanted = db.child('wanted').get().val() or {}

    my_wanted = []

    for wanted_id, wanted in all_wanted.items():
        if not isinstance(wanted, dict):
            continue

        if wanted.get('writer') == user_id:
            wanted['id'] = wanted_id

            wanted['offers'] = wanted.get('offer_count', 0)

            my_wanted.append(wanted)

    # 내가 찜한 상품 조회
    my_likes = db.child('likes').child(user_id).get().val() or {}

    likes = []

    for product_name in my_likes.keys():
        product = all_products.get(product_name)

        if not isinstance(product, dict):
            continue

        product['name'] = product_name
        
        likes.append(product)

    deals = reservations['sent'] + reservations['received']

    return render_template(
        'my/index.html',
        user=user,
        tab=tab,
        deals=deals,
        my_products=products,
        my_wanted=my_wanted,
        liked_products=likes
    )

# TODO: /my/manage FE 완료 후 재점검 필요
@app.route('/my/manage/<name>')
def my_manage(name):
    if 'id' not in session:
        flash('로그인이 필요합니다.', 'error')
        return redirect(url_for('auth_login'))

    user_id = session['id']

    product = db.child('products').child(name).get().val()

    if not product:
        abort(404)

    if product.get('seller') != user_id:
        abort(403)

    product['name'] = name

    return render_template(
        'my/manage.html',
        product=product
    )

# TODO: /my/manage FE 완료 후 내 상품 수정 route 추가하기