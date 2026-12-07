# 라우트 경로표

FE 템플릿이 `url_for`로 부르는 라우트 목록입니다. BE는 이 표의 **라우트 함수 이름**과 **경로**대로 라우트를 만들면 템플릿을 고치지 않고 연결할 수 있습니다.
미리보기 서버(`preview.py`)도 같은 경로로 맞춰 두었습니다.

## 규칙

- 라우트 함수 이름은 `도메인_동작`이고, 템플릿 경로와 짝을 이룹니다. 예) `product_detail` → `product/detail.html`
- 동작 이름은 목록 `list`, 상세 `detail`, 작성·등록 `new`, 관리 `manage`로 통일합니다.
- 템플릿에서는 경로를 직접 쓰지 않고 항상 `url_for('라우트 함수 이름', ...)`로 링크합니다. 경로를 바꿔도 템플릿은 그대로 둡니다.
- **상세 화면은 경로 파라미터**로 받습니다. 상품과 리뷰는 Firebase에서 상품명이 키라서 상품명을 그대로 씁니다.
  - 상품명에 `/`가 들어갈 수 있으므로 `<name>`이 아니라 `<path:name>`을 씁니다. (`<name>`이면 `아이패드 1/2` 같은 이름이 404가 납니다)
  - `url_for('product_detail', name=p.name)`처럼 이름만 넘기면 한글·공백은 Flask가 알아서 인코딩합니다.
- 화면이 아닌 처리(약속 신청 등)는 상품명을 경로에 넣지 않고 **폼 값**으로 보냅니다.
- `/product/new` `/product/reserve` `/product/like` `/review/done`처럼 고정 경로가 `/product/<path:name>` `/review/<path:name>`보다 먼저 잡히므로, 상품명 `new` `reserve` `like` `done`은 등록할 수 없게 막습니다.
- 로그인 여부는 `session['id']`로 판단합니다.

## 경로표

상태: **화면** 템플릿까지 있음 · **미리보기** `preview.py`에만 처리가 있음 · **예정** 화면이나 처리가 아직 없음

| 화면 | 메서드 | 경로 | 라우트 함수 | 템플릿 | 상태 |
| --- | --- | --- | --- | --- | --- |
| 상품 목록 (홈) | GET | `/` | `product_list` | `product/list.html` | 화면 |
| 상품 상세 | GET | `/product/<path:name>` | `product_detail` | `product/detail.html` | 화면 |
| 상품 등록 | GET, POST | `/product/new` | `product_new` | `product/new.html` | 화면 |
| 약속 신청 | POST | `/product/reserve` | `product_reserve` | (없음, 상세로 redirect) | 미리보기 |
| 찜 토글 | POST | `/product/like` | `product_like` | (없음, 상세로 redirect) | 화면 (상품 상세 찜 버튼 폼 연결, #28) |
| 리뷰 목록 | GET | `/review` | `review_list` | `review/list.html` | 화면 |
| 리뷰 상세 | GET | `/review/<path:name>` | `review_detail` | `review/detail.html` | 화면 |
| 리뷰 작성 | GET, POST | `/review/new` | `review_new` | `review/new.html` | 화면 |
| 리뷰 등록 완료 | GET | `/review/done` | `review_done` | `review/done.html` | 화면 |
| 로그인 | GET, POST | `/login` | `auth_login` | `auth/login.html` | 화면 |
| 회원가입 | GET, POST | `/signup` | `auth_signup` | `auth/signup.html` | 화면 |
| 로그아웃 | GET | `/logout` | `auth_logout` | (없음, 목록으로 redirect) | 미리보기 |
| 채팅 | GET, POST | `/chat` | `chat_room` | `chat/room.html` | 화면 |
| 구해요 목록 | GET | `/wanted` | `wanted_list` | `wanted/list.html` | 화면 |
| 구해요 상세 | GET | `/wanted/detail/<id>` | `wanted_detail` | `wanted/detail.html` | 화면 |
| 구해요 글쓰기 | GET, POST | `/wanted/new` | `wanted_new` | `wanted/new.html` | 화면 |
| 구해요 제안 보내기 | POST | `/wanted/offer` | `wanted_offer` | (없음, 상세로 redirect) | 처리 |
| 구해요 제안 고르기 | POST | `/wanted/pick` | `wanted_pick` | (없음, 상세로 redirect) | 처리 |
| 마이페이지 | GET | `/my` | `my_index` | `my/index.html` | 화면 |
| 내 상품 관리 | GET, POST | `/my/manage` | `my_manage` | `my/manage.html` | 화면 |
| 경매 상세 | GET | `/auction/detail/<path:name>` | `auction_detail` | `auction/detail.html` | 화면 |
| 가격 제안 | POST | `/auction/bid` | `auction_bid` | (redirect) | BE 구현 |
| 경매 마감 | GET | `/auction/end/<path:name>` | `auction_end` | `auction/end.html` | 예정 (BE 구현, 화면은 #32) |
| 경매 수락, 거절 | POST | `/auction/decide` | `auction_decide` | (redirect) | BE 구현 |
| 경매 다시 올리기 | POST | `/auction/reopen` | `auction_reopen` | (redirect) | BE 구현 |

예정 화면의 경로는 자리만 잡아 둔 것입니다. 상세 화면(구해요·경매)은 화면을 만들 때 위 규칙대로 경로 파라미터를 정해서 이 표를 고칩니다.

## 화면별로 주고받는 값

### `product_list` `/`
- 쿼리: `q` 검색어, `sort` new·like·low·high, `sale_status` all·sale·hold, `kind` all·fixed·bid, `price_min`·`price_max` 원 단위(없으면 제한 없음), `page` 1부터
- 템플릿에 넘길 값: `products`(현재 페이지 상품 dict 목록), `total`, `page`, `total_pages`
- 거래 완료(`sale_status == 'done'`) 상품은 목록에서 뺍니다.
- 경매 상품(`kind == 'bid'`)에는 카드가 쓰는 값을 함께 넣습니다 (schema.dbml `auctions`, 자세한 내용은 `components/_product_card.html` 주석)
  - `price`: 지금 최고 제안가 `top_price` (제안이 없으면 0)
  - `bid_count`: 제안 수
  - `end_at`: 마감 시각 ISO 문자열. 예) `2026-11-25T14:30:00+09:00`. 남은 시간은 화면에서 계산합니다
  - `closed`: 마감 여부 (요청 시점에 `end_at`과 비교)
- 카드 링크: 고정가 → `product_detail(name)`, 진행 중인 경매 → `auction_detail(name)`, 마감된 경매 → `auction_end(name)`

### `product_detail` `/product/<path:name>`
- 템플릿에 넘길 값: `product`(dict), `liked`(선택), `image`(선택)
- 상품이 없으면 404
- `product`의 필드는 `product/detail.html` 맨 위 주석 참고 (`name, seller, price, address, status, description, img_path, sale_status, kind, date, likes, places, slots`)
- 찜 버튼: `product_like`로 POST (`name`). `liked`가 참이면 `♥ 찜한 물건`, 아니면 `♡ 찜하기`로 보입니다
- 리뷰 쓰기 버튼: 판매 상태와 상관없이 판매자가 아닌 사람에게 보입니다 (`url_for('review_new', name=p.name)`). 필수 데모(B가 A의 상품에 리뷰 작성)를 위해 거래 완료 조건을 뺐습니다 (#28)
- 판매자 본인(`session['id'] == product.seller`)에게는 찜·리뷰 쓰기 버튼을 숨깁니다. BE도 본인 상품의 찜·리뷰를 막습니다
- 로그인하지 않았으면 찜·리뷰 쓰기를 누를 때 BE가 `auth_login`으로 보냅니다

### `product_new` `/product/new`
- POST `multipart/form-data`: `seller, name, kind, price, duration, address, status, description, picture`
  - `kind`: 가격 정하는 방식. `fixed`(가격 정해서 올리기, 기본값) | `bid`(가격 제안 받기)
  - `price`: `kind=fixed`일 때만 보냅니다. 숫자만 (쉼표 없음)
  - `duration`: 제안 받는 기간(일) `1` `3` `5` `7`. `kind=bid`일 때만 보냅니다 (schema.dbml `auctions.duration_days`)
  - 방식에 맞지 않는 칸은 화면에서 disabled로 바꿔 보내지 않습니다
- 성공: `product_detail`로 redirect + flash `상품을 등록했어요.` (`bid`이면 `auction_detail`로 redirect + flash `상품을 등록했어요. N일 동안 제안을 받아요.`)
- 실패: 같은 템플릿에 `form`(입력값), `errors`(필드별 메시지 dict)를 넘겨 다시 그림
- 같은 상품명이 이미 있거나 `new` `reserve` `like` `done`이면 `errors['name']`
- 방식·가격·기간 오류는 `errors['kind']`, `errors['price']`, `errors['duration']`

### `product_reserve` `/product/reserve`
- POST: `name`(상품명), `place`(선택, 장소 칩 순번), `slot`(선택, 시간 칩 순번)
- 상품 상세의 '문의 및 약속 잡기' 버튼으로 호출하며, 열어 둔 장소·시간이 없으면 `name`만 보내며, 장소는 BE가 상품의 address를 저장하고, 시간은 판매자 수락 후 채팅에서 정합니다 (이슈 #83)
- 처리 후 해당 상품 채팅방(`chat_room`)으로 redirect + flash (이슈 #93)

### `product_like` `/product/like`
- POST: `name`(상품명)
- 로그인 필요. 비로그인이면 flash 후 `auth_login`으로 redirect
- 찜하지 않은 상품이면 찜을 추가하고, 이미 찜했으면 취소합니다. `products.likes`도 함께 1 늘리거나 줄입니다.
- 없는 상품이면 404, 자기 상품이면 flash 후 `product_detail`로 redirect
- 처리 후 `product_detail`로 redirect + flash (`찜했어요.` / `찜을 취소했어요.`)
- 상품 상세의 찜 버튼은 `<form method="post" action="{{ url_for('product_like') }}">` 안에 `<input type="hidden" name="name" value="{{ p.name }}">`를 넣어 보냅니다.

### `my_manage` `/my/manage`
- 로그인 필요. 본인이 등록한 상품만 관리할 수 있습니다 (BE 권한 검증).
- GET 쿼리: `name`(관리할 상품명)
- 템플릿에 넘길 값: `product`(dict)
- 상품명이 전달되지 않거나 해당 상품이 없으면 404
- POST: `name`(조회용), `sale_status`, `price`, `description`
  - `sale_status`: `sale` | `hold` | `done`
  - `price`: 쉼표가 있어도 됩니다.
  - `name`: 상품 조회용으로만 사용하며 수정하지 않습니다.
- 폼 action은 `url_for('my_manage', name=p.name)`입니다.
- 미리보기에서는 POST로 전달된 변경 내용을 화면에 다시 표시합니다.
- 실제 DB 저장 및 권한 검증은 BE에서 처리합니다.
- 저장 성공 후 마이페이지의 내 상품 탭(`my_index`, `tab='mine'`)으로 redirect합니다.
### `auction_detail` `/auction/detail/<path:name>`
- 경매 상품이 아니거나 없는 상품이면 404
- 템플릿에 넘길 값
  - `product`(dict): 상품. `price`는 지금 최고 제안가입니다
  - `auction`(dict): `end_at`(마감 시각 ISO 문자열), `top_price`(최고 제안가, 없으면 0), `bid_count`(제안 수), `duration_days`, `closed`(마감 여부)
  - `bids`(목록, 금액이 높은 순): `bidder`(앞 두 글자만 남긴 아이디. 예: `po***`), `price`, `date`(예: `11.20 14:30`)
  - `my_bid`: 로그인한 사용자의 가장 높은 제안(`bids`의 항목과 같은 모양). 없으면 `None`
  - `min_price`: 지금 제안할 수 있는 최소 금액 (`top_price` + 5,000)
- 남은 시간은 목록 카드처럼 `auction.end_at`으로 화면에서 계산합니다

### `auction_bid` `/auction/bid`
- POST: `name`(상품명), `price`(제안 금액. 쉼표가 있어도 됩니다)
- 로그인하지 않았으면 `auth_login`으로 redirect. 경매 상품이 아니거나 없는 상품이면 404
- 그 외에는 `auction_detail`로 redirect + flash. 실패한 경우(본인 상품, 마감 후, `min_price` 미만)는 flash 분류가 `error`입니다

### `auction_end` `/auction/end/<path:name>`
- 로그인 필요. 로그인하지 않았으면 `auth_login`으로 redirect. 경매 상품이 아니거나 없는 상품이면 404
- 마감 전이면 `auction_detail`로 redirect
- 마감 후 48시간 동안 판매자가 결정하지 않으면 `decision`을 `rejected`로 저장합니다 (화면을 열 때 판정)
- 템플릿에 넘길 값
  - `product`(dict): 상품. 판매자인지는 `session['id'] == product.seller`로 판단합니다
  - `auction`(dict): `end_at`, `top_price`, `bid_count`, `duration_days`, `decision`(`pending` | `accepted` | `rejected`), `closed`(항상 `True`)
  - `bids`(목록, 금액이 높은 순): `bidder`, `price`, `date`. `auction_detail`과 같은 모양입니다. 판매자에게는 첫 번째(최고 제안자)의 `bidder`만 아이디 전체를 넘깁니다
  - `deadline`: 판매자가 결정할 수 있는 마지막 시각 (ISO 문자열, `end_at` + 48시간)
  - `is_winner`: 로그인한 사용자가 최고 제안자인지 (bool)

### `auction_decide` `/auction/decide`
- POST: `name`(상품명), `decision`(`accepted` 또는 `rejected`)
- 로그인하지 않았으면 `auth_login`으로 redirect. 경매 상품이 아니거나 없는 상품이면 404
- 수락하면 `decision=accepted`, 상품의 `sale_status=hold`, 최고 제안자와의 약속(`source=auction`, `state=confirmed`)을 저장하고 `auction_end`로 redirect + flash. 판매자와 최고 제안자의 채팅방이 없으면 만들고 시스템 메시지를 저장합니다
- 거절하면 `decision=rejected`를 저장하고 `auction_end`로 redirect + flash
- 채팅(`chat_room`)이 구현되면 수락한 뒤 채팅으로 이동하도록 바꿉니다
- 실패한 경우(판매자가 아님, 마감 전, 이미 결정함, 결정 기한이 지남, 제안이 없는데 수락)는 `auction_end`로 redirect하고 flash 분류가 `error`입니다

### `auction_reopen` `/auction/reopen`
- POST: `name`(상품명), `mode`(`bid` 또는 `fixed`), `duration_days`(`mode=bid`일 때. `1` `3` `5` `7`), `price`(`mode=fixed`일 때. 숫자만)
- 로그인하지 않았으면 `auth_login`으로 redirect. 경매 상품이 아니거나 없는 상품이면 404
- `decision=rejected`인 경매의 판매자만 쓸 수 있습니다
- `mode=bid`: 제안을 모두 삭제하고 마감 시각을 다시 정한 뒤 `auction_detail`로 redirect + flash
- `mode=fixed`: 상품을 `kind=fixed`로 바꾸고 `price`를 저장한 뒤 `product_detail`로 redirect + flash
- 실패한 경우는 `auction_end`로 redirect하고 flash 분류가 `error`입니다

### `review_list` `/review`
- 쿼리: `seller` 판매자 ID(있으면 그 판매자가 받은 리뷰만, 판매자 바 표시), `page` 페이지 번호
- 상품 상세의 '판매자 리뷰 보기'가 `url_for('review_list', seller=p.seller)`로 들어옵니다.
- BE PR #60에서 전달하는 값:
  - `reviews`: 현재 페이지의 리뷰 목록 (페이지당 최대 10개)
  - `total`: 전체 검색 결과의 리뷰 수
  - `page`: 현재 페이지 번호
  - `total_pages`: 전체 페이지 수
  - `seller`: 선택된 판매자 ID
  - `seller_info`: 판매자 필터 적용 시 `id`, `avg_rating`, `count` 포함
- 각 리뷰 항목에는 아래 필드가 추가됩니다.
  - `product_img_path`: 상품 이미지 파일명(`static/uploads/` 아래). 상품이 없거나 이미지가 없으면 `''`
- FE는 `reviews`를 반복하여 카드를 표시하고, `review_detail`로 연결합니다.
- 리뷰가 없으면 빈 화면 안내를 표시하고, `page`와 `total_pages`로 페이지네이션을 구성합니다.

### `review_detail` `/review/<path:name>`
- `name`은 리뷰를 쓴 상품의 상품명입니다. (리뷰는 상품명 키로 저장합니다. 상품 하나에 리뷰 하나)
- BE PR #60에서 전달하는 값:
  - `review`: `product_name`, `reviewer`, `seller`, `rating`, `title`, `content`, `photo`, `created_at`, `date`
  - `product`: 해당 리뷰와 연결된 상품 정보
- FE는 `review`를 사용해 별점, 제목, 작성자, 날짜, 본문을 표시합니다.
- `product`를 사용해 거래 상품 정보를 표시합니다.
- 해당 상품의 리뷰가 없으면 BE에서 404를 반환합니다.

### `review_new` `/review/new`
- GET 쿼리: `name` 리뷰를 쓸 상품명
- POST `multipart/form-data`: `product_name, reviewer, rating, title, photo, content`
- 폼 `action`은 `url_for('review_new')`입니다.
- 성공: `review_done`으로 redirect. 실패: 같은 템플릿에 `form`, `errors`를 넘겨 400으로 다시 그림
- 로그인 상태면 `reviewer`는 `session['id']`를 씁니다.

### `review_done` `/review/done`
- 방금 등록한 리뷰 요약. BE는 `session['last_review']`에 상품명을 저장하고, 그 상품명으로 DB에서 리뷰를 읽어 `review`로 넘깁니다.
- BE에서 리뷰 상세가 실제 데이터를 보여 주게 되면 `review_detail`로 바로 보내도 됩니다.

### `chat_room` `/chat`
- 로그인 필요. 비로그인이면 `auth_login`으로 redirect
- GET 쿼리: `room_id`(채팅방 ID)
- POST: `room_id, text`(메시지 내용, 최대 500자)
- 전송 후 `chat_room`으로 redirect하여 메시지 목록을 다시 표시합니다.
- 템플릿에 넘길 값:
  - `rooms`: 로그인한 사용자의 채팅방 목록
  - `room`: 선택된 채팅방
  - `product`: 거래 상품 정보
  - `messages`: 메시지 목록
  - `reservation`: 약속 정보(id, state 포함, 없으면 `None`)
- 시스템 메시지는 `text` 필드를 사용합니다.
- `created_at`, `last_at`은 BE에서 화면 표시용 문자열로 변환합니다.
- 약속 신청은 상품 상세 페이지에서 진행합니다.
- 채팅방에는 약속 수락 버튼만 표시합니다.
- 약속 수락 버튼은 판매자이며 약속 상태가 `pending`인 경우 활성화합니다.
- 약속 수락은 `reservation_decide`에 POST하며 `reservation_id`, `decision=accepted`, `return_to=chat`을 전달합니다. 수락 후 해당 채팅방으로 돌아옵니다.
- 채팅 화면은 메시지 입력칸이 비어 있고 입력 중이 아닐 때 5초마다 자동 갱신합니다.
- `mode`는 미리보기 전용 옵션입니다. `before`(신청 전), `requested`(수락 대기), `accepted`(확정 후)로 화면을 확인합니다.
- 미리보기에서 메시지 전송은 세션에만 반영하며, 약속 수락은 화면 상태만 변경합니다.
- 실제 DB 저장 및 약속 처리는 BE에서 담당합니다.

### `wanted_list` `/wanted`
- 로그인하지 않아도 볼 수 있습니다.
- 쿼리: `category` all·book·digital·dorm·etc(기본 all), `state` all·open·done(기본 all), `page` 1부터
  - 허용 값이 아닌 `category`·`state`는 all로 봅니다. `page`가 숫자가 아니거나 1 미만이면 1, 마지막 페이지를 넘으면 마지막 페이지입니다.
- 템플릿에 넘길 값: `items`(현재 페이지 글 목록), `category`(현재 분류), `state`(현재 상태), `page`, `total_pages`(최소 1), `total`
- `items`의 각 글: `id, writer, name, category, budget, condition, due_date, places, img_path, state, offers, when, date`
  - `places`: 거래 장소(건물명) 리스트
  - `offers`: 받은 제안 수(`offer_count`)
  - `when`: 필요한 날. 예) `11.30까지`. `date`: 올린 날. 예) `2026.11.26`. 값이 없거나 형식이 틀리면 빈 문자열입니다
- 최신순(`created_at` 내림차순)으로 한 페이지에 12개씩 보여 줍니다.
- DB에 연결하지 못하면 빈 목록입니다.

### `wanted_detail` `/wanted/detail/<id>`
- 로그인하지 않아도 볼 수 있습니다. 글이 없으면 404, id 형식이 틀리거나 DB에 연결하지 못해도 404
- 쿼리: `sort` low(낮은 가격순, 기본)·new(최신순). 제안은 BE가 이 순서로 정렬해서 넘깁니다. low에서 같은 금액이면 최신 제안이 먼저입니다
- 템플릿에 넘길 값 (`wanted/detail.html`)
  - `post`: `id, writer, name, category, budget, condition, due_date, places, description, img_path, state, picked_offer_id, offer_count, date`
    - `places`는 리스트, `picked_offer_id`는 고르기 전에 빈 문자열, `date`는 올린 날(예: `2026.11.26`)
  - `offers`: 제안 목록. 각 제안은 `id, seller, price, description, place, img_path, rating, date`
    - `rating`은 판매자 평균 별점(없으면 `None`), `date`는 화면에 보일 날짜 문자열
  - `is_writer`: 로그인한 사용자가 글쓴이인지
  - `sort`: 현재 정렬 (넘기지 않으면 템플릿이 쿼리에서 읽습니다)
- 화면 분기
  - 글쓴이가 아니고 `state == 'open'`이면 제안 보내기 폼(`wanted_offer`)이 보입니다. `place`는 `post.places` 중에서 고르는 선택 입력입니다
  - 글쓴이이고 `state == 'open'`이면 제안마다 고르기 폼(`wanted_pick`)이 보입니다
  - 고른 제안(`id == post.picked_offer_id`)에는 도장이 찍히고, 나머지 제안은 흐리게 보입니다. 다시 고르기·채팅 열기는 없습니다
- 분류(`category`)와 상태(`condition`)는 코드값으로 넘기고 화면 문구는 템플릿에서 바꿉니다

### `wanted_new` `/wanted/new`
- 로그인 필요. 비로그인이면 flash 후 `auth_login`으로 redirect
- GET: 넘기는 값 없음 (`form`, `errors`는 실패했을 때만)
- POST `multipart/form-data`: `name, category, budget, condition, due_date, places, description, picture`
  - `places`: 거래 장소. 여러 개를 같은 이름으로 보냅니다 (`request.form.getlist("places")`)
  - `budget`: 쉼표가 있어도 됩니다. 1원 이상 정수
  - `category`: 비어 있으면 `etc`로 저장합니다. `due_date`: `YYYY-MM-DD`, 오늘 포함 이후
  - `description`, `picture`(JPG·PNG, 5MB 이하)는 선택입니다. `writer`는 받지 않고 `session['id']`를 씁니다
- 성공: flash `글을 올렸어요.` 후 `wanted_detail(id=새 글 id)`로 redirect
- 실패: 같은 템플릿에 `form`(입력값 dict, `places`는 리스트), `errors`(필드별 메시지 dict)를 넘겨 400으로 다시 그림
  - `errors` 키: `name, category, budget, condition, due_date, places, picture`
- DB에 연결하지 못하면 flash `지금은 글을 저장할 수 없어요.` 후 같은 화면을 다시 보여 줍니다 (사진도 저장하지 않음)

분류(`category`)와 상태(`condition`)는 코드값(book·digital·dorm·etc / like_new·light_use·any)으로 주고받고, 화면 문구(도서·전자기기·생활용품·기타 / 거의 새것만·사용감 조금·상태 상관없음)는 템플릿에서 바꿉니다.

### `wanted_offer` `/wanted/offer`
- 로그인 필요. 비로그인이면 flash `제안하려면 로그인해 주세요.` 후 `auth_login`으로 redirect
- POST `multipart/form-data`: `wanted_id, price, description, place, picture`
  - `price`: 필수. 쉼표가 있어도 됩니다. 1원 이상, 그 글의 `budget` 이하
  - `place`: 선택. 그 글의 `places` 중 하나. 비어 있으면 빈 문자열로 저장합니다
  - `description`, `picture`(JPG·PNG, 5MB 이하)는 선택입니다. `seller`는 받지 않고 `session['id']`를 씁니다
- 검사 순서와 결과
  1. `wanted_id`가 비었거나 형식이 틀리면(`/ . # $ [ ]` 포함) 404
  2. DB에 연결하지 못하면 flash `지금은 제안을 저장할 수 없어요.`
  3. 글이 없으면 404
  4. 내 글이면 `내 글에는 제안할 수 없어요.`, `state`가 `open`이 아니면 `이미 구한 글이에요.`
  5. 금액이 없거나 0 이하면 `제안 금액을 1원 이상으로 입력해 주세요.`, 예산 초과면 `예산 30,000원 이하로 제안할 수 있어요.`(예산을 천 단위 쉼표로)
  6. 장소가 그 글의 `places`에 없으면 `거래 장소를 다시 골라 주세요.`
  7. 사진 오류면 그 문구(`JPG, PNG 파일만 올릴 수 있어요.` 등)
  - 404가 아닌 실패는 모두 flash(분류 `error`) 후 `wanted_detail(id=wanted_id)`로 redirect합니다. 실패가 여러 개면 앞 단계 문구 하나만 보입니다. 사진은 저장하지 않습니다
- 성공: `/offers/{wanted_id}/{push id}`에 `seller, price, description, place, img_path, created_at`을 저장하고 글의 `offer_count`를 1 늘린 뒤, flash `제안을 보냈어요.` 후 `wanted_detail(id=wanted_id)`로 redirect
- 상세 화면의 제안 폼: `<form method="post" action="{{ url_for('wanted_offer') }}" enctype="multipart/form-data">` 안에 `<input type="hidden" name="wanted_id" value="{{ post.id }}">`를 넣어 보냅니다.

### `wanted_pick` `/wanted/pick`
- 로그인 필요, 글쓴이만. 비로그인이면 flash `제안을 고르려면 로그인해 주세요.` 후 `auth_login`으로 redirect
- POST: `wanted_id, offer_id`
- 검사 순서와 결과
  1. `wanted_id` 형식이 틀리면 404
  2. DB에 연결하지 못하면 flash `지금은 저장할 수 없어요.`
  3. 글이 없으면 404, 글쓴이가 아니면 403
  4. `state`가 `open`이 아니면 `이미 제안을 고른 글이에요.`
  5. `offer_id` 형식이 틀리거나 그 글이 받은 제안이 아니면 `제안을 찾을 수 없어요.`
  - 404·403이 아닌 실패는 flash(분류 `error`) 후 `wanted_detail(id=wanted_id)`로 redirect합니다
- 성공: 글의 `picked_offer_id`와 `state=done`**만** 저장하고, flash `제안을 골랐어요.` 후 `wanted_detail(id=wanted_id)`로 redirect
  - 약속(reservations)·채팅방은 만들지 않습니다. 다시 고르기(취소)는 없습니다
- 상세 화면의 고르기 폼: `<form method="post" action="{{ url_for('wanted_pick') }}">` 안에 `<input type="hidden" name="wanted_id" value="{{ post.id }}">`와 `<input type="hidden" name="offer_id" value="{{ offer.id }}">`를 넣어 보냅니다.

### `auth_login` `/login`
- POST: `user_id, password` → 성공하면 `session['id']`를 넣고 `product_list`로 redirect
- 실패하면 flash 후 같은 화면

### `auth_signup` `/signup`
- POST: `user_id, password, password_confirm, email, auth_code, phone`(선택)
- 성공하면 `auth_login`으로 redirect
- 실패: 같은 템플릿에 `form`(`user_id, email, phone`), `errors`(`user_id, password, password_confirm, email, auth_code, general`)를 넘겨 400으로 다시 표시
- 메일 인증: `static/js/auth.js`가 '인증 요청'은 `auth_send_code`(`POST /signup/code`, 필드 `email`), '코드 확인'은 `auth_verify_code`(`POST /signup/verify`, 필드 `email, auth_code`)로 보내고, 응답 본문(안내 문구)을 그대로 표시합니다. 응답이 200이 아니면 오류로 표시합니다
- 메일 인증 유효 시간: 인증을 마친 시점부터 30분 안에 가입해야 합니다. 30분이 지나면 `errors.auth_code`로 400을 반환하고, 처음부터 다시 인증해야 합니다
- 인증을 끝낸 뒤 다른 오류로 다시 표시할 때는 템플릿이 `session['email_verification']`의 `verified, email`을 읽어 인증 완료 상태를 유지합니다
- 아이디 중복 확인 버튼은 없습니다. 가입하기를 누르면 `errors.user_id`로 표시합니다

### `auth_send_code` `/signup/code`
- POST: `email`
- 성공:
  - 인증 코드를 이메일로 발송하고 세션에 인증 정보(email, code_hash, expires_at, verified, attempts)를 저장한 뒤 성공 메시지를 200으로 반환
  - 메일 설정(.env)이 없으면 메일을 보내지 않고 200과 함께 본문에 개발용 인증 코드를 메시지로 반환
- 실패: 
  - 이메일 형식이 올바르지 않거나 지원하는 학교 이메일(ewhain.net, ewha.ac.kr)이 아닌 경우 오류 메시지를 400으로 반환
  - 이미 가입된 이메일인 경우 오류 메시지를 400으로 반환
  - 인증 메일 발송 중 오류가 발생한 경우 오류 메시지를 500으로 반환

### `auth_verify_code` `/signup/verify`
- POST: `email, auth_code`
- 성공하면 입력한 인증 코드가 일치하는지 확인하고, 세션의 인증 상태를 verified=True로 변경하고 가입 제출 마감 시각(signup_expires_at, 인증 시점부터 30분)을 저장한 뒤 성공 메시지를 200으로 반환
- 실패: 
  - 인증 코드 발급 이력이 없는 경우 오류 메시지를 400으로 반환
  - 인증 요청한 이메일과 입력한 이메일이 일치하지 않는 경우 오류 메시지를 400으로 반환
  - 인증 코드가 만료된 경우(발급 후 5분) 세션의 인증 정보를 삭제하고 오류 메시지를 400으로 반환
  - 인증 코드가 숫자 6자리가 아닌 경우 오류 메시지를 400으로 반환
  - 입력한 인증 코드가 발급된 인증 코드와 일치하지 않는 경우 시도 횟수를 1회 증가시키고 오류 메시지를 400으로 반환
  - 인증 코드 입력에 5회 실패한 경우 세션의 인증 정보를 삭제하고 재발급을 요청하는 오류 메시지를 400으로 반환

### `auth_logout` `/logout`
- `session`에서 `id`를 지우고 `product_list`로 redirect

### `my_index` `/my`
- 로그인 필요. 비로그인이면 flash 후 `auth_login`으로 redirect
- 쿼리: `tab` deals·mine·wanted·likes (기본 deals). 처음에 열려 있을 탭입니다
- 템플릿에 넘길 값 (`my/index.html`)
  - `user`: `id, email`
  - `deals`: 내가 판매자이거나 구매자인 약속(reservations) 목록. 각 약속은 `id, product_name, wanted_id, seller, buyer, place, meet_at, price, state`
    - `state`: pending(수락 대기)·confirmed(약속 확정)·done(거래 완료). rejected는 넘겨도 화면에서 뺍니다
    - `meet_at`은 ISO 문자열입니다. `place`, `meet_at`이 없으면(경매·구해요) "채팅에서 정해요"로 보입니다
  - `my_products`: 내가 올린 상품. 상품 목록(`product_list`)의 `products`와 같은 모양 (경매 상품은 `bid_count, end_at, closed` 포함)
  - `my_wanted`: 내가 쓴 구해요 글. 구해요 목록(`wanted_list`)의 `items`와 같은 모양 (`id, name, budget, due_date, img_path, state, offers, when`)
  - `liked_products`: 내가 찜한 상품. `my_products`와 같은 모양
- 링크와 폼
  - 내 상품: 고정가 → `my_manage(name)`, 진행 중인 경매 → `auction_detail(name)`, 마감된 경매 → `auction_end(name)`
  - 내 구해요: `wanted_detail(id)`
  - 내 찜의 ♥ 버튼: `product_like`로 POST(`name`). 처리 후 상품 상세로 이동합니다
  - 약속 수락·거절: 판매자에게 `pending` 약속일 때만 보입니다 → `reservation_decide`

### `reservation_decide` `/reservation/decide`
- POST: `reservation_id`, `decision`(`accepted` 또는 `rejected`) — `auction_decide`와 같은 값입니다
- 로그인 필요. 비로그인이면 flash 후 `auth_login`으로 redirect
- 그 약속의 판매자만 결정할 수 있고, `state`가 `pending`일 때만 처리합니다
- 수락: `state=confirmed`, `decided_at` 저장, 상품 `sale_status=hold`
- 거절: `state=rejected`, `decided_at` 저장
- 처리 후 `my_index`(`tab=deals`)로 redirect + flash. 실패하면 flash 분류가 `error`입니다
- 채팅 화면(#75)의 "약속 수락"도 이 라우트를 씁니다

## FE와 BE 필드 이름 대응 (#24, #28)

BE(`apps/be`)는 이 문서의 라우트 함수 이름과 경로를 그대로 쓰므로, 예전 실습용 루트 `app.py`와의 라우트 대응표는 지웠습니다.
예전에 이름이 달랐던 필드는 아래처럼 정리됐습니다.

| 화면 | FE 필드 | BE | 상태 |
| --- | --- | --- | --- |
| 로그인·회원가입 | `user_id`, `password` | 같은 이름으로 받음 (예전 `id`, `pw`) | 맞춤 |
| 회원가입 | `nickname` 없음 | `nickname`을 받지 않음 | 맞춤 |
| 회원가입 | `email`, `phone` | 저장함 | 맞춤 |
| 회원가입 | `auth_code` | 메일 인증을 끝낸 세션인지 확인함 | 맞춤 |
| 상품 등록 | `description` | 저장함 | 맞춤 |
| 상품 등록 | `email` 없음 | `email`을 받지 않음 | 맞춤 |
| 상품 등록 | `seller` | 받지 않고 `session['id']`를 씀. 로그인해야 등록 화면에 들어갈 수 있어 FE 칸은 읽기 전용으로 보임 | 맞춤 |
| 상품 | `sale_status`, `kind` | 저장함 | 맞춤 |
| 상품 상세 | 찜 버튼 | `product_like` (POST `name`) | 맞춤 (#28) |
| 상품 상세 | 리뷰 쓰기 버튼 조건 | BE는 거래 완료를 확인하지 않고 본인 상품·중복 리뷰만 막음 | 맞춤 (#28) |
| 리뷰 작성 | `product_name, rating, title, content, photo` | 같은 이름으로 받음. `reviewer`는 보내도 BE가 `session['id']`를 씀 | 맞춤 |
| 리뷰 등록 완료 | `review`의 `reviewer, product_name, rating, title, content, photo` | 같은 이름으로 저장함 | 맞춤 |

## 링크 연결 현황

| 출발 | 링크 | 라우트 |
| --- | --- | --- |
| 헤더 | 로고, 상품·구해요·리뷰·채팅·마이 탭, 상품 등록, 로그인, 로그아웃 | `product_list` `wanted_list` `review_list` `chat_room` `my_index` `product_new` `auth_login` `auth_logout` |
| 상품 목록 | 상품 카드(고정가·경매·마감된 경매), 필터 폼, 페이지 번호 | `product_detail(name)` `auction_detail(name)` `auction_end(name)` `product_list` |
| 상품 상세 | 찜(폼), 판매자 리뷰 보기, 리뷰 쓰기(판매자 본인 제외), 문의 및 약속 잡기 폼 | `product_like` `review_list(seller)` `review_new(name)` `product_reserve` |
| 상품 등록 | 폼, 취소 | `product_new` `product_list` |
| 리뷰 목록 | 리뷰 쓰기, 리뷰 카드 | `review_new` `review_detail(name)` |
| 리뷰 상세 | 리뷰 목록으로 | `review_list` |
| 리뷰 작성 | 폼, 취소 | `review_new` `review_list` |
| 리뷰 등록 완료 | 상품 둘러보기, 리뷰 목록으로 | `product_list` `review_list` |
| 구해요 목록 | 구해요 글쓰기, 분류 칩(`?category=`), 글 카드, 페이지 번호 | `wanted_new` `wanted_list` `wanted_detail(id)` |
| 구해요 상세 | 목록으로, 정렬 칩(`?sort=`), 제안 보내기 폼, 제안 고르기 폼 | `wanted_list` `wanted_detail(id)` `wanted_offer` `wanted_pick` |
| 구해요 글쓰기 | 폼, 취소 | `wanted_new` `wanted_list` |
| 내 상품 관리 | 상품 페이지 보기, 변경 내용 저장(폼), 취소, 마이페이지로 | `product_detail(name)` `my_manage(name)` `my_index` |
| 로그인 | 폼, 회원가입 | `auth_login` `auth_signup` |
| 회원가입 | 폼, 로그인 | `auth_signup` `auth_login` |
| 채팅 | 채팅방 선택, 메시지 전송 폼 | `chat_room` |

리뷰 상세의 상품 카드 → 상품 상세 링크는 허제인 담당 작업으로 남겨 두었습니다. (`url_for('product_detail', name=상품명)`)
