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
    *)
        echo "Usage:"
        echo "  ./run.sh test"
        echo "  ./run.sh asm <source.asm> <output.bin> [--test]"
        exit 1
        ;;
esac
