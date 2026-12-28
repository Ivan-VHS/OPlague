//! One command facade over OPlague's read-only evidence and admission services.
//!
//! Every request is dispatched here, while domain algorithms stay in their
//! existing modules. The facade does not install drivers or mutate host state.

use crate::assembly::{inspect_assembly_source, AssemblyInspectionError, AssemblyReport};
use crate::driver_catalog::{CatalogError, DriverCatalogEntry};
use crate::install_assessment::{
    assess_driver_install, InstallAssessment, InstallAssessmentInput,
};
use crate::sensors::{
    evaluate_sensor_batch as evaluate_sensor_batch_core, SensorCoverage, SensorEvidence,
    SensorEvidenceResult,
};

/// A typed command accepted by the single public OPlague facade.
pub enum FacadeRequest<'a> {
    InspectSource {
        source: &'a str,
    },
    ValidateDriverEntry {
        entry: &'a DriverCatalogEntry,
    },
    EvaluateSensors {
        evidence: &'a [SensorEvidence],
        coverage_complete: bool,
    },
    AssessDriverChange {
        input: InstallAssessmentInput<'a>,
    },
}

/// The typed response corresponding to a facade command.
pub enum FacadeResponse {
    Assembly(Result<AssemblyReport, AssemblyInspectionError>),
    DriverEntry(Result<(), CatalogError>),
    Sensors {
        results: Vec<SensorEvidenceResult>,
        coverage: SensorCoverage,
    },
    DriverAssessment(InstallAssessment),
}

/// Execute one read-only OPlague domain command through a single API boundary.
pub fn execute(request: FacadeRequest<'_>) -> FacadeResponse {
    match request {
        FacadeRequest::InspectSource { source } => {
            FacadeResponse::Assembly(inspect_assembly_source(source))
        }
        FacadeRequest::ValidateDriverEntry { entry } => {
            FacadeResponse::DriverEntry(entry.validate())
        }
        FacadeRequest::EvaluateSensors {
            evidence,
            coverage_complete,
        } => {
            let (results, coverage) =
                evaluate_sensor_batch_core(evidence, coverage_complete);
            FacadeResponse::Sensors { results, coverage }
        }
        FacadeRequest::AssessDriverChange { input } => {
            FacadeResponse::DriverAssessment(assess_driver_install(input))
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{DeviceStatus, SignatureState};

    #[test]
    fn one_entry_dispatches_bounded_source_inspection() {
        let response = execute(FacadeRequest::InspectSource {
            source: "mov eax, ebx",
        });
        match response {
            FacadeResponse::Assembly(Ok(report)) => {
                assert_eq!(report.source_bytes, "mov eax, ebx".len());
            }
            _ => panic!("unexpected facade response"),
        }
    }

    #[test]
    fn one_entry_dispatches_empty_read_only_sensor_batch() {
        let response = execute(FacadeRequest::EvaluateSensors {
            evidence: &[],
            coverage_complete: true,
        });
        match response {
            FacadeResponse::Sensors { results, coverage } => {
                assert!(results.is_empty());
                assert_eq!(coverage.sensors_total, 0);
                assert!(coverage.coverage_complete);
                assert!(!coverage.actuation_performed);
            }
            _ => panic!("unexpected facade response"),
        }
    }

    #[test]
    fn one_entry_keeps_driver_assessment_non_mutating() {
        let response = execute(FacadeRequest::AssessDriverChange {
            input: InstallAssessmentInput {
                package_sha256: None,
                signature: SignatureState::Unknown,
                exact_hardware_match: None,
                device_status: DeviceStatus::Present,
                recovery_point_available: true,
            },
        });
        match response {
            FacadeResponse::DriverAssessment(result) => {
                assert_eq!(
                    result.status,
                    crate::install_assessment::InstallAssessmentStatus::Incomplete
                );
                assert!(!result.can_apply);
            }
            _ => panic!("unexpected facade response"),
        }
    }
}
