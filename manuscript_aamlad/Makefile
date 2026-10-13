.PHONY: all draft anonymous clean

all: draft anonymous

draft:
	pdflatex -interaction=nonstopmode -halt-on-error main.tex
	bibtex main
	pdflatex -interaction=nonstopmode -halt-on-error main.tex
	pdflatex -interaction=nonstopmode -halt-on-error main.tex

anonymous:
	pdflatex -interaction=nonstopmode -halt-on-error main-anonymous.tex
	bibtex main-anonymous
	pdflatex -interaction=nonstopmode -halt-on-error main-anonymous.tex
	pdflatex -interaction=nonstopmode -halt-on-error main-anonymous.tex

clean:
	rm -f main.aux main.log main.out main.bbl main.blg main-anonymous.aux main-anonymous.log main-anonymous.out main-anonymous.bbl main-anonymous.blg
