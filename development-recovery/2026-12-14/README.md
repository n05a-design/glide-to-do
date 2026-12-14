# Recovery snapshot — not for merge or release

Base: `3b3cc9cb3be05b3cbab1dac09def2fea133d3ef0`.

FW01–FW06 component qualification passed; eight official upstream suites passed after the additive API-contract update. Gallery unit tests passed 5/5. Native gallery failed: narrow=1, wide=1. The original/candidate geometry comparison, official checkpoint integration, reproducible exports, D104 version and system register changes, full CI and final approval are outstanding.

Restore the patch only into a separate checkout of the exact base. This archival branch contains no changed live framework modules and is not a distributable checkpoint. The separate Chess adapter is saved on the Chess recovery branch. No merge, pin change or release.
