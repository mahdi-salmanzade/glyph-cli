#!/system/bin/sh
# GlyphCLI v3 Magisk Module Installer
# Target: Nothing Phone (4a) Pro (A069P / FroggerPro)

SKIPUNZIP=1

ui_print "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
ui_print "  GlyphCLI v1.0.0"
ui_print "  Nothing Phone (4a) Pro LED Controller"
ui_print "  + Web Control Panel"
ui_print "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
ui_print ""

DEVICE_MODEL=$(getprop ro.product.model)
DEVICE_NAME=$(getprop ro.product.device)
ui_print "- Device: $DEVICE_MODEL ($DEVICE_NAME)"

if [ "$DEVICE_MODEL" != "A069P" ]; then
  ui_print "! WARNING: Designed for Nothing Phone (4a) Pro (A069P)"
  ui_print "! Detected: $DEVICE_MODEL"
  ui_print ""
fi

[ ! -d "/sys/class/leds/matrix-leds" ] && \
  ui_print "! WARNING: AW20144 LED matrix driver not found"

# Extract
ui_print "- Extracting module files"
mkdir -p "$MODPATH"
unzip -o "$ZIPFILE" -d "$MODPATH" >&2

rm -f "$MODPATH/customize.sh"

# Permissions
ui_print "- Setting permissions"
set_perm_recursive "$MODPATH" 0 0 0755 0644
set_perm "$MODPATH/system/bin/glyph" 0 2000 0755

ui_print ""
ui_print "- Installed: glyph CLI      → /system/bin/glyph"
ui_print "- Installed: web panel      → /system/etc/glyph-web/"
ui_print ""
ui_print "  CLI:  su -c glyph help"
ui_print "  Web:  su -c glyph server start"
ui_print "        → http://<phone-ip>:8080"
ui_print ""
ui_print "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
ui_print "  Installation complete!"
ui_print "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
