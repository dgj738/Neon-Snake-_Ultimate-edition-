[app]
title = Neon Snake
package.name = neonsnake
package.domain = com.neonsnake

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,wav,ogg
version = 1.0

requirements = python3,pygame

orientation = portrait
fullscreen = 1

android.permissions = INTERNET,ACCESS_NETWORK_STATE,ACCESS_WIFI_STATE

android.api = 31
android.minapi = 24
android.ndk = 25b
android.archs = arm64-v8a,armeabi-v7a

[buildozer]
log_level = 2
warn_on_root = 1
