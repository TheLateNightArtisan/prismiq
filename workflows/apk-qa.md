# Android APK QA Workflow

Load this workflow when testing an Android `.apk` package. Follow all guardrails in `SKILL.md` (defensive only, no SSL-pinning or root-detection bypass, no auth/OTP bypass, no target app modification).

## 1. Environment & Device Discovery
Check available tooling and record everything in `qa_report/discovery.md`:
- `adb version` and `adb devices -l`
- Connected device/emulator details:
  - Android version & API level (`adb shell getprop ro.build.version.release`, `ro.build.version.sdk`)
  - Screen size & density (`adb shell wm size`, `adb shell wm density`)
  - ABI (`adb shell getprop ro.product.cpu.abi`)
- Static APK tools: `apkanalyzer`, `aapt2` / `aapt`, `unzip`.

If no device or emulator is attached, **do not stop silently**: run all static manifest/resource/hygiene checks and mark live runtime cases `BLOCKED` with exact setup steps.

## 2. Static APK & Manifest Hygiene
Inspect the APK without modifying it:
- Package name, `versionName`, `versionCode`, `minSdkVersion`, `targetSdkVersion`.
- `AndroidManifest.xml` flags:
  - `android:debuggable="true"`
  - `android:allowBackup="true"`
  - `android:usesCleartextTraffic="true"`
  - Unnecessary `android:exported="true"` on activities/services/receivers/providers
  - Overly broad or unjustified permissions
- Inspect packaged assets/resources for leftover debug/test files, staging/localhost URLs, placeholder strings (`Lorem ipsum`, `TODO`, `FIXME`), and redacted secret scan (record file/key location, type, and masked prefix only).

## 3. Live Execution Checklist (Device / Emulator Required)
Install with `adb install -r "<apk>"`. Clear logs first (`adb logcat -c`) and capture throughout (`adb logcat -d > qa_report/logcat.txt`, scrubbing any PII/secrets before reporting).

1. **Load & Launch (`TC-001`–`TC-009`)**: Cold launch, warm resume, app icon/label, splash transition, no immediate crash/ANR.
2. **Pre-Login & Auth (`TC-010`–`TC-019`)**: Onboarding, login/signup validation (empty, invalid format, wrong credentials), password visibility toggle, back-button behavior. Pause-and-ask at auth/OTP/2FA/SSO/CAPTCHA walls; resume in the same report.
3. **Post-Login Core Flows (`TC-020`–`TC-039`)**: Primary tabs/navigation, profile/settings, search/filter, CRUD with `prismiq-test-<timestamp>` data (staging/test only), logout clearing session/back-stack.
4. **Mobile Edge Cases, Polarity/Validity & Stability (`TC-040`–`TC-059`)**:
   - Positive, negative, boundary, and **format-valid but semantically impossible inputs** (e.g., birth year `1`, future DOB, negative quantities).
   - **Permission denial & revoke**: Deny optional runtime permissions (camera, notifications, location, storage), re-open affected feature, and revoke via Settings (`adb shell pm revoke <pkg> <perm>`) to confirm graceful recovery.
   - **Rotation & display changes**: Switch portrait/landscape and test **font scaling** (e.g., `adb shell settings put system font_scale 1.3`, restore to `1.0` after testing). Check clipping, overlap, and keyboard obstruction.
   - **Process death**: Background the app, simulate process death (`adb shell am kill <pkg>`), relaunch from Recents, verify state restoration without crash.
   - **Deep links**: Verify valid and malformed intent/deep-link URIs (`adb shell am start -a android.intent.action.VIEW -d "<uri>"`).
   - **Offline handling**: Disable connectivity/airplane mode (where safe) and confirm clear offline messaging instead of crash or silent spinner.
5. **UI, Layout & Visual (`TC-060`–`TC-079`)**: Capture UI hierarchy (`adb shell uiautomator dump`) and visually inspect every screenshot across phone and, if available, tablet emulator dimensions.
6. **Content, Copy & Accessibility (`TC-080`–`TC-099`)**: Typos, placeholder text, raw string keys, missing `contentDescription`, tap-target sizing, contrast, TalkBack/focus label sanity.
7. **Runtime & Log Hygiene (`TC-100`–`TC-119`)**: Check `logcat` for fatal exceptions, ANRs, `StrictMode` violations, and accidentally logged tokens/PII (redact before citing).
8. **API & Data Checks (`TC-120`–`TC-139`)**: Observe only normal client traffic/behavior (no SSL-pinning bypass); verify graceful error states on failed requests, persistence after force-stop/relaunch, and read-only safety in prod.

## 4. Evidence Capture
- Screenshots: `adb exec-out screencap -p > qa_report/screenshots/<TC_ID>_<slug>.png` (visually inspect every PNG).
- UI tree dumps (as needed): `qa_report/logs/<TC_ID>_ui.xml`
- Logs: redacted `qa_report/logs/logcat.txt`
- Restore temporary device settings (such as `font_scale` and rotation lock) when done.
