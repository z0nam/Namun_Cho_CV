# CV 유지보수 가이드 (Maintenance Context)

이 저장소는 조남운(Namun Cho)의 CV를 `cv.yaml` 한 곳에서 관리하고, 웹 페이지와 LaTeX(XeLaTeX) PDF를 생성합니다. 본 문서는 향후 일관된 업데이트를 위한 작업 절차를 정리합니다.

---

## 1. 저장소 구조

```
.
├── cv.yaml                  # ★ CV 데이터 원본 (국/영 병기)
├── tools/build.py           # 생성기: cv.yaml → src/*.tex + index.html
├── templates/
│   ├── cv.tex.in            # tex 틀 (프리앰블·헤더·푸터)
│   └── index.html.in        # 웹 틀 (CSS·언어 전환 JS 인라인, 외부 CDN 없음)
├── src/                     # 생성된 LaTeX — 직접 수정 금지
│   ├── namun_cv.tex         # 국문
│   ├── namun_cv_en.tex      # 영문
│   └── namun_cv_pic2.tex    # 사진 포함 국문 (src/passport.zonam.jpg 필요, git 제외)
├── index.html               # 생성된 웹 CV (GitHub Pages 진입점) — 직접 수정 금지
├── namun_cv.pdf, namun_cv_en.pdf   # 루트 PDF (외부 링크 호환, 웹의 다운로드 버튼이 가리킴)
├── build/                   # PDF 빌드 산출물
├── index_kr.html, namun_cv.html, namun_cv_en.html  # 옛 주소 → index.html?lang=.. 리다이렉트
├── master.md                # 항목별 근거·메모
├── context.md               # 본 파일
├── Makefile, requirements.txt, .nojekyll
├── .github/workflows/check.yml     # 생성물 최신 여부 검사 (PDF는 빌드 안 함)
└── papers/                  # 발표 논문 / 보고서 원문
    ├── journal/  conference/
    └── jri-reports/{study,brief}/
```

## 2. 데이터 원본: `cv.yaml`

모든 CV 항목은 `cv.yaml` 한 곳에서 고칩니다. 순서는 다음과 같습니다.

1. `cv.yaml` 수정 (확인 근거가 있으면 `master.md` 에 메모).
2. `make` — tex 3종·index.html 생성 후 PDF 빌드. (TeX 없이 웹만이면 `make gen`)
3. 생성물(`src/*.tex`, `index.html`, PDF)까지 함께 커밋. CI(`check.yml`)가 생성물이 `cv.yaml` 과 어긋나면 실패합니다.

### 2.1 스키마

- `profile`: 이름·소속·주소·연락처. 헤더에 쓰임.
- `sections`: 위에서 아래 순서 그대로 출력. 각 섹션:
  - `id`, `level` (1 = `\section*`, 2 = `\subsection*`), `title: {ko, en}`
  - `format`: 항목 모양. `position` · `interests` · `education` · `dissertation` · `journal` · `book` · `magazine` · `conference` · `report` · `project` · `text` · `skills`
  - `defaults`: 섹션 안 모든 항목에 깔리는 기본값 (예: 보고서 `venue: 제주연구원`)
  - `last_break: false` → 마지막 줄에 `\\` 를 붙이지 않음 (원래 tex 모양 유지용), `newpage_after: true` → 섹션 뒤 `\newpage`
- 항목 공통 필드:
  - 값이 국/영 같으면 문자열, 다르면 `{ko: ..., en: ...}`
  - `year`, `title`, `venue`, `detail`(권·호·쪽 / 호수), `note`(공저·역할 괄호)
  - `title_tr`: 영문 제목 항목의 국문 번역 → 국문판에만 `(…)` 로 붙음
  - `lang`: 원문 언어 → 영문판에만 `(English)` / `(Korean)` 로 붙음
  - `link`: 제목 링크 (국/영 다르면 `{ko, en}`). `jri: study/4142` / `jri: brief/4155` 는 제주연구원 목록 링크로 변환
  - `pdf`: 원문 PDF (저장소 상대경로 `papers/...` 또는 URL). **웹에만** `PDF` 배지로 표시, PDF CV에는 나오지 않음. 학회 발표는 조남운이 주발표(단독·제1발표)인 것만 채운다 (이슈 #8)
- `skills` 형식: 항목마다 `label: {ko, en}` 와 `text`(한 줄) 또는 `tools`(목록: `name`, `link`, `desc: {ko, en}`). 끝에 profile 의 GitHub 링크가 붙음.
- 텍스트 규칙: 범위는 en dash `–` (tex에서 `--` 로 변환), 따옴표는 `“ ”`, `*강조*` → `\emph` / `<em>`. `& % # _` 는 생성기가 이스케이프하므로 그대로 씁니다.

### 2.2 형식별 출력 규칙

| 형식 | 출력 (국문 예) |
|---|---|
| journal | ``제목''. \emph{학술지}, 권(호), 쪽. (공저 (역할)) |
| conference | ``제목'', 학회명. (공저) |
| report / project | ``제목'', 발간처 (공저) |
| magazine | ``제목'', \emph{잡지} 호수 (공저) |

새 모양이 필요하면 `tools/build.py` 의 `ENTRY_FORMATS` 에 함수를 추가합니다.

## 3. 빌드 (Build)

```bash
make            # 생성 + PDF (kr, en, 사진 있으면 pic)
make gen        # 생성만 (= make web)
make check      # 생성물 최신 여부 검사
make kr | en | pic
make clean
```

- Python 3 + PyYAML: `make` 가 `.venv` 를 만들고 `requirements.txt` 를 설치합니다.
- XeLaTeX (MacTeX), `kotex`, Hoefler Text / Optima / Monaco / NanumMyeongjo / AppleMyungjo 글꼴 (macOS 기준).
- 빌드 결과는 `build/` 에 생기고, 외부 링크 호환을 위해 루트(`namun_cv.pdf`, `namun_cv_en.pdf`)에도 복사됩니다.
- 사진판(`make pic`)은 `src/passport.zonam.jpg` 가 있을 때만 빌드하고, 없으면 건너뜁니다.

### 3.1 웹 배포 (GitHub Pages)

- 설정: **Deploy from a branch → `main` / `/ (root)`**. 빌드 단계가 없으므로 커밋된 `index.html`·PDF 가 그대로 게시됩니다. `.nojekyll` 로 Jekyll 처리를 끕니다.
- 주소: https://z0nam.github.io/Namun_Cho_CV/ (`?lang=ko|en` 으로 언어 지정, 없으면 저장된 선택 → 브라우저 언어 순).
- PDF는 CI에서 빌드하지 않습니다(XeLaTeX·macOS 글꼴 의존). 로컬 `make` 로 빌드해 커밋합니다.

## 4. 새로운 항목 추가 절차

### 4.1 학술지 논문 추가
1. PDF 를 `papers/journal/` 에 저장. 파일명 규칙: `YYYY_저널약어_제1저자_키워드.pdf`
   - 예: `2025_JKCA_Joo_Cho_AgriSubsidies_FarmDebt.pdf`
2. `cv.yaml` 의 `journal` 섹션에 항목 추가 (최신 항목이 위로). 근거·확인 경위는 `master.md` § 5 에 J 번호로 메모.
3. `make` 로 생성·빌드.
4. 저자 역할(제1저자/교신저자/공동저자) 명시.

### 4.2 학술대회 발표 추가
1. PDF/슬라이드를 `papers/conference/` 에 저장. 파일명 규칙: `YYYY_학회약어_저자_키워드.pdf`
2. `cv.yaml` 의 `conference` 섹션에 추가 (메모는 `master.md` 에 C 번호로).
3. `make` 로 생성·빌드.

### 4.3 제주연구원 발간 보고서 추가
1. https://www.jri.re.kr 에서 해당 보고서 ID 확인 (URL 의 `#XXXX` 부분).
2. PDF 다운로드:
   - 연구보고서: `curl -sL -o papers/jri-reports/study/<파일명>.pdf "https://www.jri.re.kr/publication/file/<ID>/1"`
   - 정책이슈브리프: `papers/jri-reports/brief/` 에 저장
3. 파일명 규칙:
   - 연구보고서: `YYYY_JRI_<ID>_<키워드>.pdf`
   - 정책이슈브리프: `YYYY_JRI_<ID>_<XXX호>_<키워드>.pdf`
4. 조남운이 단독 또는 첫 번째 연구책임자(제1저자)인 항목은 `cv.yaml` 의 `jri_study`·`jri_brief` 섹션에, 공동책임(두 번째 이하)·공동연구 참여는 `jri_collab` 섹션에 수록 (`jri: study/<ID>` 로 링크). 저자 순서는 발간본 표지 기준.
5. `master.md` 표에 메모하고 `make`.

## 5. 제목 표기 규칙 (Title Convention)

논문/보고서 제목은 다음과 같이 표기합니다.

- `cv.yaml` 의 `title: {ko, en}` — 국문판은 `ko`(영문지 논문이면 영문 제목 그대로 + `title_tr` 로 국문 번역), 영문판은 `en`(원문이 국문이면 영역 제목 + `lang: Korean`).
- 사진판은 국문판과 같은 데이터에서 생성되므로 본문이 항상 같습니다.

## 6. 저자 역할 표기

| 국문 (`note.ko`) | English (`note.en`) | master.md |
|---|---|---|
| (제1저자) | First Author | **조남운** (제1저자) |
| (교신저자) | Corresponding Author | **조남운** (교신저자) |
| (공동저자) | Co-author / with X, Y | 공동저자 |

여러 저자가 있을 때 `note` 에는 `(이름1, 이름2와 함께 씀 (제1저자))` 형식을 사용하며, 영문에서는 `(with Name1, Name2. First Author)`.

## 7. 프로필 사진 (passport.zonam.jpg)

- 사진은 개인 정보이므로 `.gitignore` 에 의해 git 추적 제외 (`*.jpg` 패턴).
- `namun_cv_pic2.tex` 빌드 시 `src/passport.zonam.jpg` 가 필요합니다. 본인이 로컬에 별도로 보관하고 빌드 시점에 `src/` 에 두세요.
- 만약 사진이 없다면 `make pic` 빌드는 실패합니다 (`make kr en` 만 사용).

## 8. 헤더의 인적사항

이름·소속·주소·전화·이메일·URL 은 `cv.yaml` 의 `profile` 한 곳에 있고, tex 3종과 웹에 똑같이 들어갑니다.

- 현재 소속: 제주연구원 (지속성장연구실 / AI데이터연구지원센터), 부연구위원
- 박사과정 (병행): 제주대학교 공과대학 인공지능학과 (2025.09 –)

## 9. 일관성 점검 체크리스트

- [ ] `cv.yaml` 에 항목이 추가/수정되었는가? (근거는 `master.md` 에 메모)
- [ ] `make` 가 오류 없이 끝나는가? (`make check` → OK)
- [ ] `src/*.tex`, `index.html`, PDF 를 함께 커밋했는가?
- [ ] 새 PDF 가 `papers/` 의 적절한 하위 폴더에, 명명 규칙대로 저장되었는가? (웹에 걸려면 `pdf:` 필드)

## 10. 자주 쓰는 명령

```bash
# 제주연구원에서 조남운 검색 (브라우저 권장)
open "https://www.jri.re.kr/search?searchKeyword=%EC%A1%B0%EB%82%A8%EC%9A%B4"

# 새 보고서 다운로드 (예: ID 4007)
curl -sL -o papers/jri-reports/study/<파일명>.pdf \
    "https://www.jri.re.kr/publication/file/4007/1"

# 빌드
make

# 데이터와 생성물 변경 확인
git diff cv.yaml src/ index.html
```

## 11. 변경 이력 (Changelog)

### 2026-11-29 — 원문 링크 보강·#4 결정 반영 (이슈 #8, #4)

- 주발표 학회자료 3건 `pdf` 연결(`papers/conference/` 2건 추가, 2026 KAPE는 미게재 원고라 비공개), 수탁 보고서 공개본 3건 링크(서울시의회 2020, 서울연구원 2018 두 건은 모 보고서 「행동경제학의 정책 활용방안」), 만료된 Dropbox 링크 3건 제거.
- 영문 학회명을 Korean Association for Political Economy (KAPE)로 정정, 학술 봉사를 운영위원장으로 교체, 정책자문·위원회 2022–2024 항목 추가.
- 기술·도구를 연구 방법 + AI 시스템·오픈소스 소프트웨어 2칸 구조로 바꾸고 `skills` 형식을 확장.

### 2026-11-29 — 웹 CV 우선 + cv.yaml 단일 데이터 (이슈 #7)

- CV 데이터를 `cv.yaml` 로 이관하고 `tools/build.py` 가 tex 3종과 `index.html` 을 생성하도록 전환. 생성된 tex 로 빌드한 PDF 는 이전 PDF 와 텍스트·레이아웃·링크가 동일함을 `pdftotext` 로 확인.
- 웹 CV(`index.html`): 국/영 전환, PDF 다운로드, 모바일 폭·다크모드 대응, 외부 의존 없음. GitHub Pages(main 루트) 게시.
- 2020년 정적 HTML(`index_kr.html`, `namun_cv.html`, `namun_cv_en.html`)은 새 페이지로 가는 리다이렉트로 교체, `namun_cv_en.css` 삭제.
- `master.md` 는 근거·메모용으로 역할 변경. `make pic` 은 사진이 없으면 건너뜀(사진을 `src/` 에 두면 동작하도록 경로 수정).

### 2026-11-29 — 누락 실적 반영 (이슈 #4)

- 학술지 1편(재정정책논집 2025), 학술대회 4건(2026·2023 경제학공동학술대회, EAGT 2024, 2024 한사경 봄), JRI 발간물 10건(단독·제1 책임 5 + 공동연구 5) 추가.
- §9.3 공동연구 참여, §11 정책자문·위원회 및 대외 발표(대표 항목), §12 학술 봉사(논문 심사) 신설.

### 2026-05-08 — 대규모 리팩토링 및 정보 갱신

**저장소 구조**
- `src/` (LaTeX 소스), `build/` (PDF 출력), `papers/{journal,conference,jri-reports/{study,brief}}` 로 폴더 구조 정비.
- 빌드 산출물(`*.fdb_latexmk`, `*.fls`, `.DS_Store` 등) 제거 및 `.gitignore` 정비.
- `master.md` (단일 진실 공급원), `context.md` (작업 가이드), `Makefile` (빌드 자동화) 신규 작성.
- `README.md` 갱신.

**소속·신상 정보 업데이트**
- 한국행동경제학연구소(KBERI, ~2021.05) → 제주연구원(JRI, 2021.06–) 부연구위원, 지속성장연구실 / AI데이터연구지원센터.
- 제주대학교 공과대학 인공지능학과 박사과정(2025.09–) 추가.
- 이메일: `namun@ji.re.kr` 로 갱신 (도메인 변경).
- 한자 폰트(`AppleMyungjo`) 추가하여 趙南雲 렌더링 수정.

**연구실적 추가**
- 학술지 논문 4편 (2024 OEJ, 2025 JKSRNT/JKCA/JJS).
- 학술대회 1편 (2025 제10회 초소형위성워크샵).
- 제주연구원 발간 보고서 17편 (연구보고서 13 + 정책이슈브리프 4, PM 기준) 신규 섹션.
- 모든 신규 자료 PDF를 `papers/` 하위에 저장.

**섹션·표기 정비**
- 한글판 섹션 타이틀을 모두 한글로 통일 (학술지 논문 / 저서 / 잡지 기고 / 학술대회 발표 / 기술 \& 도구).
- 경력 시간 표기를 년 단위로 통일 (예: `2021.06--현재` → `2021--현재`).
- JRI 발간물의 저자 표기를 `(제1저자)` → `(PM)` 으로 변경 (학술지 논문은 학계 관례에 따라 `(제1저자)` 유지).
- 연구용역 섹션을 `진행중 / 완료한` 구분 없이 `연구용역` 단일 섹션으로 통합.
- 수상경력 / 강의 섹션 삭제.
- 기술·도구 섹션을 한 줄로 단축 (Python, R, PyTorch, oTree, NetLogo + GitHub).

**빌드 결과**
- `build/namun_cv.pdf` (국문, 5쪽), `build/namun_cv_en.pdf` (영문, 5쪽).
- `build/namun_cv_pic2.pdf` 는 `src/passport.zonam.jpg` 가 있어야 빌드됨 (개인 사진은 `.gitignore`).

> 향후 항목 추가 시 § 9 일관성 점검 체크리스트와 § 4 항목 추가 절차를 따를 것.
