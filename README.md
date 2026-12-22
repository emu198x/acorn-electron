# acorn-electron

The Acorn Electron family: the Electron board and the headless runtime.

| Crate | Registry |
|---|---|
| [`emu198x-machine-acorn-electron`](crates/emu198x-machine-acorn-electron) | [crates.io](https://crates.io/crates/emu198x-machine-acorn-electron) |
| [`emu198x-runtime-acorn-electron`](crates/emu198x-runtime-acorn-electron) | [crates.io](https://crates.io/crates/emu198x-runtime-acorn-electron) |

Part of [Emu198x](https://github.com/emu198x/emu198x), a family of
cycle-accurate retro-computing emulators. Used by the Emu198x Acorn Electron binary and the browser fleet.

The runtime recognises the ROMs in MAME's `electron` and `electront` sets by
checksum, so it finds them in the ROM directory as zips or loose files under any
name.

Each crate is versioned on its own and bumps only when it changes. Releases go
through release-plz: merging its release pull request tags the crate and
publishes it.

Licensed GPL-2.0-or-later.
