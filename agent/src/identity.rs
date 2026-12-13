//! Immutable metadata of this loaded Agent image, not the file currently on disk.
use std::os::raw::c_char;

pub const JSON: &str = env!("AEHL_AGENT_IDENTITY");
pub const BUILD_ID: &str = env!("AEHL_AGENT_BUILD_ID");
pub const COMMIT: &str = env!("AEHL_AGENT_GIT_COMMIT");
pub const SOURCE_CLEAN: &str = env!("AEHL_AGENT_SOURCE_CLEAN");
pub const TARGET: &str = env!("AEHL_AGENT_TARGET");
pub const VERSION: &str = env!("AEHL_AGENT_VERSION");
pub const LOADER_PATH_ID: &str = env!("AEHL_AGENT_LOADER_PATH_ID");

/// Caller must supply a writable buffer of `capacity` bytes. No truncation:
/// -1 = invalid buffer, -2 = insufficient capacity, 0 = complete NUL-terminated JSON.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn AEHotLoader_AgentBuildIdentity(
    output: *mut c_char,
    capacity: usize,
) -> i32 {
    if output.is_null() || capacity == 0 {
        return -1;
    }
    unsafe { *output = 0 };
    if capacity <= JSON.len() {
        return -2;
    }
    unsafe {
        std::ptr::copy_nonoverlapping(JSON.as_ptr(), output.cast::<u8>(), JSON.len());
        *output.add(JSON.len()) = 0;
    }
    0
}

#[cfg(target_os = "macos")]
unsafe extern "C" {
    fn AEHotLoader_CopyAgentImagePath(output: *mut c_char, capacity: usize) -> i32;
}

/// Same buffer contract as the metadata getter. -3 = image lookup failed.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn AEHotLoader_AgentImagePath(output: *mut c_char, capacity: usize) -> i32 {
    #[cfg(target_os = "macos")]
    unsafe {
        AEHotLoader_CopyAgentImagePath(output, capacity)
    }
    #[cfg(not(target_os = "macos"))]
    {
        let _ = (output, capacity);
        -3
    }
}

#[cfg(aehl_selected_reference)]
unsafe extern "C" {
    fn AEHotLoader_CopySelectedReference(output: *mut c_char, capacity: usize) -> i32;
}

/// # Safety
/// Same writable-buffer contract as AEHotLoader_AgentBuildIdentity. Only the
/// opt-in validation image exports this function. -3 means capture failed.
#[cfg(aehl_selected_reference)]
#[unsafe(no_mangle)]
pub unsafe extern "C" fn AEHotLoader_AgentSelectedReference(
    output: *mut c_char,
    capacity: usize,
) -> i32 {
    unsafe { AEHotLoader_CopySelectedReference(output, capacity) }
}

#[cfg(aehl_selected_reference)]
pub fn selected_reference() -> Option<String> {
    let mut bytes = [0u8; 256];
    let result =
        unsafe { AEHotLoader_AgentSelectedReference(bytes.as_mut_ptr().cast(), bytes.len()) };
    if result != 0 {
        return None;
    }
    let value = std::ffi::CStr::from_bytes_until_nul(&bytes)
        .ok()?
        .to_str()
        .ok()?;
    (value == env!("AEHL_EXPECTED_REFERENCE")).then(|| value.to_owned())
}
