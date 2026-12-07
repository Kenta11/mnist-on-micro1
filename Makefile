IMAGE    ?= 0
M1SIM    ?= m1sim
MICROONE ?= MICROONE.O

URL  := https://storage.googleapis.com/cvdf-datasets/mnist
DATA := $(addprefix data/,train-images-idx3-ubyte train-labels-idx1-ubyte \
                          t10k-images-idx3-ubyte t10k-labels-idx1-ubyte)

.PHONY: all run clean distclean FORCE
.DELETE_ON_ERROR:

all: mnist.b

$(DATA):
	mkdir -p data
	curl -sSfL -o $@.gz $(URL)/$(@F).gz
	gunzip -f $@.gz

weights.txt: train.py $(DATA)
	python3 train.py data $@

# rebuilt every time, so that a different IMAGE takes effect
mnist: gen.py weights.txt FORCE
	python3 gen.py weights.txt data $(IMAGE) $@

mnist.b: mnist
	rm1asm $< -o $@

run: mnist.b $(MICROONE)
	rm -f MSIM.LPT
	printf 'load\n$<\ny\nload\n$(MICROONE)\ny\nchange\npc\n200\n.\nrun\n101\n1000000\nend\n' | $(M1SIM) > /dev/null
	cat MSIM.LPT

clean:
	rm -f mnist mnist.b MSIM.LPT

distclean: clean
	rm -rf data weights.txt
