# Namun Cho — CV

조남운(Namun Cho)의 이력서(CV) 저장소. **웹 CV가 기본**이고 PDF는 다운로드용이다.

- 웹: https://z0nam.github.io/Namun_Cho_CV/ (국/영 전환, PDF 다운로드)
- PDF: [namun_cv.pdf](namun_cv.pdf) (국문) · [namun_cv_en.pdf](namun_cv_en.pdf) (영문)

## 빠른 시작

```bash
make            # cv.yaml → tex 3종 + index.html 생성 후 PDF 빌드
make gen        # 생성만 (TeX 없이 웹·tex 갱신)
make check      # 생성물이 cv.yaml 과 일치하는지 검사
```

## 구조

| 경로 | 설명 |
|---|---|
| [cv.yaml](cv.yaml) | **CV 데이터 원본 (단일 진실 공급원)**. 국/영 병기. 수정은 여기서만. |
| [tools/build.py](tools/build.py) | 생성기 (Python + PyYAML). |
| [templates/](templates/) | tex 틀(`cv.tex.in`)과 웹 틀(`index.html.in`). |
| [src/](src/) | 생성된 LaTeX (`namun_cv.tex` 국문, `namun_cv_en.tex` 영문, `namun_cv_pic2.tex` 사진판). 직접 수정 금지. |
| [index.html](index.html) | 생성된 웹 CV (GitHub Pages). 직접 수정 금지. |
| [master.md](master.md) | 항목별 근거·메모 (확인 경위, DOI, 미확정 사항). |
| [context.md](context.md) | 유지보수 절차 / 스키마 / 명명 규칙. |
| [papers/](papers/) | 게재 논문, 학술대회 발표자료, 제주연구원 발간 보고서 원문. |

`index_kr.html`, `namun_cv.html`, `namun_cv_en.html` 은 옛 주소 호환용 리다이렉트다.

새로 항목을 추가하거나 정보를 갱신할 때는 [context.md](context.md) 를 먼저 읽어주세요.

## 연락처

- Email: namun@ji.re.kr / namun.cho@gmail.com
- GitHub: https://github.com/z0nam
