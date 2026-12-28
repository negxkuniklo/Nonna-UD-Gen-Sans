.PHONY: build build-all clean

build:
	uv run --python 3.12 --with-requirements requirements.in python sources/build.py

build-all:
	uv run --python 3.12 --with-requirements requirements.in python sources/build.py --export-ufoz

clean:
	rm -rf sources/.upstream_cache
