# panoları PNG'ye çeker: bash ciz.sh
cd "$(dirname "$0")"; python logo.py || exit 1; D=$(pwd -W)
for k in apeks frenizi disk stop dokunus viraj; do ("/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --hide-scrollbars --allow-file-access-from-files --user-data-dir="$(cygpath -m "$TMP")/apx-$k" --window-size=1600,1180 --screenshot="$D/pano/$k.png" "file:///$D/pano/$k.html" >/dev/null 2>&1; rm -rf "$TMP/apx-$k") & done; wait; ls pano/*.png
