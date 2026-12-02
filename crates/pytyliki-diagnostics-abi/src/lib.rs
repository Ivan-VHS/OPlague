//! OPlague's narrow, versioned Pytyliki diagnostics ABI adapter.
//!
//! Keep the stable wire types, native-call wrapper and Iron Syntax provenance
//! validator in separate modules. Root re-exports preserve the original crate API.

pub mod diagnostics;
pub mod distance;
pub mod iron_syntax;

pub use diagnostics::*;
pub use distance::*;
