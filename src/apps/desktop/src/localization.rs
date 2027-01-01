use serde_json::Value;
use std::sync::OnceLock;

const SOURCE: &str = include_str!("../../../../i18n/catalogs.v1.json");

fn catalog() -> &'static Value {
    static CATALOG: OnceLock<Value> = OnceLock::new();
    CATALOG.get_or_init(|| serde_json::from_str(SOURCE).unwrap_or(Value::Null))
}

pub fn supported_languages() -> Vec<(String, String)> {
    let locales = catalog().get("locales").and_then(Value::as_object);
    let mut result = Vec::new();
    if let Some(locales) = locales {
        for tag in [
            "en", "uk", "ru", "zh-Hans", "es", "fr", "de", "pt-BR",
            "ja", "ko", "ar", "hi", "tr", "it", "pl",
        ] {
            if let Some(bundle) = locales.get(tag) {
                let name = bundle.get("name").and_then(Value::as_str).unwrap_or(tag);
                result.push((tag.to_string(), name.to_string()));
            }
        }
    }
    result
}

pub fn normalize_tag(input: &str) -> String {
    let raw = input.trim().replace('_', "-");
    let alias = match raw.to_ascii_lowercase().as_str() {
        "zh-cn" | "zh-sg" | "zh-chs" => "zh-Hans",
        "uk-ua" => "uk",
        "ru-ru" => "ru",
        _ => raw.as_str(),
    };
    let supported = supported_languages();
    if let Some((tag, _)) = supported.iter().find(|(tag, _)| tag.eq_ignore_ascii_case(alias)) {
        return tag.clone();
    }

    let mut candidate = alias.to_string();
    while let Some((tag, _)) = supported.iter().find(|(tag, _)| tag.eq_ignore_ascii_case(&candidate)) {
        return tag.clone();
    }
    while let Some((tag, _)) = supported.iter().find(|(tag, _)| tag.eq_ignore_ascii_case(&candidate)) {
        return tag.clone();
    }
    while let Some(index) = candidate.rfind('-') {
        candidate.truncate(index);
        if let Some((tag, _)) = supported.iter().find(|(tag, _)| tag.eq_ignore_ascii_case(&candidate)) {
            return tag.clone();
        }
    }
    "en".to_string()
}

pub fn tag_for_display_name(name: &str) -> Option<String> {
    supported_languages().into_iter()
        .find(|(_, display)| display == name)
        .map(|(tag, _)| tag)
}

pub fn display_names() -> Vec<String> {
    supported_languages().into_iter().map(|(_, name)| name).collect()
}

pub fn system_tag() -> String {
    let candidate = std::env::var("LC_ALL")
        .or_else(|_| std::env::var("LC_MESSAGES"))
        .or_else(|_| std::env::var("LANG"))
        .unwrap_or_else(|_| "en".to_string());
    let trimmed = candidate.split('.').next().unwrap_or(&candidate);
    normalize_tag(trimmed)
}

pub fn translate(locale: &str, message_id: &str, fallback: &str) -> String {
    let locales = match catalog().get("locales").and_then(Value::as_object) {
        Some(locales) => locales,
        None => return fallback.to_string(),
    };
    let selected = normalize_tag(locale);
    let value = locales.get(&selected)
        .and_then(|bundle| bundle.get("messages"))
        .and_then(|messages| messages.get(message_id))
        .and_then(Value::as_str);
    if let Some(value) = value {
        if !value.trim().is_empty() {
            return value.to_string();
        }
    }
    locales.get("en")
        .and_then(|bundle| bundle.get("messages"))
        .and_then(|messages| messages.get(message_id))
        .and_then(Value::as_str)
        .unwrap_or(fallback)
        .to_string()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn exposes_fifteen_bundled_locales() {
        assert_eq!(supported_languages().len(), 15);
    }

    #[test]
    fn normalizes_legacy_and_regional_tags() {
        assert_eq!(normalize_tag("zh-CN"), "zh-Hans");
        assert_eq!(normalize_tag("uk-UA"), "uk");
        assert_eq!(normalize_tag("fr-CA"), "fr");
        assert_eq!(normalize_tag("not_a_locale"), "en");
    }

    #[test]
    fn translates_stable_message_ids_and_falls_back_to_source() {
        assert_eq!(translate("es", "oplague.nav.file", "File"), "Archivo");
        assert_eq!(translate("fr", "oplague.nav.file", "File"), "Fichier");
        assert_eq!(translate("en", "not.a.real.id", "fallback"), "fallback");
    }
}
