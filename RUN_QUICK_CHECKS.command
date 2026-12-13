#!/bin/zsh
# Local feedback only. No host, package or clean-source claims.
set -eu
unsetopt BG_NICE
cd "${0:A:h}"
scope=${1:-all}
if (( $# > 1 )) || [[ "$scope" != (agent|render|all) ]]; then
    print -u2 'Usage: ./RUN_QUICK_CHECKS.command [agent|render|all]'
    exit 2
fi

check_agent() {
    node --test tests/panel.test.cjs tests/scoped-snapshot.test.cjs &&
        (cd tests && python3 -B -m unittest test_agent_requests test_agent_build_identity)
}
check_render() {
    node tests/registration-apply-js.cjs &&
        (cd tests && python3 -B -m unittest test_startup_calibration test_queue_control test_rsmb_render_probe test_mfr_reference)
}

case "$scope" in
    agent) check_agent ;;
    render) check_render ;;
    all)
        # Separate temporary fixtures. Join both groups even when one fails.
        check_render &
        render_pid=$!
        result=0
        check_agent || result=1
        wait "$render_pid" || result=1
        (( result == 0 )) || exit 1
        ;;
esac
print "PASS ($scope) · offline checks only · After Effects not run"
