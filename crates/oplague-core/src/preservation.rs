//! Read-only storage replica evidence and bounded fixity comparison.
//!
//! This module compares measurements supplied by trusted local providers. It
//! does not mount, repair, delete, encrypt, or otherwise mutate storage.
use std::collections::BTreeSet;

/// Digest and size observed for one stored object.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ReplicaObservation {
    /// Opaque replica identifier.
    pub replica_id: String,
    /// Independently administered failure domain.
    pub failure_domain: String,
    /// Observed object digest as lowercase SHA-256 hex.
    pub sha256: Option<String>,
    /// Observed byte size.
    pub byte_size: Option<u64>,
    /// RFC 3339 observation timestamp.
    pub observed_at_utc: Option<String>,
    /// Provider says this observation is complete.
    pub complete: bool,
}

/// Fixity comparison outcome. Unknown evidence is never treated as success.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum FixityStatus {
    /// Digest and byte size match the registered source manifest.
    Verified,
    /// At least one observed digest or size differs.
    Mismatch,
    /// A replica is absent, incomplete, or lacks required evidence.
    Indeterminate,
}

/// Result of comparing one replica with the canonical manifest values.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct FixityResult {
    /// Replica identifier.
    pub replica_id: String,
    /// Comparison state.
    pub status: FixityStatus,
    /// Short explanation suitable for a diagnostic report.
    pub reason: &'static str,
}

fn valid_sha256(value: &str) -> bool {
    value.len() == 64
        && value
            .bytes()
            .all(|c| c.is_ascii_hexdigit() && !c.is_ascii_uppercase())
}

fn valid_token(value: &str) -> bool {
    !value.is_empty()
        && value.len() <= 96
        && value
            .bytes()
            .all(|c| c.is_ascii_alphanumeric() || b"._-".contains(&c))
}

fn valid_timestamp(value: &str) -> bool {
    // Deliberately narrow RFC3339 profile: UTC "Z", seconds, optional fractions.
    let Some((date, time)) = value.split_once('T') else {
        return false;
    };
    if date.len() != 10
        || !date.as_bytes().iter().enumerate().all(|(i, c)| {
            if [4, 7].contains(&i) {
                *c == b'-'
            } else {
                c.is_ascii_digit()
            }
        })
    {
        return false;
    }
    let clock = time.strip_suffix('Z').unwrap_or("");
    let Some((hms, fraction)) = clock.split_once('.') else {
        return clock.len() == 8
            && clock.as_bytes()[2] == b':'
            && clock.as_bytes()[5] == b':'
            && clock.bytes().enumerate().all(|(i, c)| {
                if [2, 5].contains(&i) {
                    c == b':'
                } else {
                    c.is_ascii_digit()
                }
            });
    };
    hms.len() == 8
        && hms.as_bytes()[2] == b':'
        && hms.as_bytes()[5] == b':'
        && hms.bytes().enumerate().all(|(i, c)| {
            if [2, 5].contains(&i) {
                c == b':'
            } else {
                c.is_ascii_digit()
            }
        })
        && !fraction.is_empty()
        && fraction.bytes().all(|c| c.is_ascii_digit())
}

/// Compare observed copies with canonical digest/size without changing storage.
pub fn compare_fixity(
    expected_sha256: &str,
    expected_byte_size: u64,
    observation: &ReplicaObservation,
) -> FixityResult {
    let result = |status, reason| FixityResult {
        replica_id: observation.replica_id.clone(),
        status,
        reason,
    };
    if !valid_sha256(expected_sha256)
        || !valid_token(&observation.replica_id)
        || !valid_token(&observation.failure_domain)
    {
        return result(
            FixityStatus::Indeterminate,
            "invalid_manifest_or_replica_identity",
        );
    }
    if !observation.complete {
        return result(
            FixityStatus::Indeterminate,
            "provider_observation_incomplete",
        );
    }
    let (Some(actual_sha), Some(actual_size), Some(timestamp)) = (
        &observation.sha256,
        observation.byte_size,
        &observation.observed_at_utc,
    ) else {
        return result(
            FixityStatus::Indeterminate,
            "digest_size_or_timestamp_missing",
        );
    };
    if !valid_sha256(actual_sha) || !valid_timestamp(timestamp) {
        return result(FixityStatus::Indeterminate, "malformed_provider_evidence");
    }
    if actual_sha != expected_sha256 || actual_size != expected_byte_size {
        return result(FixityStatus::Mismatch, "digest_or_byte_size_mismatch");
    }
    result(FixityStatus::Verified, "digest_and_byte_size_match")
}

/// Count independent failure domains represented by verified replicas.
pub fn independent_verified_domains(
    results: &[FixityResult],
    observations: &[ReplicaObservation],
) -> usize {
    let verified: BTreeSet<&str> = results
        .iter()
        .filter(|r| r.status == FixityStatus::Verified)
        .map(|r| r.replica_id.as_str())
        .collect();
    observations
        .iter()
        .filter(|o| verified.contains(o.replica_id.as_str()))
        .map(|o| o.failure_domain.as_str())
        .collect::<BTreeSet<_>>()
        .len()
}

#[cfg(test)]
mod tests {
    use super::*;

    fn observation(id: &str, domain: &str, digest: &str, size: u64) -> ReplicaObservation {
        ReplicaObservation {
            replica_id: id.into(),
            failure_domain: domain.into(),
            sha256: Some(digest.into()),
            byte_size: Some(size),
            observed_at_utc: Some("2026-12-05T12:00:00Z".into()),
            complete: true,
        }
    }

    #[test]
    fn exact_digest_and_size_are_verified() {
        let digest = "a".repeat(64);
        let result = compare_fixity(
            &digest,
            42,
            &observation("replica-a", "zone-a", &digest, 42),
        );
        assert_eq!(result.status, FixityStatus::Verified);
    }

    #[test]
    fn size_or_digest_difference_is_a_mismatch() {
        let digest = "a".repeat(64);
        assert_eq!(
            compare_fixity(
                &digest,
                42,
                &observation("replica-a", "zone-a", &"b".repeat(64), 42)
            )
            .status,
            FixityStatus::Mismatch
        );
        assert_eq!(
            compare_fixity(
                &digest,
                42,
                &observation("replica-b", "zone-b", &digest, 41)
            )
            .status,
            FixityStatus::Mismatch
        );
    }

    #[test]
    fn missing_or_malformed_observation_is_indeterminate() {
        let digest = "a".repeat(64);
        let mut item = observation("replica-a", "zone-a", &digest, 42);
        item.complete = false;
        assert_eq!(
            compare_fixity(&digest, 42, &item).status,
            FixityStatus::Indeterminate
        );
        item.complete = true;
        item.observed_at_utc = Some("tomorrow".into());
        assert_eq!(
            compare_fixity(&digest, 42, &item).status,
            FixityStatus::Indeterminate
        );
    }

    #[test]
    fn only_distinct_failure_domains_count_as_independent() {
        let digest = "a".repeat(64);
        let observations = vec![
            observation("replica-a", "zone-a", &digest, 42),
            observation("replica-b", "zone-a", &digest, 42),
            observation("replica-c", "zone-b", &digest, 42),
        ];
        let results: Vec<_> = observations
            .iter()
            .map(|o| compare_fixity(&digest, 42, o))
            .collect();
        assert_eq!(independent_verified_domains(&results, &observations), 2);
    }
}
