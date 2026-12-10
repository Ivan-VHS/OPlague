//! Deterministic driver catalog validation and compatibility selection.
//!
//! This module is platform-independent. It recommends a package from verified
//! metadata; it never downloads, installs, or modifies device state.

use std::collections::{BTreeSet, HashSet};

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub struct Version {
    pub major: u32,
    pub minor: u32,
    pub patch: u32,
}

impl Version {
    pub fn parse(value: &str) -> Result<Self, CatalogError> {
        let mut parts = value.trim().split('.');
        let major = parse_component(parts.next(), "major")?;
        let minor = parse_component(parts.next(), "minor")?;
        let patch_raw = parts.next().ok_or_else(|| {
            CatalogError::InvalidMetadata("version must have major.minor.patch".into())
        })?;
        let patch = patch_raw.parse::<u32>().map_err(|_| {
            CatalogError::InvalidMetadata("patch version is not a decimal integer".into())
        })?;
        if parts.next().is_some() {
            return Err(CatalogError::InvalidMetadata(
                "version contains more than three components".into(),
            ));
        }
        Ok(Self { major, minor, patch })
    }
}

fn parse_component(value: Option<&str>, name: &str) -> Result<u32, CatalogError> {
    value
        .ok_or_else(|| CatalogError::InvalidMetadata(format!("missing {name} version")))?
        .parse::<u32>()
        .map_err(|_| CatalogError::InvalidMetadata(format!("{name} version is not a decimal integer")))
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum OperatingSystem {
    Windows,
    Linux,
    Macos,
    Duck,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum Architecture {
    X86,
    X86_64,
    Arm64,
    E2k,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum ReleaseChannel {
    Stable,
    LongTermSupport,
    Beta,
    Nightly,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SignatureState {
    Verified,
    Invalid,
    Unknown,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct DriverCatalogEntry {
    pub package_id: String,
    pub version: Version,
    pub operating_system: OperatingSystem,
    pub architecture: Architecture,
    pub minimum_os: Version,
    pub maximum_os_exclusive: Option<Version>,
    pub channel: ReleaseChannel,
    pub signature: SignatureState,
    pub sha256: String,
    pub source_ref: String,
    pub hardware_ids: BTreeSet<String>,
    pub device_classes: BTreeSet<String>,
    pub released_at: u64,
    pub supersedes: Option<String>,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct DriverTarget {
    pub operating_system: OperatingSystem,
    pub architecture: Architecture,
    pub os_version: Version,
    pub hardware_ids: BTreeSet<String>,
    pub device_classes: BTreeSet<String>,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct CompatibilityPolicy {
    pub allow_beta: bool,
    pub allow_nightly: bool,
    pub require_verified_signature: bool,
    pub prefer_lts: bool,
    pub allow_generic_class_match: bool,
}

impl Default for CompatibilityPolicy {
    fn default() -> Self {
        Self {
            allow_beta: false,
            allow_nightly: false,
            require_verified_signature: true,
            prefer_lts: true,
            allow_generic_class_match: false,
        }
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum CatalogError {
    InvalidMetadata(String),
    DuplicatePackageVersion(String),
    NoCompatibleDriver,
    AmbiguousCandidates(Vec<String>),
}

impl std::fmt::Display for CatalogError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            Self::InvalidMetadata(message) => write!(f, "invalid catalog metadata: {message}"),
            Self::DuplicatePackageVersion(id) => write!(f, "duplicate package version: {id}"),
            Self::NoCompatibleDriver => write!(f, "no compatible driver package found"),
            Self::AmbiguousCandidates(ids) => {
                write!(f, "ambiguous driver packages: {}", ids.join(", "))
            }
        }
    }
}

impl std::error::Error for CatalogError {}

fn validate_text(value: &str, name: &str, limit: usize) -> Result<(), CatalogError> {
    let trimmed = value.trim();
    if trimmed.is_empty() || trimmed.len() > limit || trimmed.chars().any(char::is_control) {
        return Err(CatalogError::InvalidMetadata(format!(
            "{name} must contain 1..{limit} printable characters"
        )));
    }
    Ok(())
}

fn normalize_hardware_id(value: &str) -> Result<String, CatalogError> {
    validate_text(value, "hardware id", 240)?;
    Ok(value.trim().to_ascii_uppercase())
}

fn valid_digest(value: &str) -> bool {
    value.len() == 64 && value.bytes().all(|byte| byte.is_ascii_hexdigit())
}

impl DriverCatalogEntry {
    pub fn validate(&self) -> Result<(), CatalogError> {
        validate_text(&self.package_id, "package id", 128)?;
        validate_text(&self.source_ref, "source reference", 512)?;
        if !valid_digest(&self.sha256) {
            return Err(CatalogError::InvalidMetadata(
                "package SHA-256 must contain 64 hexadecimal digits".into(),
            ));
        }
        if self.minimum_os > self.maximum_os_exclusive.unwrap_or(Version {
            major: u32::MAX, minor: u32::MAX, patch: u32::MAX,
        }) {
            return Err(CatalogError::InvalidMetadata(
                "maximum OS version must be greater than minimum OS version".into(),
            ));
        }
        if self.hardware_ids.is_empty() && self.device_classes.is_empty() {
            return Err(CatalogError::InvalidMetadata(
                "catalog entry must declare hardware IDs or device classes".into(),
            ));
        }
        for id in &self.hardware_ids {
            normalize_hardware_id(id)?;
        }
        for class in &self.device_classes {
            validate_text(class, "device class", 96)?;
        }
        if self.released_at == 0 {
            return Err(CatalogError::InvalidMetadata(
                "release timestamp must be non-zero".into(),
            ));
        }
        if let Some(previous) = &self.supersedes {
            validate_text(previous, "supersedes package", 128)?;
            if previous == &self.package_id {
                return Err(CatalogError::InvalidMetadata(
                    "a package cannot supersede itself".into(),
                ));
            }
        }
        Ok(())
    }

    fn hardware_match(&self, target: &DriverTarget) -> bool {
        self.hardware_ids.iter().any(|candidate| {
            target.hardware_ids.iter().any(|actual| {
                candidate.eq_ignore_ascii_case(actual)
            })
        })
    }

    fn class_match(&self, target: &DriverTarget) -> bool {
        self.device_classes.iter().any(|candidate| {
            target.device_classes.iter().any(|actual| {
                candidate.eq_ignore_ascii_case(actual)
            })
        })
    }

    fn supports_target(
        &self,
        target: &DriverTarget,
        policy: &CompatibilityPolicy,
    ) -> bool {
        if self.operating_system != target.operating_system ||
            self.architecture != target.architecture ||
            target.os_version < self.minimum_os ||
            self.maximum_os_exclusive.is_some_and(|maximum| target.os_version >= maximum) {
            return false;
        }
        match self.channel {
            ReleaseChannel::Stable | ReleaseChannel::LongTermSupport => {}
            ReleaseChannel::Beta if !policy.allow_beta => return false,
            ReleaseChannel::Nightly if !policy.allow_nightly => return false,
            ReleaseChannel::Beta | ReleaseChannel::Nightly => {}
        }
        if policy.require_verified_signature && self.signature != SignatureState::Verified {
            return false;
        }
        self.hardware_match(target) ||
            (policy.allow_generic_class_match && self.class_match(target))
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct DriverRecommendation {
    pub package: DriverCatalogEntry,
    pub hardware_match: bool,
    pub lts_preferred: bool,
    pub compatible_os_range: (Version, Option<Version>),
}

#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct DriverCatalog {
    entries: Vec<DriverCatalogEntry>,
}

impl DriverCatalog {
    pub fn new(entries: Vec<DriverCatalogEntry>) -> Result<Self, CatalogError> {
        let mut identities = HashSet::new();
        for entry in &entries {
            entry.validate()?;
            let identity = format!(
                "{}:{}:{:?}:{:?}",
                entry.package_id, entry.version.major, entry.operating_system, entry.architecture
            );
            let identity = format!(
                "{identity}.{}.{}",
                entry.version.minor, entry.version.patch
            );
            if !identities.insert(identity.clone()) {
                return Err(CatalogError::DuplicatePackageVersion(identity));
            }
        }
        Ok(Self { entries })
    }

    pub fn entries(&self) -> &[DriverCatalogEntry] {
        &self.entries
    }

    pub fn insert(&mut self, entry: DriverCatalogEntry) -> Result<(), CatalogError> {
        entry.validate()?;
        if self.entries.iter().any(|existing| {
            existing.package_id == entry.package_id &&
            existing.version == entry.version &&
            existing.operating_system == entry.operating_system &&
            existing.architecture == entry.architecture
        }) {
            return Err(CatalogError::DuplicatePackageVersion(entry.package_id));
        }
        self.entries.push(entry);
        Ok(())
    }

    pub fn recommend(
        &self,
        target: &DriverTarget,
        policy: &CompatibilityPolicy,
    ) -> Result<DriverRecommendation, CatalogError> {
        if target.hardware_ids.is_empty() && target.device_classes.is_empty() {
            return Err(CatalogError::InvalidMetadata(
                "driver target must declare a hardware ID or device class".into(),
            ));
        }

        let mut candidates: Vec<&DriverCatalogEntry> = self.entries
            .iter()
            .filter(|entry| entry.supports_target(target, policy))
            .collect();
        if candidates.is_empty() {
            return Err(CatalogError::NoCompatibleDriver);
        }
        candidates.sort_by(|left, right| {
            let left_hardware = left.hardware_match(target);
            let right_hardware = right.hardware_match(target);
            right_hardware.cmp(&left_hardware)
                .then_with(|| {
                    let left_lts = policy.prefer_lts &&
                        left.channel == ReleaseChannel::LongTermSupport;
                    let right_lts = policy.prefer_lts &&
                        right.channel == ReleaseChannel::LongTermSupport;
                    right_lts.cmp(&left_lts)
                })
                .then_with(|| right.version.cmp(&left.version))
                .then_with(|| right.released_at.cmp(&left.released_at))
                .then_with(|| left.package_id.cmp(&right.package_id))
        });

        let best = candidates[0];
        let best_hardware = best.hardware_match(target);
        let best_lts = policy.prefer_lts && best.channel == ReleaseChannel::LongTermSupport;
        let tied: Vec<String> = candidates.iter()
            .take_while(|candidate| {
                candidate.hardware_match(target) == best_hardware &&
                (policy.prefer_lts && candidate.channel == ReleaseChannel::LongTermSupport) == best_lts &&
                candidate.version == best.version &&
                candidate.released_at == best.released_at
            })
            .map(|candidate| candidate.package_id.clone())
            .collect();
        if tied.len() > 1 {
            let mut unique = tied;
            unique.sort();
            unique.dedup();
            if unique.len() > 1 {
                return Err(CatalogError::AmbiguousCandidates(unique));
            }
        }

        Ok(DriverRecommendation {
            package: best.clone(),
            hardware_match: best_hardware,
            lts_preferred: best_lts,
            compatible_os_range: (best.minimum_os, best.maximum_os_exclusive),
        })
    }
}

