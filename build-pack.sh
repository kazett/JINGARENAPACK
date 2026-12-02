#!/usr/bin/env bash
# Rakit resource pack dari aset flat di root repo (sama kayak workflow GitHub).
# Output: JINGARENA-Pack.zip + SHA1 di stdout (buat config resource-pack.sha1).
set -euo pipefail
OUT=JINGARENA-Pack.zip
rm -rf pack-build "$OUT"

FONT=pack-build/assets/jingarena/textures/font
SPR=pack-build/assets/minecraft/textures/gui/sprites
mkdir -p pack-build/assets/jingarena/font "$FONT" "$SPR/boss_bar" "$SPR/widget" pack-build/assets/minecraft/shaders/core

cp pack.mcmeta pack-build/pack.mcmeta
# Shader wajib: HUD otomatis nempel kanan/atas di semua resolusi (plugin mengandalkan ini)
cp rendertype_text.vsh pack-build/assets/minecraft/shaders/core/rendertype_text.vsh
cp hud.json hud_low.json hud_top.json hud_mid.json hud_bottom.json hud_team.json panel.json \
   hud_info_logo.json hud_info_a.json hud_info_b.json hud_info_plate.json \
   hud_info_p0.json hud_info_p1.json hud_info_p2.json hud_info_p3.json hud_info_p4.json \
   hud_info_p5.json pack-build/assets/jingarena/font/

for f in hud_panel hud_frame hud_skull hud_item hud_alive hud_logo hud_border \
         hud_banner hud_banner_round hud_banner_draw hud_winframe hud_icons hud_bar \
         hud_count hud_tpwarn hud_banner_go hud_banner_swap hud_banner_elim hud_banner_ready \
         hud_br hud_arrows hud_bottom hud_lava hud_panel_br \
         hud_team_l hud_team_m hud_team_r hud_team_icon \
         hud_info_logo hud_info_cal hud_info_clock hud_info_users hud_info_ok hud_info_dead; do
  cp "${f}.png" "$FONT/${f}.png"
done
# Panel dialog: tiap glyph WAJIB <= 256x256 px (kalau lebih jadi kotak)
cp panel_banner_*_[0-2].png "$FONT/"

# Bossbar WHITE transparan biar HUD font keliatan bersih
cp bar_clear.png "$SPR/boss_bar/white_background.png"
cp bar_clear.png "$SPR/boss_bar/white_progress.png"

# Widget dialog /panel
cp ui_button.png     "$SPR/widget/button.png"
cp ui_button_hl.png  "$SPR/widget/button_highlighted.png"
cp ui_button_off.png "$SPR/widget/button_disabled.png"
cp ui_field.png      "$SPR/widget/text_field.png"
cp ui_field_hl.png   "$SPR/widget/text_field_highlighted.png"
cp ui_check.png        "$SPR/widget/checkbox.png"
cp ui_check_hl.png     "$SPR/widget/checkbox_highlighted.png"
cp ui_check_on.png     "$SPR/widget/checkbox_selected.png"
cp ui_check_on_hl.png  "$SPR/widget/checkbox_selected_highlighted.png"
NINE='{"gui":{"scaling":{"type":"nine_slice","width":200,"height":20,"border":3}}}'
for n in button button_highlighted button_disabled; do echo "$NINE" > "$SPR/widget/$n.png.mcmeta"; done
FLD='{"gui":{"scaling":{"type":"nine_slice","width":200,"height":20,"border":2}}}'
for n in text_field text_field_highlighted; do echo "$FLD" > "$SPR/widget/$n.png.mcmeta"; done

python3 check_fonts.py

(cd pack-build && zip -qr9X "../$OUT" .)
echo "=== Resource pack siap ==="
sha1sum "$OUT"
echo "Isi SHA1 ke config.yml plugin (resource-pack.sha1)"
echo "URL (setelah release GitHub):"
echo "  https://github.com/<user>/<repo-pack>/releases/download/latest-build/JINGARENA-Pack.zip"
