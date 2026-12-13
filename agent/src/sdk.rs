//! Typed access to the public Register 5, Utility 6 and Memory 1 suites.
//! Script results are optional host handles. Copy only while locked, then
//! release both handles, even if execution or decoding failed.
use after_effects::sys::*;
use std::{ffi::CString, ptr};

pub(crate) struct Host {
    pub basic: *const SPBasicSuite,
    pub id: AEGP_PluginID,
}

impl Host {
    // Safety: caller must pair T with the exact public suite name and revision.
    // The host retains the basic suite for the registered plug-in's lifetime.
    unsafe fn with_suite<T, R>(
        &self,
        name: &[u8],
        version: u32,
        call: impl FnOnce(&T) -> Option<R>,
    ) -> Option<R> {
        let basic = unsafe { self.basic.as_ref()? };
        let (acquire, release) = (basic.AcquireSuite?, basic.ReleaseSuite?);
        let mut raw = ptr::null();
        let name = name.as_ptr().cast();
        if unsafe { acquire(name, version as i32, &mut raw) } != 0 {
            return None;
        }
        let result = unsafe { raw.cast::<T>().as_ref() }.and_then(call);
        if unsafe { release(name, version as i32) } != 0 {
            return None;
        }
        result
    }

    pub fn register(&self, hook: AEGP_IdleHook, registered: impl FnOnce()) -> Option<()> {
        unsafe {
            self.with_suite::<AEGP_RegisterSuite5, _>(
                kAEGPRegisterSuite,
                kAEGPRegisterSuiteVersion5,
                |suite| {
                    if suite.AEGP_RegisterIdleHook?(self.id, hook, ptr::null_mut()) != 0 {
                        return None;
                    }
                    // The callback is live before with_suite releases the suite.
                    registered();
                    Some(())
                },
            )
        }
    }

    pub fn execute(&self, script: &str) -> Option<String> {
        let script = CString::new(script).ok()?;
        unsafe {
            self.with_suite::<AEGP_UtilitySuite6, _>(
                kAEGPUtilitySuite,
                kAEGPUtilitySuiteVersion6,
                |utility| {
                    let mut available = 0;
                    if utility.AEGP_IsScriptingAvailable?(&mut available) != 0 || available == 0 {
                        return None;
                    }
                    self.with_suite::<AEGP_MemorySuite1, _>(
                        kAEGPMemorySuite,
                        kAEGPMemorySuiteVersion1,
                        |memory| {
                            let free = memory.AEGP_FreeMemHandle?;
                            let mut result = ptr::null_mut();
                            let mut error = ptr::null_mut();
                            let rc = utility.AEGP_ExecuteScript?(
                                self.id,
                                script.as_ptr(),
                                0,
                                &mut result,
                                &mut error,
                            );
                            let mut text = None;
                            if rc == 0
                                && !result.is_null()
                                && (error.is_null() || copy(memory, error).as_deref() == Some(""))
                            {
                                text = copy(memory, result);
                            }
                            if !result.is_null() && free(result) != 0 {
                                text = None;
                            }
                            if !error.is_null() && error != result && free(error) != 0 {
                                text = None;
                            }
                            text
                        },
                    )
                },
            )
        }
    }
}

unsafe fn copy(memory: &AEGP_MemorySuite1, handle: AEGP_MemHandle) -> Option<String> {
    let mut size = 0;
    let mut data = ptr::null_mut();
    let unlock = memory.AEGP_UnlockMemHandle?;
    if unsafe { memory.AEGP_GetMemHandleSize?(handle, &mut size) } != 0
        || !(1..=1024).contains(&size)
        || unsafe { memory.AEGP_LockMemHandle?(handle, &mut data) } != 0
    {
        return None;
    }
    let mut bytes = [0u8; 1024];
    if !data.is_null() {
        unsafe { ptr::copy_nonoverlapping(data.cast::<u8>(), bytes.as_mut_ptr(), size as usize) };
    }
    if unsafe { unlock(handle) } != 0 || data.is_null() {
        return None;
    }
    let bytes = &bytes[..size as usize];
    let end = bytes.iter().position(|b| *b == 0)?;
    if bytes[end..].iter().any(|b| *b != 0) {
        return None;
    }
    Some(std::str::from_utf8(&bytes[..end]).ok()?.to_owned())
}
