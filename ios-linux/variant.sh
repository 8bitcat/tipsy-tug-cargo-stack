# Varianten för bygget i WSL (kopierat från mobilfabriken/ios-linux, 2026-12-13). Tipsy Tug: Cargo Stack har bara en variant.
#   . ios-linux/variant.sh [tipsytug]     sätter VARIANT APPNAMN BUNDLE APPID NAMN SCHEMA
# APPNAMN = SwiftPM-produkten (körbara filen, modulen, ~/xt/<APPNAMN>, ~/xt/ut/<APPNAMN>.ipa).
# APPID = appens Apple ID i App Store Connect.
VARIANT=${1:-tipsytug}
case "$VARIANT" in
  tipsytug) APPNAMN=TipsyTug; BUNDLE=io.eightbitcat.tipsytug; APPID=6846880727; NAMN="Tipsy Tug"; SCHEMA=tipsytug ;;
  *) echo "okänd variant «$VARIANT» (tipsytug)" >&2; return 1 2>/dev/null || exit 1 ;;
esac
export VARIANT APPNAMN BUNDLE APPID NAMN SCHEMA
