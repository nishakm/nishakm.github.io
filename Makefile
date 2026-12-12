.PHONY: test test-content test-layout update-golden serve clean

test:            ## everything (~20s)
	python3 tests/run.py

test-content:    ## fast: front matter, build warnings, links, images (no browser)
	python3 tests/run.py content

test-layout:     ## pin layout/style: golden HTML + Chrome screenshots
	python3 tests/run.py layout

update-golden:   ## ONLY after an intentional design change; review `git diff tests/golden`
	python3 tests/run.py --update

serve:
	hugo serve

clean:           ## remove Hugo generated files (all gitignored): public/, resources/, .test-build/, lock file
	rm -rf public resources .test-build .hugo_build.lock
