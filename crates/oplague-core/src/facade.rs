//! Four public application facades over OPlague's read-only evidence core.
//!
//! These entry points keep package parsing, device evidence, sensor assessment
//! and driver-plan admission behind one stable surface. They do not execute
//! driver installation or any other privileged host mutation.

use crate::assembly::{inspect_assembly_source, AssemblyInspectionError, AssemblyReport};
use crate::driver_catalog::{CatalogError, DriverCatalogEntry};
use crate::install_assessment::{
    assess_driver_install, InstallAssessment, InstallAssessmentInput,
};
use crate::sensors::{
    evaluate_sensor_batch as evaluate_sensor_batch_core, SensorCoverage, SensorEvidence,
    SensorEvidenceResult,
};

/// Inspect bounded assembly source and return source-attributed observations.
pub fn inspect_source(source: &str) -> Result<AssemblyReport, AssemblyInspectionError> {
    inspect_assembly_source(source)
}

/// Validate one catalog entry before it can participate in compatibility ranking.
pub fn inspect_driver_package(entry: &DriverCatalogEntry) -> Result<(), CatalogError> {
    entry.validate()
}

/// Evaluate a bounded sensor batch and its reported coverage.
pub fn evaluate_sensors(
    evidence: &[SensorEvidence],
    coverage_complete: bool,
) -> (Vec<SensorEvidenceResult>, SensorCoverage) {
    evaluate_sensor_batch_core(evidence, coverage_complete)
}

/// Assess a proposed driver change. This facade is evidence-only; can_apply
/// remains false even when all evidence is complete.
pub fn assess_driver_change(input: InstallAssessmentInput<'_>) -> InstallAssessment {
    assess_driver_install(input)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{DeviceStatus, SignatureState};

    #[test]
    fn source_inspection_uses_bounded_read_only_parser() {
        let report = inspect_source("mov eax, ebx").expect("source should be inspectable");
        assert_eq!(report.source_bytes, "mov eax, ebx".len());
    }

    #[test]
    fn empty_sensor_batch_preserves_read_only_contract() {
        let (results, coverage) = evaluate_sensors(&[], true);
        assert!(results.is_empty());
        assert_eq!(coverage.sensors_total, 0);
        assert!(coverage.coverage_complete);
        assert!(!coverage.actuation_performed);
    }

    #[test]
    fn driver_change_remains_incomplete_without_package_evidence() {
        let result = assess_driver_change(InstallAssessmentInput {
            package_sha256: None,
            signature: SignatureState::Unknown,
            exact_hardware_match: None,
            device_status: DeviceStatus::Present,
            recovery_point_available: true,
        });
        assert_eq!(result.status, crate::install_assessment::InstallAssessmentStatus::Incomplete);
        assert!(!result.can_apply);
    }
}
