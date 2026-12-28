# Android build

Use PowerShell 7.4+, Python 3, Android Studio with its bundled JBR, Android SDK platform android-37.0 and Build Tools 36.0.0 on Windows. Adjust the paths at the top of build.ps1 if necessary. Run ./build.ps1 from this directory. The output is NosBazarKompakt-Android.apk.

A signing identity is generated under LocalAppData/LilacLogicLab/AndroidSigning. Keep it private and backed up. A new signing identity cannot update an existing installation signed by another key. Uninstalling clears journal entries.
