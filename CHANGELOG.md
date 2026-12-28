# Changelog

All notable changes to the Batman Universal Media Player project will be documented in this file.

The format is based on Keep a Changelog, and this project adheres to Semantic Versioning.

## [1.1] - 2026-12-05

### Security
- Removed the exposed `BatmanApp/batman_release.keystore` file from the repository and history, updated `.gitignore` to block `*.keystore`, `*.jks`, `*.p12`, `*.pfx`, and `signing.env`, and updated `BatmanApp/build_apk.py` to load signing credentials from environment variables (`env:BATMAN_STORE_PASSWORD`, `env:BATMAN_KEY_PASSWORD`) instead of hardcoded values. Existing installs signed with the old key must uninstall once before installing newly signed builds.

### Added
- Simple mobile ad blocking (`BatmanAdBlocker.java`) with network-level filtering, cosmetic banner hiding, `window.open` suppression, a Settings toggle, and a per-session blocked counter.
- WebView viewport meta injection (`width=device-width, initial-scale=1.0`) and CSS overflow guards (`overflow-x: hidden`, `box-sizing: border-box`) for narrow phone screens.

### Fixed
- Settings dialog (`dialog_settings.xml`, `SettingsDialog.java`) no longer uses a hardcoded `860dp` width on phones; screens under `600dp` switch to a scrollable horizontal category bar above full-width options.
- Bookmarks and Profile dialogs (`BookmarksDialog.java`, `ProfileDialog.java`) size to the available screen width, compact the delete button width, wrap narrow screens in a `ScrollView`, and scale avatar grids for `360dp-430dp` portrait widths.
- Offline error overlay (`view_error_offline.xml`) uses weighted buttons instead of fixed `160dp` widths that clipped on `360dp` screens.
- Onboarding (`activity_onboarding.xml`, `OnboardingActivity.java`) scales the 6 accent dots and avatar row to fit `360dp` portrait screens without cutting off items or clipping wrapped button labels.
- `DeviceManager` falls back to bottom navigation when screen width drops below `540dp` on foldables or split-screen views.
- Native player overlay (`NativeMediaPlayerView.java`) ellipsizes long titles and tightens scrubber bar padding on narrow portrait phones.

## [1.0.0] - 2026-11-08

### Added
- Universal Cross-Device Runtime Architecture supporting Smartphones, Tablets, Android TV, Google TV, Foldables, and Chromebooks.
- Runtime Device Detection via `DeviceManager` classifying devices and applying appropriate adaptive navigation (Bottom Navigation on phones, Navigation Rail on tablets, TV Header on televisions).
- 3-step First-Launch Onboarding flow (`OnboardingActivity`):
  - Step 1: Website address entry and validation with presets for 67movies and Internet Archive.
  - Step 2: Profile creation with custom display name and 8 scalable vector superhero avatar choices.
  - Step 3: Interface personalization choosing between 7 dark palettes and 6 vibrant accents.
- Dual Media Playback Engine:
  - Chromium-backed Web Player with ad and popup redirect suppression, and local asset chunk substitution for Chrome 66 compatibility.
  - Hardware-accelerated Native Video Player (`NativeMediaPlayerView`) for direct media streams (.mp4, .mkv, .m3u8, .mpd, .webm) with custom HUD controls, scrubber, and audio focus management.
- Multi-architecture release artifacts:
  - `Batman-v1.0.0-universal.apk` for all Android architectures.
  - `Batman-v1.0.0-arm32.apk` dedicated for 32-bit ARM (armeabi-v7a) legacy TVs and phones.
  - `Batman-v1.0.0-arm64.apk` dedicated for 64-bit ARM (arm64-v8a) devices.
  - `Batman-v1.0.0.aab` universal Android App Bundle.
- Comprehensive automated verification test suite (`test_universal_suite.py`) validating signatures, manifest compliance, asset syntax compatibility, and ABI tagging.
- GitHub Actions automated CI workflow (`.github/workflows/build.yml`).
