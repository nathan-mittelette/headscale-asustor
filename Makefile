VERSION ?=

.PHONY: build icon clean

build:
	@test -n "$(VERSION)" || { echo "Usage: make build VERSION=0.29.8"; exit 1; }
	./build.sh "$(VERSION)"

icon:
	python3 tools/make_icon.py

clean:
	rm -rf build dist
