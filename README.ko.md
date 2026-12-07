# ui taste

[English](README.md) · **한국어**

> 코딩 에이전트에게 "좋은 디자인"이 무엇인지 보여 주세요. 디자인으로 잘 알려진 제품(Linear, Stripe, Vercel, Anthropic, Cursor, Figma, Apple, Teenage Engineering…)의 실제 화면 라이브러리, 각 라이브 페이지에서 직접 측정한 토큰, 레퍼런스 검색, 그리고 에이전트가 렌더링한 결과물에 대한 안티-슬롭(anti-slop) 리뷰를 담은 Claude Code 스킬입니다.

에이전트는 매번 같은 인터페이스를 만듭니다. 보라색 그라데이션 히어로, 이모지 아이콘이 들어간 가운데 정렬 카드 세 장, 어디에나 Inter, 모든 요소에 그림자. ui taste는 이런 기본값을 근거(evidence)로 대체합니다.

![라이브러리의 랜딩 페이지](docs/landing-1.jpg)

## 작동 방식

Claude가 인터페이스를 만들거나 리뷰할 때, 이 스킬은 다음 순서를 따르게 합니다.

1. **살펴보기**: 먼저 프로젝트 자체의 디자인 시스템(DESIGN.md, 토큰, Tailwind 설정, 컴포넌트)을 확인합니다. 레퍼런스보다 항상 프로젝트가 우선입니다.
2. **레퍼런스**: 구체적인 결정이 필요할 때만 찾습니다. `find_refs.py "pricing page with comparison table"`은 가장 적합한 화면을 최대 세 개까지, 스크린샷과 라이브 페이지에서 측정한 토큰과 함께 돌려줍니다.
3. **만들기**: 프로젝트의 컴포넌트로, 테이스트 규칙(서체 패밀리 하나, 제대로 된 타입 스케일, 중립적인 서피스와 액센트 하나, 라운드 값 체계 하나, 실제 콘텐츠만)에 따라 만듭니다.
4. **리뷰**: 렌더링된 화면을 1440px과 390px에서 안티-슬롭 체크리스트로 점검하고, 발견된 문제를 고칩니다.

프로젝트에 디자인 시스템이 없거나 정리가 안 되어 있다면, 스킬이 `references/design-systems.md`(토큰 레이어, 역할이 정해진 12단계 컬러 스케일, 타입 역할, 간격, 라운드, 엘리베이션, 모션, 컴포넌트 상태)로 시스템을 세우고 `assets/DESIGN.md`에 기록합니다. 이때 라이브러리에 있는 최고의 공개 디자인 시스템(Vercel Geist, GitHub Primer, IBM Carbon, Material 3, Radix, shadcn/ui, Atlassian, GOV.UK, Apple HIG…)을 레퍼런스로 씁니다.

레퍼런스는 근거일 뿐 템플릿이 아닙니다. Claude는 화면 뒤에 있는 결정(위계, 밀도, 리듬)을 가져올 뿐, 로고나 카피, 레이아웃을 가져오지 않습니다.

## 검색 결과 예시

```
$ python3 scripts/find_refs.py "linear pricing" --limit 1
query: linear pricing

## 1. Linear · pricing
url: https://linear.app/pricing  ·  captured 2026-11-22
desktop: …/ui-taste/library/screens/linear-pricing-desktop.jpg  (1440x3600)
patterns: dark, pricing-4-tier, comparison-table, billing-toggle-per-plan
why: Four plans in plain columns with no card boxes: name, price, one line, a checklist. Only the Business button is filled. The billed-yearly toggle sits inside each paid column, right where the price changes.
fonts: Inter Variable
type: h1 Inter Variable 48px/1 w510 ls -1.056px · h2 Inter Variable 72px/1 w510 ls -1.584px · body Inter Variable 15px/1.6 w400 ls -0.165px
colours: bg #08090a · surfaces #08090a, #5e6ad2, #e5e5e6, #ffffff · text #d0d6e0, #8a8f98, #f7f8f8, #08090a
button: "Sign up" bg #e5e5e6 text #08090a radius 9999px height 32px padding-x 12px Inter Variable 13px w510
content max-width: 1436px
```

그다음 Claude는 Read 도구로 스크린샷을 열어 직접 보고 나서 결정합니다.

## 라이브러리

1,100개가 넘는 사이트와 디자인 시스템에서 가져온 1,200개 이상의 페이지가 있고, 모두 데스크톱과 모바일로 캡처되어 있습니다. 페이지 유형(랜딩, 가격, 대시보드, 앱 화면, 상태 페이지, 디자인 시스템, 404, 소개, 채용, 문의, 연동, 개발자, 브랜드, 인증, 제품, 변경 로그, 문서, 고객 사례, 블로그)별 전체 목록과 정확한 수치는 [영어 README의 표](README.md#the-library)에 있고, 사이트 [uitaste.dev](https://www.uitaste.dev)에서 바로 둘러볼 수 있습니다.

모든 화면은 1440px(데스크톱, 상단 3600px)과 390px(모바일)로 캡처하며, 쿠키 배너는 거부하고 채팅 위젯은 숨깁니다. 토큰은 브라우저의 computed style에서 읽습니다. 폰트, h1/h2/h3/본문 크기, 행간과 자간, 면적 기준의 배경·서피스·텍스트 색상, 버튼의 채움색·라운드·높이·패딩, 콘텐츠 너비가 여기에 포함됩니다.

### 랜딩 페이지

![랜딩 페이지 1](docs/landing-1.jpg)

![랜딩 페이지 2](docs/landing-2.jpg)

![랜딩 페이지 3](docs/landing-3.jpg)

나머지 시트(`docs/landing-4.jpg` … `docs/landing-38.jpg`)는 [영어 README](README.md#landing-pages)에 있습니다.

### 모바일

![모바일 캡처](docs/mobile.jpg)

### 가격 페이지

![가격 페이지](docs/pricing.jpg)

### 대시보드

![대시보드](docs/dashboard.jpg)

## 랜딩 페이지 만들기

랜딩 페이지를 요청하면 스킬은 템플릿부터 꺼내지 않습니다. 먼저 재료를 찾습니다. 이 제품만 하는 일, 제품 고유의 매체, 고객의 세계. 그다음 서로 다른 세 방향(포스터, 컬러 필드, 제품 자체가 히어로, 오브젝트와 사진, 에디토리얼, 일러스트 세계, 브루탈리즘, 이미지 샌드위치…)에서 콘셉트 세 개를 제안하고, 하나를 추천하며, 다른 제품의 사이트에 놓이면 어색해 보일 시그니처 무브를 더합니다. 리뷰는 스왑 테스트로 마무리합니다. 경쟁사 로고를 붙였을 때 페이지가 더 이상 성립하지 않아야 합니다. 과정은 `skills/ui-taste/references/landing-concepts.md`에 있습니다.

랜딩은 아름다움과 함께 스크린샷으로 남을 만한 순간도 갖춰야 합니다. 스펙터클 패스(spectacle pass)는 첫 화면에서 스케일, 깊이(타이포 앞을 지나는 컷아웃), 컬러 필드, 모션 중 두 가지를 밀어붙이되, 우아함을 기준으로 삼습니다.

사진, 작품, 일러스트는 클라이언트의 것입니다. 스킬은 절대 가짜로 만들지 않습니다. 브랜드가 이미 가진 이미지를 쓰고, 나머지는 아트 디렉션 브리프가 담긴 이미지 슬롯으로 설계합니다(빈 슬롯에는 가짜 이미지 대신 브리프가 보입니다). 클라이언트가 파일을 넣으면 `scripts/slots.py`가 각 이미지를 측정해(비율, 밝기, 텍스트 색, 팔레트) 크롭, 텍스트 색, 베일, 액센트를 이미지에 맞춥니다. 아직 아무것도 없다면 `scripts/find_art.py`가 The Met이나 클리블랜드 미술관에서 퍼블릭 도메인 회화·판화·사진을 크레딧과 함께 빌려옵니다(CC0만). `backdrop.py`로 전경을 오려 제품 앞을 지나가게 할 수도 있습니다. 사이트의 고정 데모는 이렇게 반 고흐의 *사이프러스가 있는 밀밭* 위에 서 있습니다. 자세한 내용은 `skills/ui-taste/references/imagery.md`를 보세요.

이미지 샌드위치는 그 방향 중 하나로, 별도의 레시피(`references/landing-recipe.md`), 레퍼런스 랜딩 여덟 개(`find_refs.py "image sandwich"`), 템플릿(`assets/landing-hero/`), 이미지 준비용 `scripts/backdrop.py`가 있습니다.

## 라이브러리 둘러보기

[uitaste.dev](https://www.uitaste.dev)에서 라이브러리를 바로 볼 수 있습니다. 로컬에서는 `site/`에 스킬 소개 페이지(`index.html`, 스스로를 측정하는 페이지: M을 눌러 보세요)와 라이브러리(`library.html`)가 있습니다. 라이브러리에는 컬렉션(다크 히어로, 세리프와 에디토리얼, 일러스트 세계, 가격 페이지, 디자인 시스템…), 검색, 페이지 유형과 패턴 필터, 데스크톱·모바일 전환이 있고, 화면을 열면 라이브러리에 들어간 이유, 폰트, 타입 스케일, 색상(클릭해 복사), 측정한 스타일로 다시 만든 버튼을 볼 수 있습니다. 화살표 키로 화면을 이동하고, `/`로 검색창에 포커스합니다.

```bash
open site/index.html          # 소개 페이지, 서버 필요 없음
open site/library.html        # 라이브러리
python3 site/build.py         # 화면을 추가한 뒤: 썸네일과 데이터 생성
```

![갤러리](docs/site.jpg)

## 설치

### Claude Code (플러그인)

```
/plugin marketplace add rob1-alt/ui-taste
/plugin install ui-taste@ui-taste
```

그다음 이렇게 요청하세요. `Redesign our pricing page`, `This dashboard looks generic, fix it`, 또는 `/ui-taste:ui-taste`로 직접 호출합니다. 한국어로 요청해도 됩니다(예: `가격 페이지를 다시 디자인해 줘`).

### 수동 설치

```bash
git clone https://github.com/rob1-alt/ui-taste.git
cp -r ui-taste/skills/ui-taste ~/.claude/skills/ui-taste
```

검색에는 Python 3만 있으면 됩니다. 새 화면을 캡처하려면 다음이 필요합니다.

```bash
pip install playwright pillow
python3 -m playwright install chromium
```

## 내 화면 추가하기

```bash
cd skills/ui-taste/scripts
python3 capture.py https://example.com/pricing --site Example --type pricing \
  --tags "pricing-3-tier,comparison-table" --note "What is worth learning from it"
python3 capture.py --batch sources.json           # 라이브러리 전체 새로 고침
python3 contact_sheet.py ../../../docs            # 위의 시트 다시 만들기
```

화면은 어떤 결정을 가르쳐 줄 때만 추가하고, 노트는 설명이 아니라 교훈으로 쓰세요.

## 저장소 구조

```
.claude-plugin/            플러그인과 마켓플레이스 매니페스트
skills/ui-taste/
  SKILL.md                 Claude가 따르는 워크플로
  references/
    taste-rules.md         라이브러리 화면들의 공통점
    anti-slop.md           리뷰 체크리스트
    brief-template.md      화면을 만들기 전의 짧은 브리프
    design-systems.md      디자인 시스템을 세우거나 정리하는 법
    landing-concepts.md    개성 있는 랜딩: 실제 에셋, 세 가지 콘셉트, 시그니처 무브
    imagery.md             이미지 슬롯, 아트 디렉션, 클라이언트 이미지에 맞추기
  assets/
    DESIGN.md              디자인 시스템을 기록하는 템플릿
  scripts/
    find_refs.py           라이브러리 검색
    capture.py             화면 추가·새로 고침 (Playwright)
    contact_sheet.py       README 시트 생성
    slots.py               이미지 슬롯 목록, 클라이언트 이미지 측정
    find_art.py            퍼블릭 도메인 작품 (The Met, Cleveland), 시트, 크레딧
    sources.json           라이브러리의 페이지 목록
  library/
    index.json             화면, 패턴, 노트, 측정한 토큰
    screens/               데스크톱·모바일 캡처
site/                      소개 페이지(index.html), 라이브러리(library.html), build.py, thumbs/
web/                       uitaste.dev (Next.js)
docs/                      README용 컨택트 시트
```

## 권리

코드, 스크립트, 작성된 레퍼런스, 라이브러리 메타데이터(태그, 노트, 측정한 토큰)는 MIT 라이선스입니다(`LICENSE` 참고).

스크린샷은 그렇지 않습니다. 각 스크린샷은 그 페이지를 만든 회사의 것입니다. 디자이너가 무드보드를 모으듯 학습용 디자인 레퍼런스로 여기에 있을 뿐입니다. 공개 페이지를 축소 캡처한 것이고, 각각 무엇을 배울 수 있는지 노트가 달려 있으며, 템플릿으로 쓰이지 않습니다. 자신의 것처럼 재배포하거나 로고, 카피, 아트워크를 사용하지 마세요. 라이브러리에 있는 페이지의 소유자로서 삭제를 원하시면 이슈를 열거나 `.claude-plugin/plugin.json`에 있는 주소로 메일을 보내 주세요. 바로 제외하겠습니다.

`scripts/sources.json`에 모든 페이지의 URL이 있으므로, 라이브러리를 복사하는 대신 `capture.py --batch sources.json`으로 로컬에서 전부 다시 캡처할 수 있습니다.
