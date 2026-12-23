PDF MODULATOR - how to get the APK (same method as TaskFlow)

1. github.com > New repository > name: pdf-modulator (Private is fine).
2. Add file > Upload files. Upload ALL 10 files from this folder to the repository root, then Commit:
   index.html, pdf-lib.min.js, package.json, capacitor.config.json, native_setup.py,
   version.txt, debug.keystore, icon-192.png, icon-512.png, build.yml
3. Click build.yml > pencil (edit) icon > in the file-name box put the cursor at the very start and type
   .github/workflows/
   so it reads  .github/workflows/build.yml  > Commit changes.
4. Open the Actions tab. "Build APK" starts by itself (about 3-5 minutes).
5. Open the finished run > scroll to Artifacts > download PDF-Modulator-APK > unzip > app-debug.apk.
6. Copy app-debug.apk to the Samsung tablet and tap it. Allow "Install unknown apps" for your
   file manager/browser. If Play Protect warns, choose "Install anyway".

If the build fails: open the red step, copy the error text and send it to Claude.
