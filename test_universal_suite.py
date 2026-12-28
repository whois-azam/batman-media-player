import os
import re
import shutil
import sys
import zipfile


def log_test(name, passed, details=""):
    status = "[PASS]" if passed else "[FAIL]"
    print(f"{status} {name}")
    if details:
        print(f"       {details}")
    return bool(passed)


def read_text(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def run():
    all_passed = True
    base_dir = os.path.dirname(os.path.abspath(__file__))
    app_dir = os.path.join(base_dir, "BatmanApp")
    main_res = os.path.join(app_dir, "app", "src", "main", "res")
    main_java = os.path.join(app_dir, "app", "src", "main", "java", "com", "batman", "player")
    manifest_path = os.path.join(app_dir, "app", "src", "main", "AndroidManifest.xml")

    print("=" * 65)
    print("BATMAN MEDIA PLAYER v1.1 - VERIFICATION TEST SUITE")
    print("=" * 65 + "\n")

    # TEST 1: Release Artifacts Existence & Sizes
    artifacts = [
        "Batman-v1.1-universal.apk",
        "Batman-v1.1-arm32.apk",
        "Batman-v1.1-arm64.apk",
        "Batman.apk",
        "Batman-v1.1.aab",
    ]
    for art in artifacts:
        p = os.path.join(base_dir, art)
        if not os.path.exists(p):
            p = os.path.join(app_dir, art)
        exists = os.path.exists(p)
        size = os.path.getsize(p) if exists else 0
        passed = exists and size > 200000
        all_passed &= log_test(f"Artifact {art}", passed, f"Size: {size:,} bytes")

    # TEST 2: APK Signatures via apksigner
    sdk_root = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    if not sdk_root or not os.path.exists(sdk_root):
        candidates = [
            "/usr/local/lib/android/sdk",
            os.path.join(os.environ.get("USERPROFILE", ""), "AppData", "Local", "Android", "Sdk"),
            os.path.expanduser("~/Android/Sdk"),
        ]
        for c in candidates:
            if c and os.path.exists(c):
                sdk_root = c
                break

    build_tools_dir = os.path.join(sdk_root, "build-tools") if sdk_root else ""
    build_tools = os.path.join(build_tools_dir, "34.0.0") if build_tools_dir else ""
    if not os.path.exists(build_tools) and os.path.exists(build_tools_dir):
        versions = os.listdir(build_tools_dir)
        if versions:
            versions.sort(reverse=True)
            build_tools = os.path.join(build_tools_dir, versions[0])
    apksigner_jar = os.path.join(build_tools, "lib", "apksigner.jar")

    java_home = os.environ.get("JAVA_HOME")
    is_win = os.name == "nt"
    exe_ext = ".exe" if is_win else ""
    if not java_home or not os.path.exists(java_home):
        java_home = "C:\\Program Files\\Java\\jdk-21" if is_win else ""

    java_exe = (
        os.path.join(java_home, "bin", f"java{exe_ext}")
        if java_home and os.path.exists(os.path.join(java_home, "bin", f"java{exe_ext}"))
        else (shutil.which(f"java{exe_ext}") or "java")
    )

    for apk_name in ["Batman-v1.1-universal.apk", "Batman-v1.1-arm32.apk", "Batman-v1.1-arm64.apk"]:
        apk_p = os.path.join(base_dir, apk_name)
        if not os.path.exists(apk_p):
            apk_p = os.path.join(app_dir, apk_name)
        res = os.popen if False else None
        import subprocess
        proc = subprocess.run([java_exe, "-jar", apksigner_jar, "verify", apk_p], capture_output=True, text=True)
        passed = (proc.returncode == 0) and ("DOES NOT VERIFY" not in proc.stderr)
        all_passed &= log_test(f"Signature Verification: {apk_name}", passed, "Cryptographic signature verified")

    # TEST 3: Manifest Cross-Device Compliance & Version 1.1
    manifest_text = read_text(manifest_path)
    leanback_opt = (
        'android.software.leanback" android:required="false"' in manifest_text
        or 'android:name="android.software.leanback"\n        android:required="false"' in manifest_text
    )
    touch_opt = (
        'android.hardware.touchscreen" android:required="false"' in manifest_text
        or 'android:name="android.hardware.touchscreen"\n        android:required="false"' in manifest_text
    )
    unspecified_orient = 'android:screenOrientation="unspecified"' in manifest_text
    has_launcher = "android.intent.category.LAUNCHER" in manifest_text
    has_leanback = "android.intent.category.LEANBACK_LAUNCHER" in manifest_text
    package_player = 'package="com.batman.player"' in manifest_text
    has_onboarding = ".onboarding.OnboardingActivity" in manifest_text
    has_v11 = 'android:versionName="1.1"' in manifest_text and 'android:versionCode="2"' in manifest_text

    all_passed &= log_test("Manifest Package: com.batman.player", package_player)
    all_passed &= log_test("Manifest Version 1.1 (code 2)", has_v11)
    all_passed &= log_test("Manifest Leanback Optional (Phones Supported)", leanback_opt)
    all_passed &= log_test("Manifest Touchscreen Optional (TVs Supported)", touch_opt)
    all_passed &= log_test("Manifest Orientation Unspecified (Rotation & Foldables Supported)", unspecified_orient)
    all_passed &= log_test("Manifest Dual Launchers (Handheld + TV Leanback)", has_launcher and has_leanback)
    all_passed &= log_test("Manifest Onboarding Activity Declared", has_onboarding)

    # TEST 4: APK Internal Assets & Chunks
    universal_apk = os.path.join(base_dir, "Batman-v1.1-universal.apk")
    if not os.path.exists(universal_apk):
        universal_apk = os.path.join(app_dir, "Batman-v1.1-universal.apk")
    with zipfile.ZipFile(universal_apk, "r") as z:
        namelist = z.namelist()
        has_dex = "classes.dex" in namelist
        chunk_files = [n for n in namelist if n.startswith("assets/chunks/") and n.endswith(".js")]
        has_compat_chunks = len(chunk_files) >= 15

        all_passed &= log_test("APK classes.dex present", has_dex)
        all_passed &= log_test("APK Next.js Chrome 66 Chunks embedded", has_compat_chunks, f"Found {len(chunk_files)} chunks")

        bad_syntax_count = 0
        for cf in chunk_files:
            content = z.read(cf).decode("utf-8", errors="ignore")
            has_optional_chaining = "?." in content
            has_nullish_coalescing = bool(re.search(r'[\w$)]\s*\?\?\s*[\w$(]', content))
            if has_optional_chaining or has_nullish_coalescing:
                bad_syntax_count += 1
        all_passed &= log_test("APK Assets Syntax Compatibility (Zero ES2020 ?. and ??)", bad_syntax_count == 0, f"Violations: {bad_syntax_count}")

    # TEST 5: Architecture Specificity
    arm32_apk = os.path.join(base_dir, "Batman-v1.1-arm32.apk")
    if not os.path.exists(arm32_apk):
        arm32_apk = os.path.join(app_dir, "Batman-v1.1-arm32.apk")
    arm64_apk = os.path.join(base_dir, "Batman-v1.1-arm64.apk")
    if not os.path.exists(arm64_apk):
        arm64_apk = os.path.join(app_dir, "Batman-v1.1-arm64.apk")
    with zipfile.ZipFile(arm32_apk, "r") as z32:
        has_arm32 = any(n.startswith("lib/armeabi-v7a/") for n in z32.namelist())
        all_passed &= log_test("ARM32 APK ABI Association", has_arm32)

    with zipfile.ZipFile(arm64_apk, "r") as z64:
        has_arm64 = any(n.startswith("lib/arm64-v8a/") for n in z64.namelist())
        all_passed &= log_test("ARM64 APK ABI Association", has_arm64)

    # TEST 6: Mobile Portrait Responsiveness & Viewport Meta Tag Checks
    settings_xml = read_text(os.path.join(main_res, "layout", "dialog_settings.xml"))
    error_xml = read_text(os.path.join(main_res, "layout", "view_error_offline.xml"))
    onboarding_xml = read_text(os.path.join(main_res, "layout", "activity_onboarding.xml"))
    settings_java = read_text(os.path.join(main_java, "dialogs", "SettingsDialog.java"))
    bookmarks_java = read_text(os.path.join(main_java, "dialogs", "BookmarksDialog.java"))
    profile_java = read_text(os.path.join(main_java, "dialogs", "ProfileDialog.java"))
    webview_java = read_text(os.path.join(main_java, "web", "BatmanWebViewClient.java"))

    settings_responsive = 'android:layout_width="860dp"' not in settings_xml and "settings_categories_scroll_h" in settings_xml
    error_responsive = 'android:layout_width="160dp"' not in error_xml and 'android:layout_weight="1"' in error_xml
    onboarding_responsive = 'android:layout_width="48dp"' in onboarding_xml and 'android:minHeight="44dp"' in onboarding_xml
    dialogs_responsive = ("widthDp >= 600f" in settings_java) and ("isNarrow" in bookmarks_java) and ("isNarrow" in profile_java)
    viewport_meta_present = "width=device-width, initial-scale=1.0" in webview_java and "overflow-x: hidden !important" in webview_java

    all_passed &= log_test("Responsive Layout: Settings Dialog adapts to mobile portrait", settings_responsive and dialogs_responsive)
    all_passed &= log_test("Responsive Layout: Error Overlay fits 360dp portrait width", error_responsive)
    all_passed &= log_test("Responsive Layout: Onboarding fits 360dp portrait width", onboarding_responsive)
    all_passed &= log_test("WebView Viewport Meta & Horizontal Overflow Guard", viewport_meta_present)

    # TEST 7: Simple Ad Blocker & EXP PLAYER Integration
    pref_content = read_text(os.path.join(main_java, "data", "BatmanPreferences.java"))
    adblock_file = os.path.join(main_java, "web", "BatmanAdBlocker.java")
    has_adblocker = os.path.exists(adblock_file) and ("isAdBlockEnabled" in pref_content) and ("SIMPLE AD BLOCKER" in settings_java)
    has_exp_default = 'PLAYER_EXP = "exp_player"' in pref_content and "isExpPlayerEnabled" in pref_content
    has_seek_pref = "seek_duration_seconds" in pref_content
    has_bridge = os.path.exists(os.path.join(main_java, "web", "BatmanVideoBridge.java"))

    all_passed &= log_test("Simple Ad Blocker Implemented & Configurable", has_adblocker)
    all_passed &= log_test("EXP PLAYER Engine Configured as Default", has_exp_default)
    all_passed &= log_test("EXP PLAYER Customizable Seek Integration", has_seek_pref)
    all_passed &= log_test("Batman Video Bridge Component Exists", has_bridge)

    # TEST 8: Signing Key Hygiene
    old_keystore = os.path.join(app_dir, "batman_release.keystore")
    gitignore_text = read_text(os.path.join(base_dir, ".gitignore"))
    build_script_text = read_text(os.path.join(app_dir, "build_apk.py"))
    no_old_ks = not os.path.exists(old_keystore)
    ignores_ks = "*.keystore" in gitignore_text and "*.jks" in gitignore_text
    no_hardcoded_pass = (
        "pass:" not in build_script_text
        and "-storepass" not in build_script_text
        and "-keypass" not in build_script_text
        and 'os.environ.get("BATMAN_STORE_PASSWORD"' in build_script_text
    )
    all_passed &= log_test("Signing Hygiene: No committed keystore or hardcoded password", no_old_ks and ignores_ks and no_hardcoded_pass)

    # TEST 9: Constraint Check (Zero em/en dashes in source and docs)
    em_dash_violations = 0
    src_dir = os.path.join(app_dir, "app", "src", "main", "java")
    for root, _, files in os.walk(src_dir):
        for f in files:
            if f.endswith(".java"):
                text = read_text(os.path.join(root, f))
                if "\u2014" in text or "\u2013" in text:
                    em_dash_violations += 1
    all_passed &= log_test("Constraint Enforcement (No em dashes in source)", em_dash_violations == 0, f"Violations: {em_dash_violations}")

    print("\n" + "=" * 65)
    if all_passed:
        print("ALL VERIFICATION SUITE TESTS PASSED (100% SUCCESS)!")
    else:
        print("TEST SUITE FAILED - Check output above for details.")
    print("=" * 65 + "\n")
    return all_passed


if __name__ == "__main__":
    success = run()
    sys.exit(0 if success else 1)
