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
    demo)
        tmp_bin=$(mktemp /tmp/uvm_vector_min6.XXXXXX.bin)
        tmp_csv=$(mktemp /tmp/uvm_vector_min6.XXXXXX.csv)
        trap 'rm -f "$tmp_bin" "$tmp_csv"' EXIT
        python3 -m src.assembler tests/programs/vector_min6.asm "$tmp_bin"
        python3 -m src.interpreter "$tmp_bin" "$tmp_csv" 1000:1015
        cat "$tmp_csv"
        ;;
    *)
        echo "Usage:"
        echo "  ./run.sh test"
        echo "  ./run.sh asm <source.asm> <output.bin> [--test]"
        echo "  ./run.sh run <program.bin> <dump.csv> <start:end>"
        echo "  ./run.sh demo"
        exit 1
        ;;
esac
