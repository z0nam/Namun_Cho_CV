# Namun Cho — CV

조남운(Namun Cho)의 이력서(CV) LaTeX 저장소.

## 빠른 시작

```bash
make            # 세 버전 모두 빌드
make kr         # 국문 (build/namun_cv.pdf)
make en         # 영문 (build/namun_cv_en.pdf)
make pic        # 사진 포함 국문 (build/namun_cv_pic2.pdf, src/passport.zonam.jpg 필요)
```

## 구조

| 경로 | 설명 |
|---|---|
| [master.md](master.md) | **단일 진실 공급원**. 모든 CV 데이터의 원본. 수정은 여기부터. |
| [context.md](context.md) | 유지보수 절차 / 명명 규칙 / 빌드 방법. |
| [src/](src/) | LaTeX 소스 (`namun_cv.tex`, `namun_cv_en.tex`, `namun_cv_pic2.tex`). |
| [build/](build/) | 컴파일된 PDF. |
| [papers/](papers/) | 게재 논문, 학술대회 발표자료, 제주연구원 발간 보고서 원문. |

새로 항목을 추가하거나 정보를 갱신할 때는 [context.md](context.md) 를 먼저 읽어주세요.

## 연락처

- Email: namun@ji.re.kr / namun.cho@gmail.com
- GitHub: https://github.com/z0nam
