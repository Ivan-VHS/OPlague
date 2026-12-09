//! Bounded, read-only inspection of assembly source text.
//!
//! This module classifies likely syntax and records source facts. It does not
//! validate complete instruction encodings, assemble, link, load, or execute code.

use std::collections::HashSet;

/// Maximum UTF-8 source size accepted by the inspector.
pub const MAX_ASSEMBLY_SOURCE_BYTES: usize = 1024 * 1024;
/// Maximum number of logical lines accepted by one inspection.
pub const MAX_ASSEMBLY_LINES: usize = 65_536;
/// Maximum UTF-8 bytes in one source line.
pub const MAX_ASSEMBLY_LINE_BYTES: usize = 4096;
/// Per-category retained finding limit. Counts remain exact after truncation.
pub const MAX_RETAINED_FINDINGS: usize = 2048;

/// Likely instruction-set family inferred from syntax markers.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum AssemblyArchitecture {
    /// Intel x86 32-bit instruction set.
    X86,
    /// Intel x86-64 instruction set.
    X86_64,
    /// 32-bit ARM instruction set.
    Arm32,
    /// AArch64 instruction set.
    Aarch64,
    /// RISC-V integer or extension mnemonics.
    RiscV,
    /// Conflicting architecture evidence in one source.
    Mixed,
    /// Not enough evidence to classify the input.
    Unknown,
}

/// Likely source dialect inferred from directives and operand spelling.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum AssemblyDialect {
    /// GNU assembler using AT&T operand/register spelling.
    GnuAtt,
    /// GNU assembler using Intel operand spelling.
    GnuIntel,
    /// NASM/YASM-style Intel syntax.
    NasmIntel,
    /// ARM unified assembler syntax.
    ArmUnified,
    /// RISC-V assembly syntax.
    RiscV,
    /// Syntax markers are insufficient to select a dialect.
    Unknown,
}

/// A source label found at the start of a statement.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct AssemblyLabel {
    /// One-based source line.
    pub line: u32,
    /// Label spelling without the trailing colon.
    pub name: String,
    /// True when this name was already defined earlier in the source.
    pub duplicate: bool,
}

/// A candidate instruction mnemonic. The inspector records source spelling;
/// a recognised class is descriptive only and is not an opcode validation.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct AssemblyInstruction {
    /// One-based source line.
    pub line: u32,
    /// One-based UTF-8 byte column.
    pub column: u32,
    /// Lowercase mnemonic spelling.
    pub mnemonic: String,
    /// Broad descriptive class, when recognised.
    pub class: Option<&'static str>,
    /// True when the mnemonic may alter privileged/system execution state.
    pub sensitive: bool,
}

/// A directive or data-definition token found in source.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct AssemblyDirective {
    /// One-based source line.
    pub line: u32,
    /// Lowercase directive spelling.
    pub name: String,
}

/// Non-fatal source observations.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct AssemblyDiagnostic {
    /// One-based source line.
    pub line: u32,
    /// Stable diagnostic identifier.
    pub code: &'static str,
    /// Human-readable explanation.
    pub message: String,
}

/// Read-only assembly source inventory.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct AssemblyReport {
    /// Best-effort architecture classification.
    pub architecture: AssemblyArchitecture,
    /// Best-effort source dialect classification.
    pub dialect: AssemblyDialect,
    /// Number of source lines.
    pub line_count: usize,
    /// Exact number of candidate instructions seen.
    pub instruction_count: usize,
    /// Exact number of directives seen.
    pub directive_count: usize,
    /// Retained labels, up to the bounded finding limit.
    pub labels: Vec<AssemblyLabel>,
    /// Retained instructions, up to the bounded finding limit.
    pub instructions: Vec<AssemblyInstruction>,
    /// Retained directives, up to the bounded finding limit.
    pub directives: Vec<AssemblyDirective>,
    /// Duplicate-label and mixed-architecture observations.
    pub diagnostics: Vec<AssemblyDiagnostic>,
    /// True when a retained finding category reached its configured cap.
    pub findings_truncated: bool,
}

/// Input rejected before inspection due to resource or encoding constraints.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum AssemblyInspectionError {
    /// Source exceeds the configured byte limit.
    SourceTooLarge,
    /// Source contains an embedded NUL byte.
    EmbeddedNul,
    /// Source contains more lines than the configured limit.
    TooManyLines,
    /// A line exceeds the configured byte limit.
    LineTooLong { line: usize, bytes: usize },
}

impl std::fmt::Display for AssemblyInspectionError {
    fn fmt(&self, formatter: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            Self::SourceTooLarge => write!(formatter, "assembly source exceeds the 1 MiB limit"),
            Self::EmbeddedNul => write!(formatter, "assembly source contains an embedded NUL byte"),
            Self::TooManyLines => write!(formatter, "assembly source exceeds the line-count limit"),
            Self::LineTooLong { line, bytes } => write!(
                formatter,
                "assembly line {line} contains {bytes} bytes; the limit is {MAX_ASSEMBLY_LINE_BYTES}"
            ),
        }
    }
}

impl std::error::Error for AssemblyInspectionError {}

const X86_64_MARKERS: &[&str] = &[
    "rax", "rbx", "rcx", "rdx", "rsi", "rdi", "rsp", "rbp", "r8", "r9",
    "r10", "r11", "r12", "r13", "r14", "r15", "movabs", "syscall", "endbr64",
];
const X86_MARKERS: &[&str] = &[
    "eax", "ebx", "ecx", "edx", "esi", "edi", "esp", "ebp", "eip", "pushl",
    "popl", "movl", "retl", "cli", "hlt", "in", "out",
];
const AARCH64_MARKERS: &[&str] = &[
    "adrp", "stp", "ldp", "blr", "br", "cbz", "cbnz", "tbz", "tbnz",
    "csel", "cset", "eret", "mrs", "msr", "svc",
];
const ARM32_MARKERS: &[&str] = &[
    "ldmia", "stmia", "ldmfd", "stmfd", "bx", "blx", "rfe", "swi",
];
const RISCV_MARKERS: &[&str] = &[
    "addi", "slti", "sltiu", "xori", "ori", "andi", "slli", "srli", "srai",
    "lui", "auipc", "jal", "jalr", "beq", "bne", "blt", "bge", "bltu",
    "bgeu", "lb", "lh", "lw", "lbu", "lhu", "sb", "sh", "sw", "ecall",
    "ebreak", "fence", "fence.i", "mret", "sret", "wfi", "sfence.vma",
];

fn contains_register_marker(operands: &str, marker: &str) -> bool {
    operands.split(|character: char| {
        !(character.is_ascii_alphanumeric() || character == '_')
    }).any(|token| token.eq_ignore_ascii_case(marker))
}

fn has_any_marker(mnemonic: &str, operands: &str, markers: &[&str]) -> bool {
    markers.iter().any(|marker| {
        mnemonic.eq_ignore_ascii_case(marker) || contains_register_marker(operands, marker)
    })
}

fn instruction_class(mnemonic: &str) -> Option<&'static str> {
    match mnemonic {
        "mov" | "movabs" | "movq" | "movl" | "lea" | "leaq" | "ldr" | "str"
        | "ldp" | "stp" | "lb" | "lh" | "lw" | "lbu" | "lhu" | "sb" | "sh" | "sw"
        | "push" | "pushq" | "pushl" | "pop" | "popq" | "popl" => Some("data-movement"),
        "add" | "addq" | "addl" | "sub" | "subq" | "subl" | "inc" | "dec"
        | "imul" | "mul" | "idiv" | "div" | "addi" | "slti" | "sltiu" | "lui"
        | "auipc" | "slli" | "srli" | "srai" | "sll" | "srl" | "sra" => Some("arithmetic"),
        "and" | "andi" | "or" | "ori" | "xor" | "xori" | "test" | "cmp"
        | "slt" | "sltu" => Some("logic"),
        "call" | "callq" | "jmp" | "je" | "jne" | "jz" | "jnz" | "ja" | "jb"
        | "jae" | "jbe" | "jal" | "jalr" | "beq" | "bne" | "blt" | "bge"
        | "bltu" | "bgeu" | "br" | "blr" | "cbz" | "cbnz" | "b" | "bl"
        | "ret" | "retq" | "bx" | "blx" => Some("control-flow"),
        "syscall" | "sysenter" | "int" | "int3" | "ud2" | "ecall" | "ebreak"
        | "svc" | "hvc" | "smc" | "mret" | "sret" | "wfi" | "wfe"
        | "sfence.vma" | "fence" | "fence.i" | "eret" | "cli" | "sti" | "hlt"
        | "rdmsr" | "wrmsr" | "lgdt" | "lidt" | "invlpg" | "dsb" | "isb"
        | "tlbi" | "mrs" | "msr" => Some("system"),
        "nop" | "nopw" | "nopq" | "leave" | "leaveq" | "cld" | "std" => Some("other"),
        _ => None,
    }
}

fn is_sensitive_instruction(mnemonic: &str, operands: &str) -> bool {
    let name = mnemonic.to_ascii_lowercase();
    let fixed = [
        "cli", "sti", "hlt", "in", "out", "rdmsr", "wrmsr", "lgdt", "lidt",
        "lldt", "ltr", "lmsw", "invlpg", "wbinvd", "clts", "mret", "sret",
        "wfi", "wfe", "sfence.vma", "hfence.vvma", "hfence.gvma", "eret",
        "dsb", "isb", "tlbi", "smc", "hvc",
    ];
    fixed.contains(&name.as_str()) ||
        (name == "mov" && (
            operands.contains("cr") || operands.contains("Cr") ||
            operands.contains("dr") || operands.contains("Dr") ||
            operands.contains("msr") || operands.contains("MSR")
        ))
}

fn classify_architecture(
    mnemonic: &str,
    operands: &str,
    scores: &mut [u32; 6],
    saw_att: &mut bool,
    saw_nasm: &mut bool,
    saw_gnu_intel: &mut bool,
    saw_gas_directive: &mut bool,
) {
    let lower_mnemonic = mnemonic.to_ascii_lowercase();
    let lower_operands = operands.to_ascii_lowercase();
    if operands.contains('%') {
        *saw_att = true;
    }
    if lower_mnemonic == ".intel_syntax" {
        *saw_gnu_intel = true;
    }
    if lower_mnemonic == "bits" || lower_mnemonic == "section" ||
        lower_mnemonic == "global" || lower_mnemonic == "extern" {
        if lower_operands.contains(".text") || lower_mnemonic != "extern" {
            *saw_nasm = true;
        }
    }
    if lower_mnemonic == ".globl" || lower_mnemonic == ".type" ||
        lower_mnemonic == ".section" || lower_mnemonic == ".cfi_startproc" {
        *saw_gas_directive = true;
    }

    if has_any_marker(&lower_mnemonic, &lower_operands, X86_64_MARKERS) ||
        matches!(lower_mnemonic.as_str(),
            "movq" | "movabsq" | "leaq" | "addq" | "subq" | "xorq" |
            "cmpq" | "testq" | "pushq" | "popq" | "retq") ||
        lower_mnemonic == "endbr32" {
        scores[1] = scores[1].saturating_add(3);
    }
    if has_any_marker(&lower_mnemonic, &lower_operands, X86_MARKERS) {
        scores[0] = scores[0].saturating_add(2);
    }
    if has_any_marker(&lower_mnemonic, &lower_operands, AARCH64_MARKERS) ||
        lower_operands.split(|c: char| !c.is_ascii_alphanumeric()).any(|token| {
            token.len() > 1 && token.starts_with('w') &&
                token[1..].bytes().all(|byte| byte.is_ascii_digit())
        }) {
        scores[3] = scores[3].saturating_add(3);
    }
    if has_any_marker(&lower_mnemonic, &lower_operands, ARM32_MARKERS) ||
        lower_operands.split(|c: char| !c.is_ascii_alphanumeric()).any(|token| {
            token.len() > 1 && token.starts_with('r') &&
                token[1..].bytes().all(|byte| byte.is_ascii_digit())
        }) {
        scores[2] = scores[2].saturating_add(2);
    }
    if has_any_marker(&lower_mnemonic, &lower_operands, RISCV_MARKERS) {
        scores[4] = scores[4].saturating_add(3);
    }

    if lower_mnemonic == ".option" || lower_mnemonic == ".attribute" ||
        lower_mnemonic == ".insn" {
        scores[4] = scores[4].saturating_add(1);
    }
}

fn architecture_from_scores(scores: [u32; 6]) -> AssemblyArchitecture {
    let mut best_index = 5usize;
    let mut best_score = 0u32;
    let mut active = 0usize;
    for (index, score) in scores.iter().copied().enumerate() {
        if score > 0 {
            active += 1;
        }
        if score > best_score {
            best_score = score;
            best_index = index;
        }
    }
    if best_score == 0 {
        return AssemblyArchitecture::Unknown;
    }
    if active > 1 {
        let mut second = 0u32;
        for (index, score) in scores.iter().copied().enumerate() {
            if index != best_index {
                second = second.max(score);
            }
        }
        if second >= best_score / 2 && second >= 3 {
            return AssemblyArchitecture::Mixed;
        }
    }
    match best_index {
        0 => AssemblyArchitecture::X86,
        1 => AssemblyArchitecture::X86_64,
        2 => AssemblyArchitecture::Arm32,
        3 => AssemblyArchitecture::Aarch64,
        4 => AssemblyArchitecture::RiscV,
        _ => AssemblyArchitecture::Unknown,
    }
}

fn dialect_from_markers(
    architecture: AssemblyArchitecture,
    saw_att: bool,
    saw_nasm: bool,
    saw_gnu_intel: bool,
    saw_gas_directive: bool,
) -> AssemblyDialect {
    if saw_att {
        AssemblyDialect::GnuAtt
    } else if saw_gnu_intel {
        AssemblyDialect::GnuIntel
    } else if saw_nasm {
        AssemblyDialect::NasmIntel
    } else {
        match architecture {
            AssemblyArchitecture::Arm32 | AssemblyArchitecture::Aarch64 =>
                AssemblyDialect::ArmUnified,
            AssemblyArchitecture::RiscV => AssemblyDialect::RiscV,
            AssemblyArchitecture::X86 | AssemblyArchitecture::X86_64 if saw_gas_directive =>
                AssemblyDialect::GnuIntel,
            _ => AssemblyDialect::Unknown,
        }
    }
}

fn strip_line_comment(line: &str) -> &str {
    let bytes = line.as_bytes();
    let mut quoted = false;
    let mut escaped = false;
    for index in 0..bytes.len() {
        let byte = bytes[index];
        if quoted {
            if escaped {
                escaped = false;
            } else if byte == b'\\' {
                escaped = true;
            } else if byte == b'"' {
                quoted = false;
            }
            continue;
        }
        if byte == b'"' {
            quoted = true;
            continue;
        }
        if byte == b';' || (byte == b'/' && bytes.get(index + 1) == Some(&b'/')) {
            return &line[..index];
        }
        if byte == b'#' {
            let previous = line[..index].trim_end().chars().last();
            if previous.is_none() || !matches!(previous, Some(',' | '(' | '+' | '-')) {
                return &line[..index];
            }
        }
        if byte == b'@' && (index == 0 || bytes[index - 1].is_ascii_whitespace()) {
            let previous = line[..index].trim_end().chars().last();
            if previous.is_none() || previous != Some(',') {
                return &line[..index];
            }
        }
    }
    line
}

/// Inspect source text without invoking an assembler, linker, loader or host tool.
///
/// This is an inventory, not a complete parser: operand validity and exact
/// instruction encodings are intentionally left to a trusted offline toolchain.
pub fn inspect_assembly_source(
    source: &str,
) -> Result<AssemblyReport, AssemblyInspectionError> {
    if source.len() > MAX_ASSEMBLY_SOURCE_BYTES {
        return Err(AssemblyInspectionError::SourceTooLarge);
    }
    if source.as_bytes().contains(&0) {
        return Err(AssemblyInspectionError::EmbeddedNul);
    }
    let line_count = source.lines().count();
    if line_count > MAX_ASSEMBLY_LINES {
        return Err(AssemblyInspectionError::TooManyLines);
    }

    let mut report = AssemblyReport {
        architecture: AssemblyArchitecture::Unknown,
        dialect: AssemblyDialect::Unknown,
        line_count,
        instruction_count: 0,
        directive_count: 0,
        labels: Vec::new(),
        instructions: Vec::new(),
        directives: Vec::new(),
        diagnostics: Vec::new(),
        findings_truncated: false,
    };
    let mut defined_labels = HashSet::new();
    let mut architecture_scores = [0u32; 6];
    let mut saw_att = false;
    let mut saw_nasm = false;
    let mut saw_gnu_intel = false;
    let mut saw_gas_directive = false;

    for (line_index, raw_line) in source.lines().enumerate() {
        let line_number = line_index + 1;
        let line = raw_line.trim_end_matches('\r');
        if line.len() > MAX_ASSEMBLY_LINE_BYTES {
            return Err(AssemblyInspectionError::LineTooLong {
                line: line_number,
                bytes: line.len(),
            });
        }
        let visible = strip_line_comment(line);
        let mut statement = visible.trim_start();
        if statement.is_empty() {
            continue;
        }
        let leading_bytes = visible.len() - statement.len();

        if let Some(colon) = statement.find(':') {
            let candidate = &statement[..colon];
            let valid_label = !candidate.is_empty() &&
                candidate.bytes().all(|byte| byte.is_ascii_alphanumeric() ||
                    matches!(byte, b'_' | b'.' | b'
                let duplicate = !defined_labels.insert(candidate.to_owned());
                if report.labels.len() < MAX_RETAINED_FINDINGS {
                    report.labels.push(AssemblyLabel {
                        line: line_number as u32,
                        name: candidate.to_owned(),
                        duplicate,
                    });
                } else {
                    report.findings_truncated = true;
                }
                if duplicate {
                    if report.diagnostics.len() < MAX_RETAINED_FINDINGS {
                        report.diagnostics.push(AssemblyDiagnostic {
                            line: line_number as u32,
                            code: "OPL-ASM-E001",
                            message: format!("label {candidate:?} is defined more than once"),
                        });
                    } else {
                        report.findings_truncated = true;
                    }
                }
                let consumed = colon + 1;
                statement = statement[consumed..].trim_start();
                if statement.is_empty() {
                    continue;
                }
            }
        }

        let first_end = statement.find(char::is_whitespace).unwrap_or(statement.len());
        let token = &statement[..first_end];
        let operands = statement[first_end..].trim();
        let lower = token.to_ascii_lowercase();
        let column = (leading_bytes + (visible.len() - statement.len())) as u32 + 1;

        if lower.starts_with('.') || matches!(
            lower.as_str(),
            "section" | "segment" | "bits" | "org" | "align" | "db" | "dw" |
            "dd" | "dq" | "dt" | "resb" | "resw" | "resd" | "resq" | "times" | "equ"
        ) {
            report.directive_count = report.directive_count.saturating_add(1);
            classify_architecture(
                &lower, operands, &mut architecture_scores,
                &mut saw_att, &mut saw_nasm, &mut saw_gnu_intel, &mut saw_gas_directive,
            );
            if report.directives.len() < MAX_RETAINED_FINDINGS {
                report.directives.push(AssemblyDirective {
                    line: line_number as u32,
                    name: lower,
                });
            } else {
                report.findings_truncated = true;
            }
            continue;
        }

        if token.is_empty() || !token.bytes().all(|byte| {
            byte.is_ascii_alphanumeric() || matches!(byte, b'_' | b'.')
        }) {
            continue;
        }

        report.instruction_count = report.instruction_count.saturating_add(1);
        classify_architecture(
            &lower, operands, &mut architecture_scores,
            &mut saw_att, &mut saw_nasm, &mut saw_gnu_intel, &mut saw_gas_directive,
        );
        let sensitive = is_sensitive_instruction(&lower, operands);
        if report.instructions.len() < MAX_RETAINED_FINDINGS {
            report.instructions.push(AssemblyInstruction {
                line: line_number as u32,
                column,
                mnemonic: lower.clone(),
                class: instruction_class(&lower),
                sensitive,
            });
        } else {
            report.findings_truncated = true;
        }
        if sensitive {
            if report.diagnostics.len() < MAX_RETAINED_FINDINGS {
                report.diagnostics.push(AssemblyDiagnostic {
                    line: line_number as u32,
                    code: "OPL-ASM-W001",
                    message: format!(
                        "instruction {lower:?} may require privileged execution context; this report does not execute or validate it"
                    ),
                });
            } else {
                report.findings_truncated = true;
            }
        }
    }

    report.architecture = architecture_from_scores(architecture_scores);
    report.dialect = dialect_from_markers(
        report.architecture, saw_att, saw_nasm, saw_gnu_intel, saw_gas_directive,
    );
    if report.architecture == AssemblyArchitecture::Mixed &&
        report.diagnostics.len() < MAX_RETAINED_FINDINGS {
        report.diagnostics.push(AssemblyDiagnostic {
            line: 1,
            code: "OPL-ASM-W002",
            message: "source contains conflicting instruction-set markers".to_owned(),
        });
    }
    Ok(report)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn detects_gnu_att_x86_64_source_and_labels() {
        let report = inspect_assembly_source(
            ".text\n.globl entry\n.type entry, @function\nentry:\n  movq $42, %rax\n  retq\n",
        ).expect("valid assembly source");
        assert_eq!(report.architecture, AssemblyArchitecture::X86_64);
        assert_eq!(report.dialect, AssemblyDialect::GnuAtt);
        assert_eq!(report.instruction_count, 2);
        assert_eq!(report.labels[0].name, "entry");
        assert!(report.instructions.iter().all(|item| item.class.is_some()));
    }

    #[test]
    fn detects_riscv_source_without_claiming_to_assemble_it() {
        let report = inspect_assembly_source(
            ".text\n.globl _start\n_start:\n  addi x1, x0, 7\n  ebreak\n",
        ).expect("valid assembly source");
        assert_eq!(report.architecture, AssemblyArchitecture::RiscV);
        assert_eq!(report.dialect, AssemblyDialect::RiscV);
        assert_eq!(report.instruction_count, 2);
    }

    #[test]
    fn detects_aarch64_markers_and_privileged_instructions() {
        let report = inspect_assembly_source(
            "entry:\n  adrp x0, table\n  ldp x1, x2, [x0]\n  msr daifset, #2\n  ret\n",
        ).expect("valid assembly source");
        assert_eq!(report.architecture, AssemblyArchitecture::Aarch64);
        assert!(report.instructions.iter().any(|item| item.mnemonic == "msr" && item.sensitive));
        assert!(report.diagnostics.iter().any(|item| item.code == "OPL-ASM-W001"));
    }

    #[test]
    fn flags_x86_privileged_instructions_as_static_findings() {
        let report = inspect_assembly_source("cli\nhlt\n").expect("valid assembly source");
        assert_eq!(report.architecture, AssemblyArchitecture::X86);
        assert_eq!(report.instructions.iter().filter(|item| item.sensitive).count(), 2);
        assert_eq!(report.instruction_count, 2);
    }

    #[test]
    fn ignores_comment_text_and_preserves_arm_immediates() {
        let report = inspect_assembly_source(
            "start: mov r0, #1 @ comment\n  bx lr\n  # comment only\n",
        ).expect("valid assembly source");
        assert_eq!(report.architecture, AssemblyArchitecture::Arm32);
        assert_eq!(report.instruction_count, 2);
    }

    #[test]
    fn reports_duplicate_labels_without_executing_source() {
        let report = inspect_assembly_source("entry:\nentry:\n").expect("valid source");
        assert!(report.labels.iter().any(|item| item.duplicate));
        assert!(report.diagnostics.iter().any(|item| item.code == "OPL-ASM-E001"));
    }

    #[test]
    fn rejects_source_and_line_limits() {
        assert_eq!(
            inspect_assembly_source(&" ".repeat(MAX_ASSEMBLY_SOURCE_BYTES + 1)),
            Err(AssemblyInspectionError::SourceTooLarge),
        );
        let long_line = "x".repeat(MAX_ASSEMBLY_LINE_BYTES + 1);
        assert!(matches!(
            inspect_assembly_source(&long_line),
            Err(AssemblyInspectionError::LineTooLong { line: 1, .. }),
        ));
    }

    #[test]
    fn rejects_embedded_nul_and_excessive_lines() {
        assert_eq!(
            inspect_assembly_source("nop\0ret"),
            Err(AssemblyInspectionError::EmbeddedNul),
        );
        let too_many_lines = "nop\n".repeat(MAX_ASSEMBLY_LINES + 1);
        assert_eq!(
            inspect_assembly_source(&too_many_lines),
            Err(AssemblyInspectionError::TooManyLines),
        );
    }
}
)) &&
                (candidate.as_bytes()[0].is_ascii_alphabetic() ||
                    candidate.starts_with('_') || candidate.starts_with('.') ||
                    candidate.starts_with('
                let duplicate = !defined_labels.insert(candidate.to_owned());
                if report.labels.len() < MAX_RETAINED_FINDINGS {
                    report.labels.push(AssemblyLabel {
                        line: line_number as u32,
                        name: candidate.to_owned(),
                        duplicate,
                    });
                } else {
                    report.findings_truncated = true;
                }
                if duplicate && report.diagnostics.len() < MAX_RETAINED_FINDINGS {
                    report.diagnostics.push(AssemblyDiagnostic {
                        line: line_number as u32,
                        code: "OPL-ASM-E001",
                        message: format!("label {candidate:?} is defined more than once"),
                    });
                }
                let consumed = colon + 1;
                statement = statement[consumed..].trim_start();
                if statement.is_empty() {
                    continue;
                }
            }
        }

        let first_end = statement.find(char::is_whitespace).unwrap_or(statement.len());
        let token = &statement[..first_end];
        let operands = statement[first_end..].trim();
        let lower = token.to_ascii_lowercase();
        let column = (leading_bytes + (visible.len() - statement.len())) as u32 + 1;

        if lower.starts_with('.') || matches!(
            lower.as_str(),
            "section" | "segment" | "bits" | "org" | "align" | "db" | "dw" |
            "dd" | "dq" | "dt" | "resb" | "resw" | "resd" | "resq" | "times" | "equ"
        ) {
            report.directive_count = report.directive_count.saturating_add(1);
            classify_architecture(
                &lower, operands, &mut architecture_scores,
                &mut saw_att, &mut saw_nasm, &mut saw_gnu_intel, &mut saw_gas_directive,
            );
            if report.directives.len() < MAX_RETAINED_FINDINGS {
                report.directives.push(AssemblyDirective {
                    line: line_number as u32,
                    name: lower,
                });
            } else {
                report.findings_truncated = true;
            }
            continue;
        }

        if token.is_empty() || !token.bytes().all(|byte| {
            byte.is_ascii_alphanumeric() || matches!(byte, b'_' | b'.')
        }) {
            continue;
        }

        report.instruction_count = report.instruction_count.saturating_add(1);
        classify_architecture(
            &lower, operands, &mut architecture_scores,
            &mut saw_att, &mut saw_nasm, &mut saw_gnu_intel, &mut saw_gas_directive,
        );
        let sensitive = is_sensitive_instruction(&lower, operands);
        if report.instructions.len() < MAX_RETAINED_FINDINGS {
            report.instructions.push(AssemblyInstruction {
                line: line_number as u32,
                column,
                mnemonic: lower.clone(),
                class: instruction_class(&lower),
                sensitive,
            });
        } else {
            report.findings_truncated = true;
        }
        if sensitive && report.diagnostics.len() < MAX_RETAINED_FINDINGS {
            report.diagnostics.push(AssemblyDiagnostic {
                line: line_number as u32,
                code: "OPL-ASM-W001",
                message: format!(
                    "instruction {lower:?} may require privileged execution context; this report does not execute or validate it"
                ),
            });
        }
    }

    report.architecture = architecture_from_scores(architecture_scores);
    report.dialect = dialect_from_markers(
        report.architecture, saw_att, saw_nasm, saw_gnu_intel, saw_gas_directive,
    );
    if report.architecture == AssemblyArchitecture::Mixed &&
        report.diagnostics.len() < MAX_RETAINED_FINDINGS {
        report.diagnostics.push(AssemblyDiagnostic {
            line: 1,
            code: "OPL-ASM-W002",
            message: "source contains conflicting instruction-set markers".to_owned(),
        });
    }
    Ok(report)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn detects_gnu_att_x86_64_source_and_labels() {
        let report = inspect_assembly_source(
            ".text\n.globl entry\n.type entry, @function\nentry:\n  movq $42, %rax\n  retq\n",
        ).expect("valid assembly source");
        assert_eq!(report.architecture, AssemblyArchitecture::X86_64);
        assert_eq!(report.dialect, AssemblyDialect::GnuAtt);
        assert_eq!(report.instruction_count, 2);
        assert_eq!(report.labels[0].name, "entry");
        assert!(report.instructions.iter().all(|item| item.class.is_some()));
    }

    #[test]
    fn detects_riscv_source_without_claiming_to_assemble_it() {
        let report = inspect_assembly_source(
            ".text\n.globl _start\n_start:\n  addi x1, x0, 7\n  ebreak\n",
        ).expect("valid assembly source");
        assert_eq!(report.architecture, AssemblyArchitecture::RiscV);
        assert_eq!(report.dialect, AssemblyDialect::RiscV);
        assert_eq!(report.instruction_count, 2);
    }

    #[test]
    fn detects_aarch64_markers_and_privileged_instructions() {
        let report = inspect_assembly_source(
            "entry:\n  adrp x0, table\n  ldp x1, x2, [x0]\n  msr daifset, #2\n  ret\n",
        ).expect("valid assembly source");
        assert_eq!(report.architecture, AssemblyArchitecture::Aarch64);
        assert!(report.instructions.iter().any(|item| item.mnemonic == "msr" && item.sensitive));
        assert!(report.diagnostics.iter().any(|item| item.code == "OPL-ASM-W001"));
    }

    #[test]
    fn flags_x86_privileged_instructions_as_static_findings() {
        let report = inspect_assembly_source("cli\nhlt\n").expect("valid assembly source");
        assert_eq!(report.architecture, AssemblyArchitecture::X86);
        assert_eq!(report.instructions.iter().filter(|item| item.sensitive).count(), 2);
        assert_eq!(report.instruction_count, 2);
    }

    #[test]
    fn ignores_comment_text_and_preserves_arm_immediates() {
        let report = inspect_assembly_source(
            "start: mov r0, #1 @ comment\n  bx lr\n  # comment only\n",
        ).expect("valid assembly source");
        assert_eq!(report.architecture, AssemblyArchitecture::Arm32);
        assert_eq!(report.instruction_count, 2);
    }

    #[test]
    fn reports_duplicate_labels_without_executing_source() {
        let report = inspect_assembly_source("entry:\nentry:\n").expect("valid source");
        assert!(report.labels.iter().any(|item| item.duplicate));
        assert!(report.diagnostics.iter().any(|item| item.code == "OPL-ASM-E001"));
    }

    #[test]
    fn rejects_source_and_line_limits() {
        assert_eq!(
            inspect_assembly_source(&" ".repeat(MAX_ASSEMBLY_SOURCE_BYTES + 1)),
            Err(AssemblyInspectionError::SourceTooLarge),
        );
        let long_line = "x".repeat(MAX_ASSEMBLY_LINE_BYTES + 1);
        assert!(matches!(
            inspect_assembly_source(&long_line),
            Err(AssemblyInspectionError::LineTooLong { line: 1, .. }),
        ));
    }

    #[test]
    fn rejects_embedded_nul_and_excessive_lines() {
        assert_eq!(
            inspect_assembly_source("nop\0ret"),
            Err(AssemblyInspectionError::EmbeddedNul),
        );
        let too_many_lines = "nop\n".repeat(MAX_ASSEMBLY_LINES + 1);
        assert_eq!(
            inspect_assembly_source(&too_many_lines),
            Err(AssemblyInspectionError::TooManyLines),
        );
    }
}
));
            if valid_label {
                let duplicate = !defined_labels.insert(candidate.to_owned());
                if report.labels.len() < MAX_RETAINED_FINDINGS {
                    report.labels.push(AssemblyLabel {
                        line: line_number as u32,
                        name: candidate.to_owned(),
                        duplicate,
                    });
                } else {
                    report.findings_truncated = true;
                }
                if duplicate && report.diagnostics.len() < MAX_RETAINED_FINDINGS {
                    report.diagnostics.push(AssemblyDiagnostic {
                        line: line_number as u32,
                        code: "OPL-ASM-E001",
                        message: format!("label {candidate:?} is defined more than once"),
                    });
                }
                let consumed = colon + 1;
                statement = statement[consumed..].trim_start();
                if statement.is_empty() {
                    continue;
                }
            }
        }

        let first_end = statement.find(char::is_whitespace).unwrap_or(statement.len());
        let token = &statement[..first_end];
        let operands = statement[first_end..].trim();
        let lower = token.to_ascii_lowercase();
        let column = (leading_bytes + (visible.len() - statement.len())) as u32 + 1;

        if lower.starts_with('.') || matches!(
            lower.as_str(),
            "section" | "segment" | "bits" | "org" | "align" | "db" | "dw" |
            "dd" | "dq" | "dt" | "resb" | "resw" | "resd" | "resq" | "times" | "equ"
        ) {
            report.directive_count = report.directive_count.saturating_add(1);
            classify_architecture(
                &lower, operands, &mut architecture_scores,
                &mut saw_att, &mut saw_nasm, &mut saw_gnu_intel, &mut saw_gas_directive,
            );
            if report.directives.len() < MAX_RETAINED_FINDINGS {
                report.directives.push(AssemblyDirective {
                    line: line_number as u32,
                    name: lower,
                });
            } else {
                report.findings_truncated = true;
            }
            continue;
        }

        if token.is_empty() || !token.bytes().all(|byte| {
            byte.is_ascii_alphanumeric() || matches!(byte, b'_' | b'.')
        }) {
            continue;
        }

        report.instruction_count = report.instruction_count.saturating_add(1);
        classify_architecture(
            &lower, operands, &mut architecture_scores,
            &mut saw_att, &mut saw_nasm, &mut saw_gnu_intel, &mut saw_gas_directive,
        );
        let sensitive = is_sensitive_instruction(&lower, operands);
        if report.instructions.len() < MAX_RETAINED_FINDINGS {
            report.instructions.push(AssemblyInstruction {
                line: line_number as u32,
                column,
                mnemonic: lower.clone(),
                class: instruction_class(&lower),
                sensitive,
            });
        } else {
            report.findings_truncated = true;
        }
        if sensitive && report.diagnostics.len() < MAX_RETAINED_FINDINGS {
            report.diagnostics.push(AssemblyDiagnostic {
                line: line_number as u32,
                code: "OPL-ASM-W001",
                message: format!(
                    "instruction {lower:?} may require privileged execution context; this report does not execute or validate it"
                ),
            });
        }
    }

    report.architecture = architecture_from_scores(architecture_scores);
    report.dialect = dialect_from_markers(
        report.architecture, saw_att, saw_nasm, saw_gnu_intel, saw_gas_directive,
    );
    if report.architecture == AssemblyArchitecture::Mixed &&
        report.diagnostics.len() < MAX_RETAINED_FINDINGS {
        report.diagnostics.push(AssemblyDiagnostic {
            line: 1,
            code: "OPL-ASM-W002",
            message: "source contains conflicting instruction-set markers".to_owned(),
        });
    }
    Ok(report)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn detects_gnu_att_x86_64_source_and_labels() {
        let report = inspect_assembly_source(
            ".text\n.globl entry\n.type entry, @function\nentry:\n  movq $42, %rax\n  retq\n",
        ).expect("valid assembly source");
        assert_eq!(report.architecture, AssemblyArchitecture::X86_64);
        assert_eq!(report.dialect, AssemblyDialect::GnuAtt);
        assert_eq!(report.instruction_count, 2);
        assert_eq!(report.labels[0].name, "entry");
        assert!(report.instructions.iter().all(|item| item.class.is_some()));
    }

    #[test]
    fn detects_riscv_source_without_claiming_to_assemble_it() {
        let report = inspect_assembly_source(
            ".text\n.globl _start\n_start:\n  addi x1, x0, 7\n  ebreak\n",
        ).expect("valid assembly source");
        assert_eq!(report.architecture, AssemblyArchitecture::RiscV);
        assert_eq!(report.dialect, AssemblyDialect::RiscV);
        assert_eq!(report.instruction_count, 2);
    }

    #[test]
    fn detects_aarch64_markers_and_privileged_instructions() {
        let report = inspect_assembly_source(
            "entry:\n  adrp x0, table\n  ldp x1, x2, [x0]\n  msr daifset, #2\n  ret\n",
        ).expect("valid assembly source");
        assert_eq!(report.architecture, AssemblyArchitecture::Aarch64);
        assert!(report.instructions.iter().any(|item| item.mnemonic == "msr" && item.sensitive));
        assert!(report.diagnostics.iter().any(|item| item.code == "OPL-ASM-W001"));
    }

    #[test]
    fn flags_x86_privileged_instructions_as_static_findings() {
        let report = inspect_assembly_source("cli\nhlt\n").expect("valid assembly source");
        assert_eq!(report.architecture, AssemblyArchitecture::X86);
        assert_eq!(report.instructions.iter().filter(|item| item.sensitive).count(), 2);
        assert_eq!(report.instruction_count, 2);
    }

    #[test]
    fn ignores_comment_text_and_preserves_arm_immediates() {
        let report = inspect_assembly_source(
            "start: mov r0, #1 @ comment\n  bx lr\n  # comment only\n",
        ).expect("valid assembly source");
        assert_eq!(report.architecture, AssemblyArchitecture::Arm32);
        assert_eq!(report.instruction_count, 2);
    }

    #[test]
    fn reports_duplicate_labels_without_executing_source() {
        let report = inspect_assembly_source("entry:\nentry:\n").expect("valid source");
        assert!(report.labels.iter().any(|item| item.duplicate));
        assert!(report.diagnostics.iter().any(|item| item.code == "OPL-ASM-E001"));
    }

    #[test]
    fn rejects_source_and_line_limits() {
        assert_eq!(
            inspect_assembly_source(&" ".repeat(MAX_ASSEMBLY_SOURCE_BYTES + 1)),
            Err(AssemblyInspectionError::SourceTooLarge),
        );
        let long_line = "x".repeat(MAX_ASSEMBLY_LINE_BYTES + 1);
        assert!(matches!(
            inspect_assembly_source(&long_line),
            Err(AssemblyInspectionError::LineTooLong { line: 1, .. }),
        ));
    }

    #[test]
    fn rejects_embedded_nul_and_excessive_lines() {
        assert_eq!(
            inspect_assembly_source("nop\0ret"),
            Err(AssemblyInspectionError::EmbeddedNul),
        );
        let too_many_lines = "nop\n".repeat(MAX_ASSEMBLY_LINES + 1);
        assert_eq!(
            inspect_assembly_source(&too_many_lines),
            Err(AssemblyInspectionError::TooManyLines),
        );
    }
}
