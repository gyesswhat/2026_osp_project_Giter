<div align="center">

<img alt="BoughtIT" src=".github/assets/readme/cover.jpg" width="100%" />

### 벗과 벗을 잇는 이화 마켓, 벗잇(BoughtIT)

이화인끼리 물건을 사고파는 교내 중고거래 서비스입니다.<br />
등록과 리뷰 사이의 빈칸을 경매, 구해요, 채팅과 약속으로 채워, 가격을 정하고 필요한 물건을 찾고 만나서 거래하는 과정까지 한곳에서 이어 줍니다.

<sub><b>2026-2</b> 오픈소스소프트웨어플랫폼 팀 프로젝트 &nbsp;&nbsp;|&nbsp;&nbsp; <b>TEAM</b> 깃털(git-er)</sub>

<br /><br />

<img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
<img src="https://img.shields.io/badge/Flask-000000?style=flat-square&logo=flask&logoColor=white" alt="Flask" />
<img src="https://img.shields.io/badge/Jinja-B41717?style=flat-square&logo=jinja&logoColor=white" alt="Jinja" />
<img src="https://img.shields.io/badge/Tailwind%20CSS-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white" alt="Tailwind CSS" />
<img src="https://img.shields.io/badge/Firebase%20Realtime%20DB-FFCA28?style=flat-square&logo=firebase&logoColor=black" alt="Firebase Realtime Database" />
<img src="https://img.shields.io/badge/pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white" alt="pytest" />
<img src="https://img.shields.io/badge/License-MIT-3D5AFE?style=flat-square" alt="MIT License" />

[기술 블로그](https://gyesswhat.dev/2026_osp_project_Giter/) | [라우트 경로표](./apps/fe/ROUTES.md) | [DB 설계](./apps/be/schema.dbml) | [기여 가이드](./CONTRIBUTING.md)

</div>

<br />

## 소개

<div align="center">
<img alt="등록과 리뷰 사이" src=".github/assets/readme/flow.jpg" width="100%" />
</div>

<br />

| 기능 | 하는 일 |
| --- | --- |
| 가입과 로그인 | 이화인 메일(`ewhain.net`, `ewha.ac.kr`) 인증 코드를 받아야 가입할 수 있습니다. 비밀번호는 해시로만 저장합니다 |
| 상품 | 상품을 등록하고, 목록에서 검색, 필터, 정렬로 찾고, 상세에서 찜합니다 |
| 리뷰 | 거래한 상품에 별점과 사진으로 리뷰를 남기고, 판매자별 리뷰와 평균 별점을 봅니다 |
| **가격을 잇다** (경매) | 가격을 정하지 않고 기간 동안 제안을 받습니다. 마감 후 판매자가 최고 제안을 수락하거나 다시 올립니다 |
| **필요를 잇다** (구해요) | 필요한 물건과 예산을 올리면 가진 사람이 제안하고, 글쓴이가 하나를 고릅니다 |
| **만남을 잇다** (채팅과 약속) | 상품 상세에서 문의하면 채팅방이 열리고, 판매자가 약속을 수락하면 상품이 예약중이 됩니다 |
| 마이페이지 | 내 거래와 약속, 내 상품, 내 구해요, 찜 목록을 보고, 판매 상태와 거래 완료를 관리합니다 |

<br />

<table>
  <tr>
    <td align="center" width="33%"><img src=".github/assets/readme/feature-price.jpg" alt="가격을 잇다" /><br /><sub><b>가격을 잇다</b><br />경매 제안과 마감</sub></td>
    <td align="center" width="33%"><img src=".github/assets/readme/feature-need.jpg" alt="필요를 잇다" /><br /><sub><b>필요를 잇다</b><br />구해요 글과 제안</sub></td>
    <td align="center" width="33%"><img src=".github/assets/readme/feature-meet.jpg" alt="만남을 잇다" /><br /><sub><b>만남을 잇다</b><br />채팅과 약속</sub></td>
  </tr>
</table>

<br />

## 주요 화면

<table>
  <tr><th colspan="3">필수 페이지</th></tr>
  <tr>
    <td align="center" width="33%"><img src=".github/assets/readme/screen-auth.jpg" alt="가입과 로그인" /><br /><sub><b>가입과 로그인</b></sub></td>
    <td align="center" width="33%"><img src=".github/assets/readme/screen-product.jpg" alt="상품 목록과 등록" /><br /><sub><b>상품 목록과 등록</b></sub></td>
    <td align="center" width="33%"><img src=".github/assets/readme/screen-detail.jpg" alt="상품 상세" /><br /><sub><b>상품 상세</b></sub></td>
  </tr>
  <tr><th colspan="3">리뷰와 팀 특화 페이지</th></tr>
  <tr>
    <td align="center" width="33%"><img src=".github/assets/readme/screen-review.jpg" alt="리뷰" /><br /><sub><b>리뷰</b></sub></td>
    <td align="center" width="33%"><img src=".github/assets/readme/screen-auction.jpg" alt="경매" /><br /><sub><b>경매</b></sub></td>
    <td align="center" width="33%"><img src=".github/assets/readme/screen-wanted.jpg" alt="구해요" /><br /><sub><b>구해요</b></sub></td>
  </tr>
</table>

페이지마다 고유 URL이 있고, 전체 목록은 [라우트 경로표](./apps/fe/ROUTES.md)에 있습니다.

<br />

## 구조

FE와 BE가 한 저장소에 있습니다. BE(Flask)가 `apps/fe`의 Jinja 템플릿과 static을 그대로 렌더링하므로 서버는 하나만 실행합니다.

<div align="center">

```mermaid
flowchart LR
  browser["브라우저"] -->|"폼 전송, 페이지 요청"| flask["Flask 서버<br/>apps/be"]
  flask -->|"render_template"| tpl["Jinja 템플릿<br/>apps/fe/templates"]
  flask -->|"pyrebase4"| fb[("Firebase<br/>Realtime Database")]
  flask -->|"사진 파일"| up[("apps/fe/static/uploads")]
  flask -->|"인증 코드 메일"| smtp["Gmail SMTP"]
```

</div>

- **로그인 유지:** 로그인한 아이디를 Flask 세션(`session["id"]`)에 저장해, 페이지를 옮겨도 로그인 상태가 이어집니다.
- **DB:** Firebase Realtime Database의 최상위 노드 11개를 씁니다. 필수 기능 4개(`users` `products` `likes` `reviews`)와 팀 특화 기능 7개(`auctions` `bids` `wanted` `offers` `reservations` `chat_rooms` `chat_messages`)입니다.
- **사진:** `static/uploads/`에 파일로 저장하고, DB에는 파일명만 넣습니다.

<div align="center">
<img alt="DB 구조" src=".github/assets/readme/db.jpg" width="100%" />
</div>

<br />

## 실행 방법

Python 3.10 이상이 필요합니다.

```bash
git clone https://github.com/gyesswhat/2026_osp_project_Giter.git
cd 2026_osp_project_Giter/apps/be
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

브라우저에서 http://127.0.0.1:5001 에 접속합니다.

| 상황 | 동작 |
| --- | --- |
| `authentication/firebase_auth.json`이 있을 때 | Firebase에 연결합니다. 웹 앱 config(`databaseURL` 포함)를 JSON으로 저장한 파일이며, 저장소에는 올리지 않습니다 |
| 설정 파일이 없을 때 | 더미 데이터로 실행합니다. 화면 확인은 이 상태로도 할 수 있습니다 |
| `apps/be/.env`에 `MAIL_USER`, `MAIL_PASSWORD`가 있을 때 | 가입할 때 Gmail SMTP로 인증 코드 메일을 보냅니다. 없으면 메일을 보내지 않습니다 |

### 데모 데이터

발표용 계정, 상품, 경매, 리뷰를 한 번에 넣는 스크립트가 있습니다. **연결된 DB의 노드를 삭제한 뒤 다시 저장하므로** 실행 전에 [demo/README.md](./apps/be/demo/README.md)를 먼저 확인합니다.

```bash
cd apps/be
python demo/seed.py
```

### 테스트

```bash
cd apps/be
pytest
```

테스트는 Firebase 대신 메모리 DB(`FakeDb`)를 써서 실제 DB를 바꾸지 않습니다.

<br />

## 폴더 구조

```text
2026_osp_project_Giter/
├─ apps/
│  ├─ be/                  Flask 서버 (apps/be/README.md)
│  │  ├─ app.py            실행 파일
│  │  ├─ core.py           Flask 앱, Firebase 연결, 공통 함수
│  │  ├─ routes/           auth, product, review, auction, wanted, chat, my
│  │  ├─ demo/             발표용 데이터와 초기화 스크립트
│  │  ├─ schema.dbml       DB 설계
│  │  └─ test_*.py         pytest
│  └─ fe/                  Jinja 템플릿과 static (apps/fe/README.md)
│     ├─ templates/        도메인별 화면과 공통 매크로
│     ├─ static/           CSS, JS, 이미지, 업로드 사진
│     ├─ ROUTES.md         라우트 이름, 경로, 폼 필드 경로표
│     └─ preview.py        BE 없이 화면만 보는 미리보기 서버 (포트 5002)
├─ blog/                   팀 기술 블로그 (GitHub Pages)
├─ .github/                이슈, PR 템플릿, CODEOWNERS, 블로그 배포 워크플로
├─ app.py, templates/, static/, database.py   수업 실습 코드 (프로젝트와 별개)
├─ CONTRIBUTING.md
└─ LICENSE
```

<br />

## 협업 방식

- **이슈와 브랜치:** 작업마다 이슈를 만들고 `feat/#43-be-chat-api`처럼 이슈 번호가 들어간 브랜치에서 작업합니다.
- **커밋:** `feat(fe): 로그인 화면 추가` 형식의 Conventional Commits를 쓰고, Lefthook이 커밋할 때 형식을 검사합니다.
- **리뷰:** 모든 변경은 PR로 올리고, CODEOWNERS가 경로별 담당자를 리뷰어로 자동 지정합니다.

자세한 규칙은 [CONTRIBUTING.md](./CONTRIBUTING.md)에 있습니다.

<br />

## Team

<div align="center">

<table>
  <tr>
    <td align="center" width="150"><a href="https://github.com/dev-ldy03"><img src="https://github.com/dev-ldy03.png?size=300" width="120" alt="이다영" /><br /><b>이다영</b></a><br /><sub>FE, 발표</sub></td>
    <td align="center" width="150"><a href="https://github.com/pyprei"><img src="https://github.com/pyprei.png?size=300" width="120" alt="김채원" /><br /><b>김채원</b></a><br /><sub>FE, 발표</sub></td>
    <td align="center" width="150"><a href="https://github.com/jannie124"><img src="https://github.com/jannie124.png?size=300" width="120" alt="허제인" /><br /><b>허제인</b></a><br /><sub>FE</sub></td>
    <td align="center" width="150"><a href="https://github.com/gyesswhat"><img src="https://github.com/gyesswhat.png?size=300" width="120" alt="김겨레" /><br /><b>김겨레</b></a><br /><sub>BE, DESIGN</sub></td>
    <td align="center" width="150"><a href="https://github.com/m00nsh"><img src="https://github.com/m00nsh.png?size=300" width="120" alt="문소현" /><br /><b>문소현</b></a><br /><sub>BE</sub></td>
    <td align="center" width="150"><a href="https://github.com/SoJeong5"><img src="https://github.com/SoJeong5.png?size=300" width="120" alt="오소정" /><br /><b>오소정</b></a><br /><sub>BE</sub></td>
  </tr>
</table>

</div>

<br />

## License

[MIT License](./LICENSE)로 공개합니다. 데모 상품 사진의 출처와 라이선스는 [demo/README.md](./apps/be/demo/README.md#3-사진-출처)에 있습니다.
