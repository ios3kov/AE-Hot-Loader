use after_effects as ae;
use std::fs;
use std::io::Write;
use std::path::PathBuf;

use ae::{AegpPlugin, Error, aegp::suites::Register, define_general_plugin, sys::AEGP_PluginID};

mod bridge;
mod identity;

define_general_plugin!(Agent);

const BUILD_ID: &str = identity::BUILD_ID;

#[derive(Clone, Debug)]
struct Agent;

fn log_line(message: &str) {
    if let Ok(mut file) = fs::OpenOptions::new()
        .create(true)
        .append(true)
        .open("/tmp/ae-hot-loader-agent.log")
    {
        let _ = writeln!(file, "{message}");
    }
}

fn bridge_dir() -> Option<PathBuf> {
    let home = std::env::var_os("HOME")?;
    Some(
        PathBuf::from(home)
            .join("Library")
            .join("Application Support")
            .join("AE Hot Loader")
            .join("bridge"),
    )
}

impl AegpPlugin for Agent {
    fn entry_point(
        major_version: i32,
        minor_version: i32,
        aegp_plugin_id: AEGP_PluginID,
    ) -> Result<Self, ae::Error> {
        log_line(&format!(
            "agent start build={BUILD_ID} AE API {major_version}.{minor_version}, plugin_id={aegp_plugin_id}"
        ));

        log_line(identity::JSON);

        let register = Register::new()?;
        register.register_idle_hook::<Agent, _>(
            aegp_plugin_id,
            Box::new(|_, _, max_sleep| {
                if let Some(dir) = bridge_dir() {
                    bridge::process_request(&dir);
                }
                if *max_sleep > 250 {
                    *max_sleep = 250;
                }
                Ok(())
            }),
            (),
        )?;

        log_line("idle hook registered; diagnostics only, broad scanning disabled");
        Ok(Agent)
    }
}
