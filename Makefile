PYTHON ?= python3
ANALOGLIB ?= ../ics55_analoglib
CMP ?= ../ics55_cmp
BGR ?= ../ics55_bgr
-include local.mk
PHYS_PYTHON ?= $(COMMUNITY)/.venv/bin/python
NGSPICE ?= ngspice
XSCHEM ?= xschem
YOSYS ?= yosys
JOBS ?= 8
export TOP := ics55_ldo
export PYTHONPATH := $(CURDIR):$(abspath $(ANALOGLIB)):$(abspath $(CMP)):$(abspath $(BGR)):$(COMMUNITY)/tech/klayout/python:$(PYTHONPATH)
export MODEL NGSPICE COMMUNITY XSCHEM XSCHEM_SHAREDIR XSCHEMRC JOBS
.PHONY: test generate schematic layout pv erc-review pex dc mc limit tran numeric loop post rcstep rcloop stress joint chain verify

test:
	$(PYTHON) -m unittest discover -s tests -v
	$(YOSYS) -q -p 'read_verilog -lib views/ics55_ldo.v; hierarchy -check -top ics55_ldo'

generate:
	$(PYTHON) reference.py

schematic: generate
	$(PYTHON) -c 'from schematic import check; from reference import design; check([design().cell()],".")'

layout:
	$(PHYS_PYTHON) layout.py
	$(PHYS_PYTHON) interface.py
	$(YOSYS) -q -p 'read_liberty -lib build/physical/ics55_ldo.lib'

pv: layout
	bash $(ANALOGLIB)/pv.sh

erc-review: pv
	mkdir -p build/erc_review/build/physical
	cp build/physical/core.gds build/physical/core.cdl build/erc_review/build/physical/
	cd build/erc_review && POWER=vdd,vin bash $(abspath $(ANALOGLIB))/pv.sh

pex: pv
	$(PHYS_PYTHON) -m pex
	$(PHYS_PYTHON) -m connectivity
	$(PHYS_PYTHON) -m reduce

dc mc limit tran numeric loop:
	$(PYTHON) bench.py $@
post rcstep rcloop: pex
	$(PYTHON) bench.py $@
stress joint:
	$(PYTHON) system_test.py $@
chain: pex
	$(PYTHON) system_test.py chain
verify: test schematic post rcstep rcloop dc mc limit tran numeric loop stress joint
	$(PYTHON) delivery.py
