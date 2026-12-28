[app]
title = NEON SNAKE - ULTIMATE EDITION
package.name = neonsnakeultimate
package.domain = com.dgj738
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0

# ✅ pygame-ce (سازگارترین نسخه برای اندروید)
requirements = python3,pygame-ce

orientation = portrait
fullscreen = 1

android.permissions = INTERNET,ACCESS_NETWORK_STATE,ACCESS_WIFI_STATE
android.api = 31
android.minapi = 24
android.archs = arm64-v8a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
