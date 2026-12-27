# What waits for M6's testing

The owner, 27 December 2026: "leave testing for milestone 6. the progress on M4 and M5. Then we will test everything together."
Each row is a test owed, where it comes from, and what it needs. Added as the work finds them; taken off when M6 files the run.

| # | Owed | From | Needs |
|---|---|---|---|
| 1 | The plugins release's evidence on a VM: a (Nina's six refused removal, timer, agenda), b (5 of 9 left: car-manual, diagnostics, feeds, videos; the removed-plugin control), c (a wrong key behind a right listing), d (a bundle update with a person's plugin), e | s-854bd641 step 2, claudia's partial record `steps/step1-vm-partial.md` | M6's base (with the sound fix of `ivx-bundle`) |
| 2 | aarch64 plugins and a listing for both machines | s-854bd641 | the build machine free |
| 3 | INF-T08, INF-T09, VAL-IT33 for the car's navigation (ivx-nav-plugin), NOT_RUN since its predecessor in ivx-hmi was removed | ivx `integration/g2.md` (ivx-image, 27 December) | a run of ivx-nav-plugin's navigation test, filed |
| 4 | INF-T13 for the car's climate (ivx-hvac-plugin), NOT_RUN since the built-in `hvac` was removed | ivx `integration/g2.md` | a run of the climate plugin against a Databroker, filed |
| 5 | M4: guest with virtual controllers and a stand-in phone; the rig with a USB adapter and the lab phone; CON-T01, T02, T04, T07; claudia's counts of Nina's phone sentences | IVX-IMP-003 v0.2 §10 | the adapter (the owner's choice), the lab phone |
| 6 | M5: the stand-in engine in a guest (3 of 3); a real phone wired on the Pi 4 (CON-T06, HMI-T13), AA-T01 to T05 | IVX-PRJ-001 §8, §10 | D1 for the real phone |
| 7 | The guest and car security tests | the owner, 26 December ("leave default test for security for M6") | M6 |
| 8 | ivx-testing (Nina in the car) green against M6's image | ivx-dev/ivx-testing | M6's image |
| 9 | The M6 base builds with meta-ivx 3ae41e0 (the phone's base: BlueZ settings, D-Bus rights, PipeWire with `webrtc-echo-cancelling`), and the WebRTC canceller is in the image; then the echo measured with the car's microphone | ivx-image, M4 step 7 (parsed and the install steps checked by hand, not built) | the M6 base |
| 10 | The finished image has the users and groups `ivx-phone` (913) and `ivx-android-auto` (914) in /etc/passwd and /etc/group (meta-ivx-emu `ivx-service-users`), and the phone's unit starts in an image without Android Auto | ivx-image, M4 step 7 (parsed, not built) | the M6 base |
| 11 | Every released plugin rebuilt and re-signed against ivx-hmi's interface 934ac22b (the catalog's `Projection`) | claudia, M5 WP04 | the M6 release batch |
| 12 | Android Auto's frames by dmabuf imported as an EGLImage in `Projection` (now copied), with the target's hardware decoder | claudia, M5 WP04 | M5 WP06 on the target |
| 13 | On the M6 image every web-card renderer (`--type=renderer`) runs in Chromium's sandbox: `Seccomp: 2` and a user namespace not the shell's; nothing sets `--no-sandbox` or `QTWEBENGINE_DISABLE_SANDBOX`. A page's renderer cannot reach /run/ivx-plugins/android-auto/frames.sock (the shell's own process and the engine's helpers can: the bridge's uid check and one view at a time are the boundary there) | ivx-image's sec_t09a.py, extended with a control; M5 WP04 | the M6 base |
| 14 | A call's route on a real Bluetooth card: audiod's Route switches the card's profile, WirePlumber connects and drops SCO; the call's SCO nodes are not muted by the unbound-stream rule; the echo canceller is on the call's path. The pair of names to see on the card itself: its profile is `audio-gateway` (audiod sets it), its two nodes have `api.bluez5.profile = headset-audio-gateway` (62-ivx-call.conf sends them to the canceller by it); both read in PipeWire 1.6.8's source. WebRTC's canceller is in the image and loaded (`ivx.call.sink`, `ivx.call.source`), and with no call neither it nor the microphone runs | revisor, M4 step 6 (ivx-hmi 16a2ce8); ivx-image, meta-ivx d08138a | the M6 base with the lab adapter |
