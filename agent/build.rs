use pipl::*;
use std::process::Command;

fn emit_identity() {
    let output = Command::new("python3")
        .arg("-B")
        .arg("../tools/agent_build_identity.py")
        .output()
        .expect("python3 is required for Agent build identity");
    assert!(
        output.status.success(),
        "{}",
        String::from_utf8_lossy(&output.stderr)
    );
    print!(
        "{}",
        String::from_utf8(output.stdout).expect("UTF-8 metadata")
    );
}

fn build_native_helpers() {
    #[cfg(target_os = "macos")]
    {
        println!("cargo:rustc-check-cfg=cfg(aehl_selected_reference)");
        println!("cargo:rustc-check-cfg=cfg(aehl_selected_admission)");
        println!("cargo:rerun-if-env-changed=AEHL_SELECTED_ADMISSION_SDK");
        println!("cargo:rustc-check-cfg=cfg(aehl_mfr)");
        println!("cargo:rerun-if-env-changed=AEHL_MFR_SDK");
        println!("cargo:rerun-if-env-changed=AEHL_MFR_RECOVERY");
        println!("cargo:rustc-check-cfg=cfg(aehl_mfr_lease)");
        println!("cargo:rerun-if-env-changed=AEHL_MFR_READER_LEASE");
        if std::env::var_os("AEHL_SELECTED_REFERENCE_ROOT").is_some() {
            let mut selected = cc::Build::new();
            if let Some(root) = std::env::var_os("AEHL_SELECTED_ADMISSION_SDK") {
                assert!(std::env::var_os("AEHL_MFR_SDK").is_none());
                let headers = std::path::PathBuf::from(root).join("Headers");
                selected.include(&headers).include(headers.join("SP"));
                selected.define("AEHL_SELECTED_ADMISSION", "1");
                println!("cargo:rustc-cfg=aehl_selected_admission");
                let selection = std::path::PathBuf::from(
                    std::env::var_os("AEHL_SELECTED_REFERENCE_ROOT").unwrap(),
                );
                println!(
                    "cargo:rustc-env=AEHL_SELECTED_CONTROL={}",
                    selection.parent().unwrap().join("run").display()
                );
            }
            if let Some(root) = std::env::var_os("AEHL_MFR_SDK") {
                let headers = std::path::PathBuf::from(root).join("Headers");
                selected.include(&headers).include(headers.join("SP"));
                println!("cargo:rustc-cfg=aehl_mfr");
                if std::env::var("AEHL_MFR_RECOVERY").as_deref() == Ok("1") {
                    selected.define("AEHL_MFR_RECOVERY", "1");
                    println!("cargo:rustc-env=AEHL_MFR_RECOVERY=1");
                    if std::env::var("AEHL_MFR_READER_LEASE").as_deref() == Ok("1") {
                        println!("cargo:rustc-cfg=aehl_mfr_lease");
                    }
                }
            }
            selected
                .cpp(true)
                .include(std::env::var_os("OUT_DIR").expect("Cargo OUT_DIR"))
                .include("native")
                .file("native/AgentSelectedResource.cpp")
                .flag("-std=c++17")
                .flag("-Wall")
                .flag("-Wextra")
                .flag("-Werror")
                .compile("ae_hot_loader_selected_resource");
            println!("cargo:rustc-cfg=aehl_selected_reference");
        }
        cc::Build::new()
            .cpp(true)
            .file("native/ShellReloader.cpp")
            .flag("-std=c++17")
            .flag("-Wall")
            .flag("-Wextra")
            .flag("-Wpedantic")
            .flag("-Werror")
            .compile("ae_hot_loader_shell_reloader");

        cc::Build::new()
            .cpp(true)
            // InternalLoader.cpp stays outside the Agent for isolated discovery research.
            .file("native/AgentIdentity.cpp")
            .flag("-std=c++17")
            .flag("-Wall")
            .flag("-Wextra")
            .flag("-Wpedantic")
            .flag("-Werror")
            .compile("ae_hot_loader_agent_identity");

        println!("cargo:rustc-link-lib=c++");
        println!("cargo:rustc-link-lib=framework=CoreFoundation");
    }
}

#[rustfmt::skip]
fn main() {
    emit_identity();
    build_native_helpers();

    pipl::plugin_build(vec![
        Property::Kind(PIPLType::AEGP),
        Property::Name("AE Hot Loader Agent"),
        Property::Category("General Plugin"),
        #[cfg(target_os = "macos")]
        Property::CodeMacARM64("EntryPointFunc"),
    ]);
}
