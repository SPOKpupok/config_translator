#!/usr/bin/env bash
set -e

python -m unittest discover -s tests -v
python src/cli.py -i examples/astrophysics.conf -o astrophysics.xml
python src/cli.py -i examples/neural_net.conf -o neural_net.xml
