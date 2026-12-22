//! The published dumps of the Electron firmware, by chip, size and SHA-1.
//!
//! The names and checksums are those of MAME's ROM sets `electron` and
//! `electront`. `emu198x-shell` finds a chip by them whatever its file is
//! called, on its own or in a set's zip.

use emu198x_shell::{DumpPart, KnownFirmware};

use crate::profiles::{BASIC_FIRMWARE_ID, Model, OS_FIRMWARE_ID};

/// IC2 of the Electron: BASIC II, then the operating system.
const OS_BASIC: DumpPart = DumpPart::whole(
    "os_basic.ic2",
    0x8000,
    "4a66c83aba07d0a8e76ed8a5545af04e11c19fdc",
);

const KNOWN: &[KnownFirmware] = &[
    KnownFirmware::new(OS_FIRMWARE_ID, &[OS_BASIC.slice(0x4000, 0x4000)]),
    KnownFirmware::new(BASIC_FIRMWARE_ID, &[OS_BASIC.slice(0, 0x4000)]),
    KnownFirmware::new(
        BASIC_FIRMWARE_ID,
        &[DumpPart::whole(
            "basic.rom",
            0x4000,
            "4a7393f3a45ea309f744441c16723e2ef447a281",
        )],
    ),
];

pub(crate) const fn known_firmware(model: Model) -> &'static [KnownFirmware] {
    match model {
        Model::Electron | Model::ElectronPlus3 => KNOWN,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_dump_is_for_an_image_its_model_takes() {
        for model in Model::ALL {
            let sources = model.firmware_sources();
            for entry in known_firmware(model) {
                assert!(
                    sources.iter().any(|source| source.id == entry.id),
                    "{model:?}: {}",
                    entry.id
                );
                assert_eq!(entry.image_size(), 0x4000, "{model:?}: {}", entry.id);
                for part in entry.parts {
                    assert!(part.offset + part.length <= part.size, "{}", part.chip);
                    assert_eq!(part.sha1.len(), 40, "{}", part.chip);
                }
            }
        }
    }
}
