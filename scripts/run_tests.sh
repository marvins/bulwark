#!/usr/bin/env bash
#
############################# INTELLECTUAL PROPERTY RIGHTS #############################
##                                                                                    ##
##                          Copyright (c) 2026 Terminus LLC                           ##
##                                All Rights Reserved.                                ##
##                                                                                    ##
##              Use of this source code is governed by the MIT License.               ##
##                        See LICENSE in the repository root.                         ##
##                                                                                    ##
############################# INTELLECTUAL PROPERTY RIGHTS #############################
#
#    File:    run_tests.sh
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  Run bulwark's test/*.py under a MicroPython unix-port
#              binary. Tests are plain-assert files (no unittest
#              dependency); each file passes on exit 0.
#
# Usage:
#   ./scripts/run_tests.sh [--binary PATH]
#
#   --binary  micropython executable (default: $MICROPY env, else
#             auto-detect ../micropython, ../overboard_tui/lib,
#             ../../lib/micropython unix builds)
#
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MICROPY="${MICROPY:-}"


#------------------------------------------#
#-            Find Binary                 -#
#------------------------------------------#
find_binary() {
    if [[ -n "${MICROPY}" ]]; then
        return
    fi
    local candidates=(
        "${PROJECT_ROOT}/../micropython/ports/unix/build-standard/micropython"
        "${PROJECT_ROOT}/../overboard_tui/lib/micropython/ports/unix/build-standard/micropython"
        "${PROJECT_ROOT}/../../lib/micropython/ports/unix/build-standard/micropython"
    )
    local c
    for c in "${candidates[@]}"; do
        if [[ -x "${c}" ]]; then
            MICROPY="${c}"
            return
        fi
    done
    echo "error: no micropython unix binary found." >&2
    echo "       Pass one: --binary PATH or MICROPY_ENV=PATH" >&2
    echo "       Build one: see docs/ai/standards/micropython.md" >&2
    exit 1
}


#------------------------------------------#
#-              Run Tests                 -#
#------------------------------------------#
run_tests() {
    export MICROPYPATH="${PROJECT_ROOT}/src"
    local pass=0 fail=0 f
    for f in "${PROJECT_ROOT}"/test/test_*.py; do
        [[ -e "${f}" ]] || continue
        if "${MICROPY}" "${f}" > /dev/null 2>&1; then
            echo "  PASS  $(basename "${f}")"
            pass=$(( pass + 1 ))
        else
            echo "  FAIL  $(basename "${f}")"
            "${MICROPY}" "${f}" 2>&1 | tail -5 | sed 's/^/        /'
            fail=$(( fail + 1 ))
        fi
    done
    echo
    echo "${pass} passed, ${fail} failed"
    [[ "${fail}" -eq 0 ]]
}


#------------------------------------------#
#-                  main                  -#
#------------------------------------------#
main() {
    while [[ $# -gt 0 ]]; do
        case "$1" in
            --binary)      MICROPY="${2:?--binary requires a value}"; shift 2 ;;
            --binary=*)    MICROPY="${1#*=}"; shift ;;
            -h|--help)
                sed -n '/^# Usage:/,/^#$/p' "${BASH_SOURCE[0]}" \
                    | sed 's/^# \{0,2\}//'
                exit 0
                ;;
            *) echo "error: unknown option '$1'" >&2; exit 2 ;;
        esac
    done

    find_binary
    echo "Using: ${MICROPY}"
    "${MICROPY}" -c 'import sys; print(sys.implementation)'
    echo
    run_tests
}

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi
