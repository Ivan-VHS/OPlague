//! OPlague's read-only human-agency layer.
//!
//! It stages inspection plans and findings locally. It cannot install, load,
//! enable, remove or modify drivers, and imported package data is never executed.

use std::collections::{BTreeMap, BTreeSet};

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum AgencyError {
    Invalid,
    Stale,
    NotFound,
    PermissionDenied,
    ConfirmationRequired,
    UnsupportedOperation,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Snapshot {
    pub revision: u64,
    pub author: String,
    pub reason: String,
    pub at_ms: u64,
    pub findings: BTreeMap<String, String>,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SharedValue {
    pub value: String,
    pub actor: String,
    pub clock: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct UiProfile {
    pub target_px: u8,
    pub text_scale: u8,
    pub voice_primary: bool,
    pub captions: bool,
    pub one_hand: bool,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Explanation {
    pub status: String,
    pub factors: Vec<(String, String, i32)>,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct PrivacyReceipt {
    pub subject: String,
    pub field: String,
    pub purpose: String,
    pub destination: String,
    pub at_ms: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Proposal {
    pub id: String,
    pub action: String,
    pub summary: String,
    pub pending: bool,
    pub irreversible: bool,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Memory {
    pub value: String,
    pub subject: String,
    pub scope: String,
    pub consumer: String,
    pub expires_ms: u64,
}

#[derive(Debug, Clone)]
struct Preview {
    base_revision: u64,
    candidate: BTreeMap<String, String>,
}

#[derive(Debug, Clone)]
pub struct Agency {
    state: BTreeMap<String, String>,
    history: Vec<Snapshot>,
    previews: BTreeMap<u64, Preview>,
    next_preview: u64,
    shared: BTreeMap<String, SharedValue>,
    receipts: Vec<PrivacyReceipt>,
    memories: BTreeMap<String, Memory>,
    attention_day: String,
    attention_used: u32,
    proposals: BTreeMap<String, Proposal>,
}

impl Agency {
    pub fn new(initial: BTreeMap<String, String>) -> Self {
        let initial_snapshot = Snapshot {
            revision: 0, author: "system".into(), reason: "initial".into(),
            at_ms: 0, findings: initial.clone(),
        };
        Self {
            state: initial, history: vec![initial_snapshot], previews: BTreeMap::new(),
            next_preview: 1, shared: BTreeMap::new(), receipts: Vec::new(),
            memories: BTreeMap::new(), attention_day: String::new(),
            attention_used: 0, proposals: BTreeMap::new(),
        }
    }

    pub fn revision(&self) -> u64 { self.history.last().map_or(0, |row| row.revision) }
    pub fn findings(&self) -> &BTreeMap<String, String> { &self.state }
    pub fn timeline(&self) -> &[Snapshot] { &self.history }

    pub fn commit(
        &mut self, updates: BTreeMap<String, String>, removals: &[String],
        author: &str, reason: &str, at_ms: u64, expected: u64,
    ) -> Result<u64, AgencyError> {
        if author.trim().is_empty() || reason.trim().is_empty() { return Err(AgencyError::Invalid); }
        if expected != self.revision() { return Err(AgencyError::Stale); }
        let mut candidate = self.state.clone();
        for key in removals { candidate.remove(key); }
        candidate.extend(updates);
        self.append(candidate, author, reason, at_ms)
    }

    pub fn preview(&mut self, updates: BTreeMap<String, String>, removals: &[String]) -> Result<u64, AgencyError> {
        let mut candidate = self.state.clone();
        for key in removals { candidate.remove(key); }
        candidate.extend(updates);
        let token = self.next_preview;
        self.next_preview = self.next_preview.checked_add(1).ok_or(AgencyError::Invalid)?;
        self.previews.insert(token, Preview { base_revision: self.revision(), candidate });
        Ok(token)
    }

    pub fn commit_preview(&mut self, token: u64, author: &str, at_ms: u64) -> Result<u64, AgencyError> {
        let preview = self.previews.remove(&token).ok_or(AgencyError::NotFound)?;
        if preview.base_revision != self.revision() { return Err(AgencyError::Stale); }
        self.append(preview.candidate, author, "apply inspection preview", at_ms)
    }

    pub fn undo_to(&mut self, revision: u64, author: &str, at_ms: u64) -> Result<u64, AgencyError> {
        let target = self.history.iter().find(|row| row.revision == revision)
            .ok_or(AgencyError::NotFound)?.findings.clone();
        self.append(target, author, "restore prior inspection workspace", at_ms)
    }

    fn append(&mut self, state: BTreeMap<String, String>, author: &str,
              reason: &str, at_ms: u64) -> Result<u64, AgencyError> {
        if author.trim().is_empty() { return Err(AgencyError::Invalid); }
        let revision = self.revision().checked_add(1).ok_or(AgencyError::Invalid)?;
        self.state = state.clone();
        self.history.push(Snapshot { revision, author: author.into(), reason: reason.into(),
                                     at_ms, findings: state });
        Ok(revision)
    }

    /// Versioned, open, line-oriented export. Values are UTF-8 hex so delimiters
    /// cannot alter record structure. This is a data interchange format, not a signature.
    pub fn export_open(&self) -> String {
        let mut out = format!("OPLAGUE-AGENCY-V1\n{}\n", self.revision());
        for row in &self.history {
            out.push_str(&format!("R\t{}\t{}\t{}\t{}\n", row.revision, row.at_ms,
                                  hex(row.author.as_bytes()), hex(row.reason.as_bytes())));
            for (key, value) in &row.findings {
                out.push_str(&format!("F\t{}\t{}\n", hex(key.as_bytes()), hex(value.as_bytes())));
            }
        }
        out
    }

    pub fn merge_shared(&mut self, key: &str, incoming: SharedValue) -> Result<(), AgencyError> {
        if key.is_empty() || incoming.actor.is_empty() { return Err(AgencyError::Invalid); }
        let should_replace = self.shared.get(key).map_or(true, |old|
            (incoming.clock, &incoming.actor) > (old.clock, &old.actor));
        if should_replace { self.shared.insert(key.into(), incoming); }
        Ok(())
    }

    pub fn explain(status: &str, mut factors: Vec<(String, String, i32)>) -> Explanation {
        factors.sort_by(|a, b| b.2.abs().cmp(&a.2.abs()).then_with(|| a.0.cmp(&b.0)));
        Explanation { status: status.into(), factors }
    }

    pub fn ui_profile(in_vehicle: bool, noisy: bool, tired_eyes: bool, one_hand: bool) -> UiProfile {
        UiProfile {
            target_px: if in_vehicle || one_hand { 56 } else { 44 },
            text_scale: if tired_eyes { 125 } else { 100 },
            voice_primary: in_vehicle, captions: noisy,
            one_hand: in_vehicle || one_hand,
        }
    }

    pub fn record_privacy(&mut self, receipt: PrivacyReceipt) -> Result<(), AgencyError> {
        if receipt.subject.is_empty() || receipt.field.is_empty() ||
           receipt.purpose.is_empty() || receipt.destination.is_empty() {
            return Err(AgencyError::Invalid);
        }
        self.receipts.push(receipt);
        Ok(())
    }

    pub fn privacy_report(&self, subject: &str) -> Vec<PrivacyReceipt> {
        self.receipts.iter().filter(|row| row.subject == subject).cloned().collect()
    }

    pub fn forget_subject(&mut self, subject: &str) {
        self.receipts.retain(|row| row.subject != subject);
        self.memories.retain(|_, row| row.subject != subject);
    }

    pub fn remember(&mut self, key: &str, memory: Memory) -> Result<(), AgencyError> {
        if key.is_empty() || memory.subject.is_empty() || memory.scope.is_empty() ||
           memory.consumer.is_empty() { return Err(AgencyError::Invalid); }
        self.memories.insert(key.into(), memory);
        Ok(())
    }

    pub fn recall(&self, key: &str, scope: &str, consumer: &str, now_ms: u64) -> Option<&str> {
        self.memories.get(key).and_then(|memory| {
            if memory.scope == scope && memory.consumer == consumer && now_ms <= memory.expires_ms {
                Some(memory.value.as_str())
            } else { None }
        })
    }

    pub fn attention(&mut self, day: &str, budget: u32, urgent: bool) -> Result<bool, AgencyError> {
        if day.is_empty() { return Err(AgencyError::Invalid); }
        if self.attention_day != day { self.attention_day = day.into(); self.attention_used = 0; }
        if urgent { return Ok(true); }
        if self.attention_used >= budget { return Ok(false); }
        self.attention_used += 1;
        Ok(true)
    }

    pub fn propose(&mut self, id: &str, action: &str, summary: &str, irreversible: bool)
        -> Result<(), AgencyError> {
        if id.is_empty() || action.is_empty() || summary.trim().is_empty() || !irreversible {
            return Err(AgencyError::Invalid);
        }
        self.proposals.insert(id.into(), Proposal { id: id.into(), action: action.into(),
            summary: summary.into(), pending: true, irreversible });
        Ok(())
    }

    pub fn confirm_proposal(&mut self, id: &str, human_confirmed: bool) -> Result<(), AgencyError> {
        let proposal = self.proposals.get_mut(id).ok_or(AgencyError::NotFound)?;
        if !proposal.pending { return Err(AgencyError::Invalid); }
        if !human_confirmed { return Err(AgencyError::ConfirmationRequired); }
        proposal.pending = false;
        Ok(())
    }

    pub fn validate_extension(actions: &[&str], capabilities: &[&str],
                              granted: &[&str], max_steps: usize) -> Result<(), AgencyError> {
        if actions.len() > max_steps { return Err(AgencyError::PermissionDenied); }
        let grants: BTreeSet<&str> = granted.iter().copied().collect();
        if capabilities.iter().any(|cap| !grants.contains(cap)) {
            return Err(AgencyError::PermissionDenied);
        }
        let allowed = ["inventory.read", "package.inspect", "evidence.compare", "report.export"];
        if actions.iter().any(|action| !allowed.contains(action)) {
            return Err(AgencyError::UnsupportedOperation);
        }
        Ok(())
    }
}

fn hex(bytes: &[u8]) -> String {
    const DIGITS: &[u8; 16] = b"0123456789abcdef";
    let mut out = String::with_capacity(bytes.len() * 2);
    for byte in bytes {
        out.push(DIGITS[(byte >> 4) as usize] as char);
        out.push(DIGITS[(byte & 0x0f) as usize] as char);
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn revisions_preview_and_restore() {
        let mut agency = Agency::new(BTreeMap::from([("device".into(), "unknown".into())]));
        let token = agency.preview(BTreeMap::from([("device".into(), "candidate".into())]), &[]).unwrap();
        assert_eq!(agency.findings()["device"], "unknown");
        agency.commit_preview(token, "reviewer", 10).unwrap();
        agency.undo_to(0, "reviewer", 20).unwrap();
        assert_eq!(agency.findings()["device"], "unknown");
        assert_eq!(agency.timeline().len(), 3);
    }

    #[test]
    fn stale_preview_and_compare_swap() {
        let mut agency = Agency::new(BTreeMap::new());
        let token = agency.preview(BTreeMap::from([("x".into(), "1".into())]), &[]).unwrap();
        agency.commit(BTreeMap::from([("y".into(), "2".into())]), &[], "a", "edit", 1, 0).unwrap();
        assert_eq!(agency.commit_preview(token, "a", 2), Err(AgencyError::Stale));
    }

    #[test]
    fn read_only_extension_gate_and_irreversible_confirmation() {
        assert_eq!(Agency::validate_extension(&["package.inspect"], &["package.read"],
            &["package.read"], 8), Ok(()));
        assert_eq!(Agency::validate_extension(&["driver.install"], &["driver.write"],
            &["driver.write"], 8), Err(AgencyError::UnsupportedOperation));
        let mut agency = Agency::new(BTreeMap::new());
        agency.propose("p1", "share-report", "Share report with reviewer", true).unwrap();
        assert_eq!(agency.confirm_proposal("p1", false), Err(AgencyError::ConfirmationRequired));
        agency.confirm_proposal("p1", true).unwrap();
    }

    #[test]
    fn local_context_privacy_attention_and_explanations() {
        let mut agency = Agency::new(BTreeMap::new());
        agency.record_privacy(PrivacyReceipt { subject: "s1".into(), field: "device-id".into(),
            purpose: "inventory".into(), destination: "local".into(), at_ms: 1 }).unwrap();
        agency.remember("platform", Memory { value: "win32".into(), subject: "s1".into(),
            scope: "report".into(), consumer: "workbench".into(), expires_ms: 50 }).unwrap();
        assert_eq!(agency.recall("platform", "report", "workbench", 20), Some("win32"));
        assert!(agency.attention("day", 1, false).unwrap());
        assert!(!agency.attention("day", 1, false).unwrap());
        assert!(agency.attention("day", 1, true).unwrap());
        agency.forget_subject("s1");
        assert!(agency.privacy_report("s1").is_empty());
        assert!(agency.recall("platform", "report", "workbench", 20).is_none());
        let explanation = Agency::explain("review", vec![("hash".into(), "sha256:abc".into(), 9),
                                                         ("size".into(), "manifest:3".into(), -1)]);
        assert_eq!(explanation.factors[0].0, "hash");
    }
}
