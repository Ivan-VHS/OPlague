use std::fs;
use std::io;
use std::path::PathBuf;

fn settings_path() -> PathBuf {
    if let Some(app_data) = std::env::var_os("APPDATA") {
        return PathBuf::from(app_data).join("OPlague").join("ui-language");
    }
    if let Some(config) = std::env::var_os("XDG_CONFIG_HOME") {
        return PathBuf::from(config).join("oplague").join("ui-language");
    }
    if let Some(home) = std::env::var_os("HOME") {
        return PathBuf::from(home).join(".config").join("oplague").join("ui-language");
    }
    std::env::current_dir().unwrap_or_else(|_| PathBuf::from("."))
        .join(".oplague-ui-language")
}

pub fn load() -> Option<String> {
    let raw = fs::read_to_string(settings_path()).ok()?;
    let tag = raw.trim();
    if tag.is_empty() { None } else { Some(tag.to_string()) }
}

pub fn save(tag: &str) -> io::Result<()> {
    let path = settings_path();
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent)?;
    }
    let temporary = path.with_extension("tmp");
    fs::write(&temporary, format!("{tag}\n"))?;
    fs::rename(temporary, path)
}
