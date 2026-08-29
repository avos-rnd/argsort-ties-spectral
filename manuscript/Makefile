# Reproducible build of the manuscript.
#
# SOURCE_DATE_EPOCH (honoured by TeX Live) pins the timestamps pdfTeX embeds, so
# rebuilding from the same sources yields a byte-identical PDF instead of one that
# differs on every run -- which keeps the tracked PDF out of every diff.
#
#   make          build main.pdf (clean copy)
#   make highlighted  build main-highlighted.pdf (manual review marks)
#   make all      build both copies
#   make clean    remove build products, keep main.pdf
#   make check    build and report page count and any LaTeX errors
#   make supplementary  build a source/data archive without .git metadata

export SOURCE_DATE_EPOCH := 1756000000
export FORCE_SOURCE_DATE := 1

LATEX  := pdflatex -interaction=nonstopmode -halt-on-error
BIBTEX := bibtex
SOURCES := main.tex refs.bib neurips_2026.sty $(wildcard figures/*.pdf)

main.pdf: $(SOURCES)
	$(LATEX) -jobname=main main.tex
	$(BIBTEX) main
	$(LATEX) -jobname=main main.tex
	$(LATEX) -jobname=main main.tex

main-highlighted.pdf: $(SOURCES)
	$(LATEX) -jobname=main-highlighted '\def\highlightedits{1}\input{main.tex}'
	$(BIBTEX) main-highlighted
	$(LATEX) -jobname=main-highlighted '\def\highlightedits{1}\input{main.tex}'
	$(LATEX) -jobname=main-highlighted '\def\highlightedits{1}\input{main.tex}'

.PHONY: all highlighted clean check supplementary supplementary-check
all: main.pdf main-highlighted.pdf

highlighted: main-highlighted.pdf

clean:
	rm -f main.aux main.log main.out main.bbl main.blg main.toc \
	      main-highlighted.aux main-highlighted.log main-highlighted.out \
	      main-highlighted.bbl main-highlighted.blg main-highlighted.toc

check: all
	@clean_pages=$$(pdfinfo main.pdf | awk '/Pages/{print $$2}'); \
	 highlight_pages=$$(pdfinfo main-highlighted.pdf | awk '/Pages/{print $$2}'); \
	 test "$$clean_pages" = "$$highlight_pages" || exit 1; \
	 echo "pages: $$clean_pages (both builds)"
	@for log in main.log main-highlighted.log; do \
	  errors=$$(grep -c '^!' $$log || true); \
	  refs=$$(grep -cE 'LaTeX Warning: (Reference|Citation).*undefined' $$log || true); \
	  echo "$$log: errors=$$errors undefined refs/cites=$$refs"; \
	  test "$$errors" -eq 0 -a "$$refs" -eq 0 || exit 1; \
	done
	@pdftotext -layout main.pdf main.clean.txt
	@pdftotext -layout main-highlighted.pdf main.highlighted.txt
	@cmp -s main.clean.txt main.highlighted.txt || { \
	  echo "highlighting changed wrapping or line numbers"; \
	  rm -f main.clean.txt main.highlighted.txt; exit 1; }
	@rm -f main.clean.txt main.highlighted.txt
	@echo "layout and line-number stream: identical"

# Build from Git's file list (tracked plus non-ignored additions), never from
# the directory itself.  Consequently .git/, its live remote, ignored build
# products, credentials, and local editor state cannot enter the archive.
supplementary:
	@rm -f supplementary.zip
	@cd .. && git ls-files --cached --others --exclude-standard | zip -q manuscript/supplementary.zip -@
	@$(MAKE) supplementary-check

supplementary-check: supplementary.zip
	@! unzip -Z1 supplementary.zip | grep -qE '(^|/)\.git(/|$$)' || { echo '.git found in supplementary.zip'; exit 1; }
	@! zipgrep -q '/ho''me/'"$$USER"'/' supplementary.zip || { echo 'private home path found in supplementary.zip'; exit 1; }
	@echo "supplementary.zip: $$(unzip -Z1 supplementary.zip | wc -l) files; no .git/; no private home path"
