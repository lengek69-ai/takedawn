# Android CI build (Mali / PanVK)

This workflow builds the Android ARM64 application from the `android-mali-panvk`
branch. It regenerates the NTSC-U native code from a private copy of the
player's own executable; no XBE or game data is committed to this public
repository or included in the APK.

## Prepare the private XBE repository

1. Create a **private** GitHub repository named `takedawn-xbe` under
   `lengek69-ai`.
2. Upload the extracted NTSC-U `default.xbe` to the repository root. The
   filename must be exactly `default.xbe`. Do not upload it to this public
   repository, a public release, an issue, or a public file host.
3. Create a fine-grained personal access token. Restrict it to the private
   `takedawn-xbe` repository and grant **Contents: read-only**.
4. In `lengek69-ai/takedawn`, open **Settings → Secrets and variables →
   Actions → New repository secret**. Name it `XBE_REPO_TOKEN` and paste the
   token there. Do not paste the token into chat or commit it.

The workflow's default input is `lengek69-ai/takedawn-xbe`. A different
private repository can be supplied in the workflow input, provided the token
can read it.

## Run the build

1. Open **Actions → Android ARM64 (Mali / PanVK)**.
2. Select **Run workflow**, choose branch `android-mali-panvk`, and keep the
   private XBE repository/ref inputs at their defaults.
3. On success, open the run and download the `takedawn-android-arm64` artifact.
   It contains the signed development APK and its SHA-256 checksum.

The workflow checks the executable before compiling. The accepted NTSC-U
retail file is 4,308,992 bytes with SHA-256
`9f497acd82adb8edfb72cc31aeeb35010b45d32b13a3f1fc6540717ff24d13f9`.
A wrong region, modified file, or incomplete upload stops the job before
recompilation.

## Build configuration

- Toolkit: `xenophobentx/xboxrecomp`, branch `takedawn`.
- Android NDK: `30.0.16248370`; SDK platform 34; build-tools 37.0.0; JDK 21.
- The application is built with minimum Android API 33 and target API 34.
- `BO3_ANDROID_TURNIP=0`: the Adreno-only Turnip driver is not embedded.
  Mali devices import a separate PanVK package through the app's Graphics
  driver page.
- Only the NTSC-U program is generated because this build uses the user's
  NTSC-U executable. The APK does not contain the XBE or disc data.

This is a development-signed APK. It can be installed for testing, but a
future release-signed APK would not update over it without a matching signing
key.
