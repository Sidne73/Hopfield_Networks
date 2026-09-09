.PHONY: main clean FORCE

main: poster.pdf

poster.pdf: FORCE
	latexmk -pdf poster.tex

clean:
	latexmk -pdf -C
