[app]
title = Shivam Enterprise
package.name = shivamenterprise
package.domain = org.shivam
source.dir = .
source.include_exts = py,png,json
source.exclude_patterns = *.keystore,*.yml,*.md,tests/*
version = 1.0.0

requirements = python3,kivy==2.3.0,sqlite3,pyjnius,android

icon.filename = %(source.dir)s/icon.png
presplash.filename = %(source.dir)s/presplash.png
android.presplash_color = #243B6B

orientation = portrait
fullscreen = 0

# Kono permission lage na (file select hoy Android-er nijossho picker diye)
android.permissions =

android.api = 33
android.minapi = 24
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.allow_backup = True

# Version pin kora, jate build protibar ek-i rokom hoy
p4a.branch = v2024.01.21

[buildozer]
log_level = 2
warn_on_root = 1
