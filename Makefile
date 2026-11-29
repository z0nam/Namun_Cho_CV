# Namun Cho CV — Build automation
#
# 데이터 원본은 cv.yaml 하나. tex 3종과 웹 페이지(index.html)는 모두 생성물이다.
#
#   make            # cv.yaml → tex 3종 + index.html 생성, 이어서 PDF 빌드 (사진판은 사진 있을 때만)
#   make gen        # 생성만 (tex 3종 + index.html). TeX 불필요
#   make web        # = make gen (웹 페이지만 갱신할 때)
#   make check      # 생성물이 cv.yaml 과 일치하는지 검사 (CI와 같은 검사)
#   make kr|en|pic  # 개별 PDF
#   make clean      # 빌드 부산물 정리
#
# Requires: Python 3 (+ PyYAML, .venv 에 자동 설치), XeLaTeX (MacTeX), kotex, Hoefler Text, NanumMyeongjo

SRC_DIR := src
BUILD_DIR := build
LATEX := xelatex
LATEX_FLAGS := -interaction=nonstopmode -halt-on-error -output-directory=$(BUILD_DIR)
VENV := .venv
PY := $(VENV)/bin/python
PHOTO := $(SRC_DIR)/passport.zonam.jpg

.PHONY: all gen web check kr en pic pdf clean

all: gen pdf

pdf: kr en pic

$(PY): requirements.txt
	python3 -m venv $(VENV)
	$(PY) -m pip install -q -r requirements.txt
	@touch $(PY)

gen: $(PY)
	$(PY) tools/build.py

web: gen

check: $(PY)
	$(PY) tools/build.py --check

kr: gen
	@mkdir -p $(BUILD_DIR)
	$(LATEX) $(LATEX_FLAGS) -jobname=namun_cv $(SRC_DIR)/namun_cv.tex
	$(LATEX) $(LATEX_FLAGS) -jobname=namun_cv $(SRC_DIR)/namun_cv.tex
	cp $(BUILD_DIR)/namun_cv.pdf namun_cv.pdf

en: gen
	@mkdir -p $(BUILD_DIR)
	$(LATEX) $(LATEX_FLAGS) -jobname=namun_cv_en $(SRC_DIR)/namun_cv_en.tex
	$(LATEX) $(LATEX_FLAGS) -jobname=namun_cv_en $(SRC_DIR)/namun_cv_en.tex
	cp $(BUILD_DIR)/namun_cv_en.pdf namun_cv_en.pdf

# 사진(개인정보, .gitignore)이 없으면 건너뛴다.
pic: gen
ifneq ($(wildcard $(PHOTO)),)
	@mkdir -p $(BUILD_DIR)
	cd $(SRC_DIR) && $(LATEX) -interaction=nonstopmode -halt-on-error -output-directory=../$(BUILD_DIR) -jobname=namun_cv_pic2 namun_cv_pic2.tex
	cd $(SRC_DIR) && $(LATEX) -interaction=nonstopmode -halt-on-error -output-directory=../$(BUILD_DIR) -jobname=namun_cv_pic2 namun_cv_pic2.tex
	cp $(BUILD_DIR)/namun_cv_pic2.pdf namun_cv_pic2.pdf
else
	@echo "skip pic: $(PHOTO) 없음 (사진판은 사진이 있을 때만 빌드)"
endif

clean:
	rm -rf $(BUILD_DIR)/*.aux $(BUILD_DIR)/*.log $(BUILD_DIR)/*.out \
	       $(BUILD_DIR)/*.fls $(BUILD_DIR)/*.fdb_latexmk $(BUILD_DIR)/*.xdv \
	       $(BUILD_DIR)/*.synctex.gz
