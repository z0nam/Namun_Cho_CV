# CV 유지보수 가이드 (Maintenance Context)

이 저장소는 조남운(Namun Cho)의 CV를 LaTeX(XeLaTeX)로 관리합니다. 본 문서는 향후 일관된 업데이트를 위한 작업 절차를 정리합니다.

---

## 1. 저장소 구조

```
.
├── README.md                # 저장소 개요
├── master.md                # ★ 단일 진실 공급원 (CV 데이터)
├── context.md               # 본 파일 (작업 절차)
├── Makefile                 # 빌드 자동화
├── .gitignore
├── src/                     # LaTeX 소스 (XeLaTeX)
│   ├── namun_cv.tex         # 국문 CV
│   ├── namun_cv_en.tex      # 영문 CV
│   ├── namun_cv_pic2.tex    # 사진 포함 국문 CV (passport.zonam.jpg 필요)
│   └── tex4ht.sty           # tex4ht 패키지
├── build/                   # 빌드 산출물 (PDF)
│   ├── namun_cv.pdf
│   ├── namun_cv_en.pdf
│   └── namun_cv_pic2.pdf
├── *.html, *.css            # 정적 웹 버전 (GitHub Pages 가능)
└── papers/                  # 발표 논문 / 보고서 원문
    ├── journal/             # 학술지 게재 논문
    ├── conference/          # 학술대회 발표자료
    └── jri-reports/         # 제주연구원 발간물
        ├── study/           # 연구보고서
        └── brief/           # 정책이슈브리프
```

## 2. 단일 진실 공급원: `master.md`

모든 CV 항목 (학력, 경력, 논문, 보고서, 프로젝트 등)은 `master.md` 에 정리합니다. 어떤 항목을 수정할 때는 항상 다음 순서를 지킵니다.

1. `master.md` 를 먼저 갱신.
2. 세 LaTeX 소스 (`namun_cv.tex`, `namun_cv_en.tex`, `namun_cv_pic2.tex`) 에 동일한 내용을 반영.
3. `make` 로 빌드하여 `build/*.pdf` 갱신.
4. 커밋. (예: `feat: 학술지 논문 J5 추가`)

**세 .tex 파일이 동일한 내용을 담고 있는지** 확인하는 것이 핵심입니다. 국문 두 버전(`.tex` / `_pic2.tex`)은 본문 내용이 일치해야 하며, 영문(`_en.tex`)은 동일 항목을 영어로 표기합니다.

## 3. 빌드 (Build)

XeLaTeX 가 필요합니다 (한글 입력을 위해 `kotex` + `Hoefler Text` + `NanumMyeongjo` 폰트 사용, macOS 기준).

```bash
make            # 세 가지 .tex 모두 빌드
make kr         # 국문만
make en         # 영문만
make pic        # 사진 포함 국문만
make clean      # 빌드 산출물 정리
```

빌드 결과물은 `build/` 에 떨어지고, 외부 링크(이메일·SNS 등) 호환을 위해 동일 PDF가 저장소 루트(`namun_cv.pdf`, `namun_cv_en.pdf`, `namun_cv_pic2.pdf`)에도 자동 복사됩니다. **정본은 `build/`**, 루트는 사본.

## 4. 새로운 항목 추가 절차

### 4.1 학술지 논문 추가
1. PDF 를 `papers/journal/` 에 저장. 파일명 규칙: `YYYY_저널약어_제1저자_키워드.pdf`
   - 예: `2025_JKCA_Joo_Cho_AgriSubsidies_FarmDebt.pdf`
2. `master.md` § 6 에 항목 추가 (J 번호 부여, 최신 항목이 위로 오도록 배치).
3. 세 .tex 의 `\subsection*{Journal article}` / `\subsection*{Journal articles}` 섹션에 동일하게 반영.
4. 저자 역할(제1저자/교신저자/공동저자) 명시.

### 4.2 학술대회 발표 추가
1. PDF/슬라이드를 `papers/conference/` 에 저장. 파일명 규칙: `YYYY_학회약어_저자_키워드.pdf`
2. `master.md` § 9 에 C 번호로 추가.
3. 세 .tex 의 `\subsection*{Conference Participations}` 섹션에 반영.

### 4.3 제주연구원 발간 보고서 추가
1. https://www.jri.re.kr 에서 해당 보고서 ID 확인 (URL 의 `#XXXX` 부분).
2. PDF 다운로드:
   - 연구보고서: `curl -sL -o papers/jri-reports/study/<파일명>.pdf "https://www.jri.re.kr/publication/file/<ID>/1"`
   - 정책이슈브리프: `papers/jri-reports/brief/` 에 저장
3. 파일명 규칙:
   - 연구보고서: `YYYY_JRI_<ID>_<키워드>.pdf`
   - 정책이슈브리프: `YYYY_JRI_<ID>_<XXX호>_<키워드>.pdf`
4. 조남운이 단독 또는 첫 번째 연구책임자(제1저자)인 항목은 §9.1·§9.2(tex: `제주연구원 연구보고서/정책이슈브리프 (PM)`)에, 공동책임(두 번째 이하)·공동연구 참여는 §9.3(tex: `제주연구원 공동연구 참여` / `Jeju Institute Collaborative Studies`)에 수록. 저자 순서는 발간본 표지 기준.
5. `master.md` § 10 표에 추가, 세 .tex 에도 반영.

## 5. 제목 표기 규칙 (Title Convention)

논문/보고서 제목은 다음과 같이 표기합니다.

- **국문 .tex**: 국문 제목을 본문에 사용. (게재지가 영문지인 경우 영문 제목 사용)
- **영문 .tex**: 영문 제목을 본문에 사용. 원문이 국문이면 영역(英譯) 제목.
- **`master.md`**: 국·영 제목을 모두 명시 (`영문제목:` / `국문제목:` 라인).
- **사진포함 국문**: `namun_cv.tex` 와 본문 동일.

## 6. 저자 역할 표기

| 한국어 (.tex) | English (.tex) | master.md |
|---|---|---|
| (제1저자) | First Author | **조남운** (제1저자) |
| (교신저자) | Corresponding Author | **조남운** (교신저자) |
| (공동저자) | Co-author / with X, Y | 공동저자 |

여러 저자가 있을 때 .tex 에서는 `(이름1, 이름2와 함께 씀 (제1저자))` 형식을 사용하며, 영문에서는 `(with Name1, Name2. First Author)`.

## 7. 프로필 사진 (passport.zonam.jpg)

- 사진은 개인 정보이므로 `.gitignore` 에 의해 git 추적 제외 (`*.jpg` 패턴).
- `namun_cv_pic2.tex` 빌드 시 `src/passport.zonam.jpg` 가 필요합니다. 본인이 로컬에 별도로 보관하고 빌드 시점에 `src/` 에 두세요.
- 만약 사진이 없다면 `make pic` 빌드는 실패합니다 (`make kr en` 만 사용).

## 8. .tex 파일 헤더의 인적사항

세 파일 헤더 (이름, 소속, 주소, 전화, 이메일, URL) 는 동일한 정보를 표시해야 합니다. 기관 변경 시 세 파일 모두 수정 필요.

- 현재 소속: 제주연구원 (지속성장연구실 / AI데이터연구지원센터), 부연구위원
- 박사과정 (병행): 제주대학교 공과대학 인공지능학과 (2025.09 –)

## 9. 일관성 점검 체크리스트

업데이트 후 다음을 확인합니다.

- [ ] `master.md` 에 항목이 추가/수정되었는가?
- [ ] `namun_cv.tex` 본문에 반영되었는가?
- [ ] `namun_cv_en.tex` 본문에 반영되었는가?
- [ ] `namun_cv_pic2.tex` 본문에 반영되었는가?
- [ ] 세 .tex 의 헤더 (소속·연락처) 가 일치하는가?
- [ ] 새 PDF 가 `papers/` 의 적절한 하위 폴더에 저장되었는가?
- [ ] 파일명이 명명 규칙을 따르는가?
- [ ] `make` 가 오류 없이 빌드되는가?
- [ ] 새 PDF 들은 .gitignore 에 걸리지 않았는가? (`papers/` 하위는 추적 대상)

## 10. 자주 쓰는 명령

```bash
# 제주연구원에서 조남운 검색 (브라우저 권장)
open "https://www.jri.re.kr/search?searchKeyword=%EC%A1%B0%EB%82%A8%EC%9A%B4"

# 새 보고서 다운로드 (예: ID 4007)
curl -sL -o papers/jri-reports/study/<파일명>.pdf \
    "https://www.jri.re.kr/publication/file/4007/1"

# 빌드
make

# git diff 로 master.md 와 .tex 변경사항 확인
git diff master.md src/
```

## 11. 변경 이력 (Changelog)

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
