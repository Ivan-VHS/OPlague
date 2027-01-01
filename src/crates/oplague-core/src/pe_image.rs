//! Read-only PE/COFF metadata inspection for Windows driver-package evidence.
//!
//! This module never maps, loads or executes a DLL. A PE DLL bit, export table,
//! or package signature field is evidence only; OPlague's platform provider and
//! managed transaction policy remain responsible for authorization.

use core::fmt;

const DOS_SIGNATURE: u16 = 0x5a4d;
const PE_SIGNATURE: u32 = 0x0000_4550;
const IMAGE_FILE_DLL: u16 = 0x2000;
const IMAGE_FILE_SYSTEM: u16 = 0x1000;
const MAX_SECTIONS: u16 = 96;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum PeMachine {
    X86,
    X86_64,
    Aarch64,
    Unknown(u16),
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum PeKind {
    Pe32,
    Pe32Plus,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum PeImageError {
    Truncated(&'static str),
    InvalidDosSignature,
    InvalidPeSignature,
    TooManySections(u16),
    UnsupportedOptionalHeader(u16),
    MachineBitnessMismatch,
    DirectoryTableTruncated,
    InvalidImageSize,
}

impl fmt::Display for PeImageError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Truncated(field) => write!(formatter, "truncated PE image while reading {field}"),
            Self::InvalidDosSignature => formatter.write_str("missing DOS MZ signature"),
            Self::InvalidPeSignature => formatter.write_str("missing PE signature"),
            Self::TooManySections(count) => write!(formatter, "PE declares {count} sections (limit {MAX_SECTIONS})"),
            Self::UnsupportedOptionalHeader(magic) => write!(formatter, "unsupported PE optional-header magic 0x{magic:04x}"),
            Self::MachineBitnessMismatch => formatter.write_str("COFF machine and optional-header bitness do not match"),
            Self::DirectoryTableTruncated => formatter.write_str("PE data-directory table exceeds the optional header"),
            Self::InvalidImageSize => formatter.write_str("PE image has zero SizeOfImage"),
        }
    }
}

impl std::error::Error for PeImageError {}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct PeImageMetadata {
    pub machine: PeMachine,
    pub kind: PeKind,
    pub is_dll: bool,
    pub is_system_image: bool,
    pub section_count: u16,
    pub size_of_image: u32,
    pub export_directory_rva: u32,
    pub export_directory_size: u32,
    pub import_directory_rva: u32,
    pub import_directory_size: u32,
}

fn checked_range(bytes: &[u8], offset: usize, length: usize, field: &'static str) -> Result<&[u8], PeImageError> {
    let end = offset.checked_add(length).ok_or(PeImageError::Truncated(field))?;
    bytes.get(offset..end).ok_or(PeImageError::Truncated(field))
}

fn read_u16(bytes: &[u8], offset: usize, field: &'static str) -> Result<u16, PeImageError> {
    let value = checked_range(bytes, offset, 2, field)?;
    Ok(u16::from_le_bytes([value[0], value[1]]))
}

fn read_u32(bytes: &[u8], offset: usize, field: &'static str) -> Result<u32, PeImageError> {
    let value = checked_range(bytes, offset, 4, field)?;
    Ok(u32::from_le_bytes([value[0], value[1], value[2], value[3]]))
}

/// Inspect a Windows PE image without executing or mapping it into memory.
pub fn inspect_pe_module(bytes: &[u8]) -> Result<PeImageMetadata, PeImageError> {
    if read_u16(bytes, 0, "DOS signature")? != DOS_SIGNATURE {
        return Err(PeImageError::InvalidDosSignature);
    }

    let pe_offset = usize::try_from(read_u32(bytes, 0x3c, "e_lfanew")?)
        .map_err(|_| PeImageError::Truncated("e_lfanew"))?;
    if read_u32(bytes, pe_offset, "PE signature")? != PE_SIGNATURE {
        return Err(PeImageError::InvalidPeSignature);
    }

    let coff = pe_offset.checked_add(4).ok_or(PeImageError::Truncated("COFF header"))?;
    let machine_raw = read_u16(bytes, coff, "COFF machine")?;
    let section_count = read_u16(bytes, coff + 2, "section count")?;
    let optional_size = usize::from(read_u16(bytes, coff + 16, "optional-header size")?);
    let characteristics = read_u16(bytes, coff + 18, "COFF characteristics")?;
    if section_count > MAX_SECTIONS {
        return Err(PeImageError::TooManySections(section_count));
    }

    let optional = coff.checked_add(20).ok_or(PeImageError::Truncated("optional header"))?;
    checked_range(bytes, optional, optional_size, "optional header")?;
    let magic = read_u16(bytes, optional, "optional-header magic")?;
    let (kind, directory_count_offset, directory_table_offset) = match magic {
        0x010b => (PeKind::Pe32, 92usize, 96usize),
        0x020b => (PeKind::Pe32Plus, 108usize, 112usize),
        other => return Err(PeImageError::UnsupportedOptionalHeader(other)),
    };

    let machine = match machine_raw {
        0x014c => PeMachine::X86,
        0x8664 => PeMachine::X86_64,
        0xaa64 => PeMachine::Aarch64,
        other => PeMachine::Unknown(other),
    };
    if matches!(machine, PeMachine::X86) && kind != PeKind::Pe32
        || matches!(machine, PeMachine::X86_64 | PeMachine::Aarch64) && kind != PeKind::Pe32Plus
    {
        return Err(PeImageError::MachineBitnessMismatch);
    }

    let minimum_size = directory_count_offset.checked_add(4).ok_or(PeImageError::DirectoryTableTruncated)?;
    if optional_size < minimum_size {
        return Err(PeImageError::Truncated("optional-header directory count"));
    }
    let size_of_image = read_u32(bytes, optional + 56, "SizeOfImage")?;
    if size_of_image == 0 {
        return Err(PeImageError::InvalidImageSize);
    }
    let directory_count = usize::try_from(read_u32(bytes, optional + directory_count_offset, "directory count")?)
        .map_err(|_| PeImageError::DirectoryTableTruncated)?;
    let available_directories = optional_size.saturating_sub(directory_table_offset) / 8;
    if directory_count > available_directories {
        return Err(PeImageError::DirectoryTableTruncated);
    }

    let read_directory = |index: usize| -> Result<(u32, u32), PeImageError> {
        if index >= directory_count {
            return Ok((0, 0));
        }
        let offset = optional
            .checked_add(directory_table_offset)
            .and_then(|base| base.checked_add(index.checked_mul(8)?))
            .ok_or(PeImageError::DirectoryTableTruncated)?;
        Ok((
            read_u32(bytes, offset, "data-directory RVA")?,
            read_u32(bytes, offset + 4, "data-directory size")?,
        ))
    };

    let (export_directory_rva, export_directory_size) = read_directory(0)?;
    let (import_directory_rva, import_directory_size) = read_directory(1)?;

    let section_table = optional.checked_add(optional_size)
        .ok_or(PeImageError::Truncated("section table"))?;
    let section_table_size = usize::from(section_count)
        .checked_mul(40)
        .ok_or(PeImageError::Truncated("section table"))?;
    checked_range(bytes, section_table, section_table_size, "section table")?;

    Ok(PeImageMetadata {
        machine,
        kind,
        is_dll: characteristics & IMAGE_FILE_DLL != 0,
        is_system_image: characteristics & IMAGE_FILE_SYSTEM != 0,
        section_count,
        size_of_image,
        export_directory_rva,
        export_directory_size,
        import_directory_rva,
        import_directory_size,
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    fn put_u16(bytes: &mut [u8], offset: usize, value: u16) {
        bytes[offset..offset + 2].copy_from_slice(&value.to_le_bytes());
    }

    fn put_u32(bytes: &mut [u8], offset: usize, value: u32) {
        bytes[offset..offset + 4].copy_from_slice(&value.to_le_bytes());
    }

    fn fixture(characteristics: u16) -> Vec<u8> {
        let mut bytes = vec![0u8; 0x400];
        put_u16(&mut bytes, 0, DOS_SIGNATURE);
        put_u32(&mut bytes, 0x3c, 0x80);
        put_u32(&mut bytes, 0x80, PE_SIGNATURE);
        put_u16(&mut bytes, 0x84, 0x8664);
        put_u16(&mut bytes, 0x86, 1);
        put_u16(&mut bytes, 0x94, 0xf0);
        put_u16(&mut bytes, 0x96, characteristics);
        put_u16(&mut bytes, 0x98, 0x020b);
        put_u32(&mut bytes, 0x98 + 56, 0x2000);
        put_u32(&mut bytes, 0x98 + 108, 16);
        let section = 0x98 + 0xf0;
        put_u32(&mut bytes, section + 8, 0x200);
        put_u32(&mut bytes, section + 12, 0x1000);
        put_u32(&mut bytes, section + 16, 0x200);
        put_u32(&mut bytes, section + 20, 0x200);
        bytes
    }

    #[test]
    fn identifies_dll_exports_and_machine_without_loading_code() {
        let mut bytes = fixture(0x2002);
        put_u32(&mut bytes, 0x98 + 112, 0x1100);
        put_u32(&mut bytes, 0x98 + 116, 0x80);
        let image = inspect_pe_module(&bytes).expect("valid PE DLL");
        assert_eq!(image.machine, PeMachine::X86_64);
        assert_eq!(image.kind, PeKind::Pe32Plus);
        assert!(image.is_dll);
        assert_eq!(image.export_directory_rva, 0x1100);
        assert_eq!(image.export_directory_size, 0x80);
    }

    #[test]
    fn distinguishes_executable_from_dll() {
        let image = inspect_pe_module(&fixture(0x0002)).expect("valid PE executable");
        assert!(!image.is_dll);
    }

    #[test]
    fn rejects_invalid_signatures_and_machine_bitness() {
        let mut bytes = fixture(0x2002);
        bytes[0] = 0;
        assert_eq!(inspect_pe_module(&bytes), Err(PeImageError::InvalidDosSignature));

        let mut bytes = fixture(0x2002);
        put_u16(&mut bytes, 0x84, 0x014c);
        assert_eq!(inspect_pe_module(&bytes), Err(PeImageError::MachineBitnessMismatch));
    }

    #[test]
    fn rejects_truncated_section_table() {
        let mut bytes = fixture(0x2002);
        bytes.truncate(0x190);
        assert!(matches!(inspect_pe_module(&bytes), Err(PeImageError::Truncated("section table"))));
    }
}
