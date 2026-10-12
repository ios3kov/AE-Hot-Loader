/* Inert generated-MIG review. All ports/tokens are invented scalar values.
 * No receive, send, port, thread, task, patch or routing API is called.
 * This tests local dispatch/storage only, not kernel delivery or provenance. */
#include "mach_excServer.h"
#include <mach/exception_types.h>
#include <mach/mig_errors.h>
#include <assert.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

typedef union {
    max_align_t alignment;
    unsigned char bytes[1024];
} Storage;

static unsigned calls;
static kern_return_t callback_result;
static audit_token_t seen_token;

kern_return_t catch_mach_exception_raise(mach_port_t endpoint, mach_port_t thread,
    mach_port_t task, exception_type_t exception, mach_exception_data_t code,
    mach_msg_type_number_t count, audit_token_t token) {
    assert(endpoint == 101 && thread == 102 && task == 103);
    assert(exception == EXC_BREAKPOINT && count == 2);
    /* MIG packs the wire field to four bytes; the callback typedef alone does
     * not make the borrowed int64 array eight-byte aligned. */
    int64_t aligned_codes[2];
    const unsigned char *wire_codes = (const unsigned char *)(uintptr_t)code;
    memcpy(aligned_codes, wire_codes, sizeof(aligned_codes));
    assert(aligned_codes[0] == 1 && aligned_codes[1] == 2);
    seen_token = token;
    ++calls;
    return callback_result;
}

kern_return_t catch_mach_exception_raise_state(mach_port_t endpoint,
    exception_type_t exception, const mach_exception_data_t code,
    mach_msg_type_number_t count, int *flavor, const thread_state_t old_state,
    mach_msg_type_number_t old_count, thread_state_t new_state,
    mach_msg_type_number_t *new_count, audit_token_t token) {
    (void)endpoint; (void)exception; (void)code; (void)count; (void)flavor;
    (void)old_state; (void)old_count; (void)new_state; (void)new_count; (void)token;
    assert(!"state behavior outside selected protocol");
    return KERN_FAILURE;
}

kern_return_t catch_mach_exception_raise_state_identity(mach_port_t endpoint,
    mach_port_t thread, mach_port_t task, exception_type_t exception,
    mach_exception_data_t code, mach_msg_type_number_t count, int *flavor,
    thread_state_t old_state, mach_msg_type_number_t old_count,
    thread_state_t new_state, mach_msg_type_number_t *new_count, audit_token_t token) {
    (void)endpoint; (void)thread; (void)task; (void)exception; (void)code;
    (void)count; (void)flavor; (void)old_state; (void)old_count; (void)new_state;
    (void)new_count; (void)token;
    assert(!"state-identity behavior outside selected protocol");
    return KERN_FAILURE;
}

static __Request__mach_exception_raise_t *request(Storage *s) {
    return (__Request__mach_exception_raise_t *)s->bytes;
}

static mach_msg_audit_trailer_t *trailer(Storage *s) {
    return (mach_msg_audit_trailer_t *)(s->bytes + round_msg(request(s)->Head.msgh_size));
}

static void make_request(Storage *s) {
    memset(s, 0, sizeof(*s));
    __Request__mach_exception_raise_t *r = request(s);
    r->Head.msgh_bits = MACH_MSGH_BITS(MACH_MSG_TYPE_PORT_SEND_ONCE,
        MACH_MSG_TYPE_PORT_RECEIVE) | MACH_MSGH_BITS_COMPLEX;
    r->Head.msgh_remote_port = 104; /* held reply contribution, not a real right */
    r->Head.msgh_local_port = 101;
    r->Head.msgh_id = 2405;
    r->Head.msgh_size = sizeof(*r);
    r->msgh_body.msgh_descriptor_count = 2;
    r->thread.name = 102;
    r->thread.type = MACH_MSG_PORT_DESCRIPTOR;
    r->thread.disposition = MACH_MSG_TYPE_PORT_SEND;
    r->task = r->thread;
    r->task.name = 103;
    r->NDR = NDR_record;
    r->exception = EXC_BREAKPOINT;
    r->codeCnt = 2;
    r->code[0] = 1; r->code[1] = 2;
    mach_msg_audit_trailer_t *t = trailer(s);
    t->msgh_trailer_type = MACH_MSG_TRAILER_FORMAT_0;
    t->msgh_trailer_size = sizeof(*t);
    for (unsigned i = 0; i < 8; ++i) t->msgh_audit.val[i] = 10 + i;
    calls = 0;
    callback_result = MIG_NO_REPLY;
}

/* Review-only envelope precheck; not a receiver or authenticated-message parser.
 * The future receiver must establish actual receive bounds and kernel provenance.
 * This precheck accepts only the selected fixed two-code DEFAULT request. */
static int bounded_dispatch(Storage *s, size_t received, Storage *out) {
    if (received > sizeof(s->bytes) || received < sizeof(__Request__mach_exception_raise_t)) return 0;
    __Request__mach_exception_raise_t *r = request(s);
    if (r->Head.msgh_size != sizeof(*r) || r->Head.msgh_id != 2405 ||
        !(r->Head.msgh_bits & MACH_MSGH_BITS_COMPLEX) ||
        MACH_MSGH_BITS_REMOTE(r->Head.msgh_bits) != MACH_MSG_TYPE_PORT_SEND_ONCE ||
        r->Head.msgh_local_port != 101 || !MACH_PORT_VALID(r->Head.msgh_remote_port) ||
        r->msgh_body.msgh_descriptor_count != 2 ||
        r->thread.type != MACH_MSG_PORT_DESCRIPTOR || r->task.type != MACH_MSG_PORT_DESCRIPTOR ||
        r->thread.disposition != MACH_MSG_TYPE_PORT_SEND ||
        r->task.disposition != MACH_MSG_TYPE_PORT_SEND ||
        !MACH_PORT_VALID(r->thread.name) || !MACH_PORT_VALID(r->task.name) ||
        memcmp(&r->NDR, &NDR_record, sizeof(r->NDR)) ||
        r->exception != EXC_BREAKPOINT || r->codeCnt != 2) return 0;
    size_t offset = round_msg(r->Head.msgh_size);
    if (offset > received || received - offset < sizeof(mach_msg_audit_trailer_t)) return 0;
    mach_msg_audit_trailer_t *t = trailer(s);
    if (t->msgh_trailer_type != MACH_MSG_TRAILER_FORMAT_0 ||
        t->msgh_trailer_size < sizeof(*t) || t->msgh_trailer_size > received - offset) return 0;
    return mach_exc_server(&r->Head, (mach_msg_header_t *)out->bytes);
}

static void pass(const char *name) {
    printf("{\"case\":\"%s\",\"result\":\"PASS\",\"scope\":\"synthetic_local_dispatch\"}\n", name);
}

int main(void) {
    Storage in, out, original;
    size_t extent = sizeof(__Request__mach_exception_raise_t) + sizeof(mach_msg_audit_trailer_t);
    _Static_assert(sizeof(mach_msg_audit_trailer_t) == 52, "SDK audit extent");
    _Static_assert(offsetof(mach_msg_audit_trailer_t, msgh_audit) == 20, "audit offset");
    make_request(&in); original = in;
    assert(bounded_dispatch(&in, extent, &out) && calls == 1);
    mig_reply_error_t *reply = (mig_reply_error_t *)out.bytes;
    assert(reply->RetCode == MIG_NO_REPLY && reply->Head.msgh_remote_port == 104);
    assert(reply->Head.msgh_id == 2505 && !memcmp(&in, &original, sizeof(in)));
    assert(!memcmp(&seen_token, &trailer(&in)->msgh_audit, sizeof(seen_token)));
    pass("deferred_reply_is_only_local_output_request_unchanged");

    make_request(&in); callback_result = KERN_SUCCESS;
    assert(bounded_dispatch(&in, extent, &out) && reply->RetCode == KERN_SUCCESS);
    assert(request(&in)->Head.msgh_remote_port == 104 && request(&in)->thread.name == 102);
    pass("success_return_constructs_output_without_consuming_fake_rights");

    make_request(&in); trailer(&in)->msgh_trailer_size = sizeof(audit_token_t);
    assert(mach_exc_server(&request(&in)->Head, (mach_msg_header_t *)out.bytes) && calls == 1);
    calls = 0;
    assert(!bounded_dispatch(&in, extent, &out) && calls == 0);
    pass("generated_accepts_declared_32_byte_trailer_wrapper_refuses");

    make_request(&in);
    assert(!bounded_dispatch(&in, extent - 1, &out) && calls == 0);
    pass("actual_receive_extent_short_refused");
    make_request(&in); trailer(&in)->msgh_trailer_size = 2048;
    assert(!bounded_dispatch(&in, extent, &out) && calls == 0);
    pass("claimed_trailer_exceeds_actual_extent_refused");
    make_request(&in); trailer(&in)->msgh_trailer_type = 999;
    assert(!bounded_dispatch(&in, extent, &out) && calls == 0);
    pass("unknown_trailer_format_refused");
    make_request(&in); request(&in)->Head.msgh_id = 999;
    assert(!mach_exc_server(&request(&in)->Head, (mach_msg_header_t *)out.bytes));
    assert(reply->RetCode == MIG_BAD_ID && calls == 0);
    pass("unknown_mig_id_no_callback");
    make_request(&in); request(&in)->msgh_body.msgh_descriptor_count = 1;
    assert(mach_exc_server(&request(&in)->Head, (mach_msg_header_t *)out.bytes));
    assert(reply->RetCode == MIG_BAD_ARGUMENTS && calls == 0);
    pass("bad_descriptor_count_generated_refusal");
    make_request(&in); request(&in)->thread.disposition = MACH_MSG_TYPE_PORT_SEND_ONCE;
    assert(mach_exc_server(&request(&in)->Head, (mach_msg_header_t *)out.bytes));
    assert(reply->RetCode == MIG_TYPE_ERROR && calls == 0);
    pass("bad_descriptor_kind_generated_refusal");
    make_request(&in); request(&in)->codeCnt = 3;
    assert(mach_exc_server(&request(&in)->Head, (mach_msg_header_t *)out.bytes));
    assert(reply->RetCode == MIG_BAD_ARGUMENTS && calls == 0);
    pass("code_array_overflow_generated_refusal");
    make_request(&in); request(&in)->Head.msgh_remote_port = MACH_PORT_NULL;
    assert(!bounded_dispatch(&in, extent, &out) && calls == 0);
    pass("missing_reply_refused");
    make_request(&in); request(&in)->task.name = MACH_PORT_DEAD;
    assert(!bounded_dispatch(&in, extent, &out) && calls == 0);
    pass("dead_task_descriptor_refused");
    make_request(&in); request(&in)->Head.msgh_bits =
        MACH_MSGH_BITS(MACH_MSG_TYPE_PORT_SEND, MACH_MSG_TYPE_PORT_RECEIVE) | MACH_MSGH_BITS_COMPLEX;
    assert(!bounded_dispatch(&in, extent, &out) && calls == 0);
    pass("non_send_once_reply_refused");
    make_request(&in); request(&in)->exception = EXC_BAD_ACCESS;
    assert(!bounded_dispatch(&in, extent, &out) && calls == 0);
    pass("unexpected_exception_not_normalized_to_success");
    make_request(&in); request(&in)->NDR.int_rep ^= 1;
    assert(!bounded_dispatch(&in, extent, &out) && calls == 0);
    pass("unknown_ndr_refused");
    make_request(&in); request(&in)->Head.msgh_size = UINT32_MAX;
    assert(!bounded_dispatch(&in, extent, &out) && calls == 0);
    pass("oversize_header_refused_before_trailer_arithmetic");
    make_request(&in);
    assert(!bounded_dispatch(&in, sizeof(in.bytes) + 1, &out) && calls == 0);
    pass("claimed_receive_extent_exceeds_owned_storage_refused");
    return 0;
}
