PYTHON ?= python3
BLENDER ?= blender
CXX ?= g++
CXXFLAGS ?= -O3 -std=c++17 -march=native -ffast-math
EMBREE_LIBS ?= -lembree4
MODEL := ../Project/CMF-Loop-Editions.blend
AUDIO ?= assets/loop-v2.m4a
FRAMES ?= 1080
START ?= 0
OUTPUT ?= build/CMF-Phone-Loop-V2.mp4

.PHONY: movie prepare preview music

movie: prepare
	$(PYTHON) film.py --start $(START) --frames $(FRAMES) --audio "$(AUDIO)" --output "$(OUTPUT)"

preview: prepare
	$(PYTHON) film.py --preview

prepare: build/render build/diffusion.so build/geo.bin build/Chalk.raw build/Signal.raw build/Ink.raw

build:
	mkdir -p build

build/render: loop.cpp | build
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -fopenmp $< $(LDFLAGS) $(EMBREE_LIBS) -o $@

build/diffusion.so: post.cpp | build
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -fPIC -shared $< $(LDFLAGS) -o $@

build/geo.bin: export.py $(MODEL) | build
	PWD="$(CURDIR)" $(BLENDER) --disable-autoexec -b "$(CURDIR)/$(MODEL)" --python-exit-code 1 -P "$(CURDIR)/export.py"

build/Chalk.raw build/Signal.raw build/Ink.raw &: arc.py | build
	$(PYTHON) arc.py

music: | build
	mkdir -p build/audio
	cd build/audio && $(PYTHON) ../../audio/fetch.py && $(PYTHON) ../../audio/remake.py && $(PYTHON) ../../audio/master.py
