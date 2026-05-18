# Namun Cho CV — Build automation
#
# Usage:
#   make            # build all three CV variants
#   make kr         # Korean version only
#   make en         # English version only
#   make pic        # Korean with photo (requires src/passport.zonam.jpg)
#   make clean      # remove build artifacts
#
# Requires: XeLaTeX (TeX Live / MacTeX), kotex, Hoefler Text, NanumMyeongjo

SRC_DIR := src
BUILD_DIR := build
LATEX := xelatex
LATEX_FLAGS := -interaction=nonstopmode -output-directory=$(BUILD_DIR)

.PHONY: all kr en pic clean

all: kr en pic

kr:
	@mkdir -p $(BUILD_DIR)
	$(LATEX) $(LATEX_FLAGS) -jobname=namun_cv $(SRC_DIR)/namun_cv.tex
	$(LATEX) $(LATEX_FLAGS) -jobname=namun_cv $(SRC_DIR)/namun_cv.tex
	cp $(BUILD_DIR)/namun_cv.pdf namun_cv.pdf

en:
	@mkdir -p $(BUILD_DIR)
	$(LATEX) $(LATEX_FLAGS) -jobname=namun_cv_en $(SRC_DIR)/namun_cv_en.tex
	$(LATEX) $(LATEX_FLAGS) -jobname=namun_cv_en $(SRC_DIR)/namun_cv_en.tex
	cp $(BUILD_DIR)/namun_cv_en.pdf namun_cv_en.pdf

pic:
	@mkdir -p $(BUILD_DIR)
	$(LATEX) $(LATEX_FLAGS) -jobname=namun_cv_pic2 $(SRC_DIR)/namun_cv_pic2.tex
	$(LATEX) $(LATEX_FLAGS) -jobname=namun_cv_pic2 $(SRC_DIR)/namun_cv_pic2.tex
	cp $(BUILD_DIR)/namun_cv_pic2.pdf namun_cv_pic2.pdf

clean:
	rm -rf $(BUILD_DIR)/*.aux $(BUILD_DIR)/*.log $(BUILD_DIR)/*.out \
	       $(BUILD_DIR)/*.fls $(BUILD_DIR)/*.fdb_latexmk $(BUILD_DIR)/*.xdv \
	       $(BUILD_DIR)/*.synctex.gz
