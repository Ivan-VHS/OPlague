//! Persisted MORA light/dark preference for the native Slint workbench.
use std::fs::{self, OpenOptions};
use std::io::{self, Write};
use std::path::PathBuf;
use std::time::{SystemTime, UNIX_EPOCH};

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum ThemeMode {
    Dark,
    Light,
}

impl ThemeMode {
    pub fn is_dark(self) -> bool {
        self == Self::Dark
    }

    pub fn as_str(self) -> &'static str {
        match self {
            Self::Dark => "dark",
            Self::Light => "light",
        }
    }
}

pub fn parse_mode(value: &str) -> Option<ThemeMode> {
    match value.trim().to_ascii_lowercase().as_str() {
        "dark" | "dak" | "amber" | "night" => Some(ThemeMode::Dark),
        "light" | "dawn" | "sunset" => Some(ThemeMode::Light),
        _ => None,
    }
}

fn settings_path() -> Option<PathBuf> {
    if let Some(appdata) = std::env::var_os("APPDATA") {
        return Some(PathBuf::from(appdata).join("OPlague").join("ui-settings.json"));
    }
    let config_root = std::env::var_os("XDG_CONFIG_HOME")
        .map(PathBuf::from)
        .or_else(|| std::env::var_os("HOME").map(|home| PathBuf::from(home).join(".config")))?;
    Some(config_root.join("oplague").join("ui-settings.json"))
}

/// MORA_THEME_MODE takes precedence over the legacy environment hand-off and saved preference.
pub fn load() -> ThemeMode {
    for key in ["MORA_THEME_MODE", "OPLAGUE_UI_THEME"] {
        if let Ok(value) = std::env::var(key) {
            if let Some(mode) = parse_mode(&value) {
                return mode;
            }
        }
    }

    let Some(path) = settings_path() else {
        return ThemeMode::Dark;
    };
    let saved = fs::read_to_string(path)
        .ok()
        .and_then(|contents| serde_json::from_str::<serde_json::Value>(&contents).ok())
        .and_then(|value| value.get("mode").and_then(serde_json::Value::as_str).map(str::to_owned));
    saved.as_deref().and_then(parse_mode).unwrap_or(ThemeMode::Dark)
}

/// Store the operator's explicit choice in the same local settings file as the Tk adapter.
pub fn save(mode: ThemeMode) -> io::Result<()> {
    let Some(path) = settings_path() else {
        return Err(io::Error::new(io::ErrorKind::NotFound, "no user configuration directory is available"));
    };
    let parent = path.parent().ok_or_else(|| {
        io::Error::new(io::ErrorKind::InvalidInput, "theme settings path has no parent")
    })?;
    fs::create_dir_all(parent)?;

    let payload = serde_json::json!({ "version": 1, "mode": mode.as_str() });
    let bytes = serde_json::to_vec_pretty(&payload)
        .map_err(|error| io::Error::new(io::ErrorKind::InvalidData, error))?;
    let nonce = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default()
        .as_nanos();
    let temporary = parent.join(format!(".ui-settings-{}-{nonce}.tmp", std::process::id()));

    let result = (|| {
        let mut file = OpenOptions::new().write(true).create_new(true).open(&temporary)?;
        file.write_all(&bytes)?;
        file.write_all(b"\n")?;
        file.sync_all()?;
        drop(file);
        fs::rename(&temporary, &path)?;
        Ok(())
    })();
    if result.is_err() {
        let _ = fs::remove_file(&temporary);
    }
    result
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn documented_theme_names_normalize_to_the_two_supported_modes() {
        assert_eq!(parse_mode("dark"), Some(ThemeMode::Dark));
        assert_eq!(parse_mode("MORA Light"), Some(ThemeMode::Light));
        assert_eq!(parse_mode("amber"), Some(ThemeMode::Dark));
        assert_eq!(parse_mode("dawn"), Some(ThemeMode::Light));
        assert_eq!(parse_mode("neon"), None);
    }

    #[test]
    fn theme_mode_has_canonical_persisted_names() {
        assert_eq!(ThemeMode::Dark.as_str(), "dark");
        assert_eq!(ThemeMode::Light.as_str(), "light");
        assert!(ThemeMode::Dark.is_dark());
        assert!(!ThemeMode::Light.is_dark());
    }
}
