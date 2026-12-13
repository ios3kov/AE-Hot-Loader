//! Host-local diagnostics. The shared wake contains no command or executable text.
//! Only a panel in this host with the current request ID can answer the offer.

pub fn valid_id(id: &str) -> bool {
    id.len() <= 64
        && id.split('-').count() == 3
        && id
            .split('-')
            .all(|part| !part.is_empty() && part.bytes().all(|b| b.is_ascii_digit()))
}

pub fn exchange(id: &str, token: &str, mut execute: impl FnMut(&str) -> Option<String>) -> bool {
    // Both literals are interpolated into an ES3 expression. Never quote or
    // execute arbitrary file content, including an untrusted script result.
    if !valid_id(id)
        || token.len() > 384
        || token.split(':').count() != 9
        || !token
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b".:_+-".contains(&b))
    {
        return false;
    }
    for (phase, expected) in [("offer", "get_build_identity"), ("answer", "accepted")] {
        let script = format!(
            "(function(){{var f=$.global.AEHLDiagnosticV2;return typeof f==='function'?f('{phase}','{id}','{token}'):'refused';}}())"
        );
        if execute(&script).as_deref() != Some(format!("{expected}|{id}|{token}").as_str()) {
            return false;
        }
    }
    true
}

/// The wake is only an edge. Two panels may publish before either host
/// reaches idle, so ask this host for its own pending ID, never the last writer's.
pub fn exchange_local(
    token: &str,
    mut execute: impl FnMut(&str) -> Option<String>,
) -> Option<String> {
    let id = execute(
        "(function(){var f=$.global.AEHLDiagnosticV2;return typeof f==='function'?f('pending','',''):'';}())",
    )?;
    exchange(&id, token, execute).then_some(id)
}
