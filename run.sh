#!/usr/bin/env sh
set -e

case "$1" in
    test)
        python3 -m unittest discover -s tests -v
        ;;
    asm)
        shift
        python3 -m src.assembler "$@"
        ;;
    run)
        shift
        python3 -m src.interpreter "$@"
        ;;
    *)
        echo "Usage:"
        echo "  ./run.sh test"
        echo "  ./run.sh asm <source.asm> <output.bin> [--test]"
        echo "  ./run.sh run <program.bin> <dump.csv> <start:end>"
        exit 1
        ;;
esac
