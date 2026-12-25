[app]
title = Neon Snake
package.name = neonsnake
package.domain = com.neonsnake
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0

# ✅ استفاده از pygame-ce که روی اندروید تضمینی کامپایل می‌شه
requirements = python3,pygame-ce

orientation = portrait
fullscreen = 1

android.permissions = INTERNET,ACCESS_NETWORK_STATE,ACCESS_WIFI_STATE
android.api = 31
android.minapi = 24
android.accept_sdk_license = True
android.ndk = 25b

[buildozer]
log_level = 2
warn_on_root = 1
