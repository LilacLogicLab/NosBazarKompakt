$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
[IO.Directory]::CreateDirectory((Join-Path $PWD 'classes'))|Out-Null
$env:JAVA_HOME='C:/Program Files/Android/Android Studio/jbr'
$sdk="$env:LOCALAPPDATA/Android/Sdk"
$bt="$sdk/build-tools/36.0.0"
$jar="$sdk/platforms/android-37.0/android.jar"
function Assert-Built {if($LASTEXITCODE){throw "Build failed $LASTEXITCODE"}}
& "$bt/aapt2.exe" compile --dir res -o resources.zip
Assert-Built
& "$bt/aapt2.exe" link -I $jar --manifest AndroidManifest.xml -A assets -o base.apk resources.zip
Assert-Built
& "$env:JAVA_HOME/bin/javac.exe" --release 11 -encoding UTF-8 -cp $jar -d classes Main.java
Assert-Built
& "$env:JAVA_HOME/bin/jar.exe" cf code.jar -C classes .
Assert-Built
& "$bt/d8.bat" --min-api 29 --lib $jar --output . code.jar
Assert-Built
python -c "import zipfile;z=zipfile.ZipFile('base.apk','a');z.write('classes.dex');z.close()"
Assert-Built
& "$bt/zipalign.exe" -f 4 base.apk aligned.apk
Assert-Built
$dir="$env:LOCALAPPDATA/LilacLogicLab/AndroidSigning"
[IO.Directory]::CreateDirectory($dir)|Out-Null
if(!(Test-Path "$dir/password.dpapi")){
 $pass=[Convert]::ToBase64String([Security.Cryptography.RandomNumberGenerator]::GetBytes(32)) | ConvertTo-SecureString -AsPlainText -Force
 $pass | ConvertFrom-SecureString | Set-Content "$dir/password.dpapi"
}
$secret=Get-Content "$dir/password.dpapi" | ConvertTo-SecureString
$env:APK_PASS=[Net.NetworkCredential]::new('',$secret).Password
try{
if(!(Test-Path "$dir/mobile.p12")){
 & "$env:JAVA_HOME/bin/keytool.exe" -genkeypair -keystore "$dir/mobile.p12" -storepass:env APK_PASS -alias mobile -keyalg RSA -keysize 3072 -validity 10000 -dname "CN=LilacLogicLab"
 Assert-Built
}
& "$bt/apksigner.bat" sign --ks "$dir/mobile.p12" --ks-pass env:APK_PASS --out NosBazarKompakt-Android.apk aligned.apk
Assert-Built
& "$bt/apksigner.bat" verify --verbose NosBazarKompakt-Android.apk
Assert-Built
}finally{Remove-Item Env:APK_PASS}
