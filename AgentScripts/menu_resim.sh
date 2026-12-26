#!/bin/bash
# Menü resimlerini yeniden çek: bash AgentScripts/menu_resim.sh garaj|harita|ada|kart   (açık Unity ile)
cd "$(dirname "$0")/.."; i() { pwsh -NoProfile -File AgentScripts/is.ps1 "$@" | cut -c1-220; }
case $1 in
 garaj) i Garaj $(awk 'BEGIN{split("sehir pist kar col orman sahil liman dag volkan otoyol kanyon sanayi metropol maden yeralti neon uzay",a);for(k in a)n[a[k]]=k}{printf "[%d,%d,%d] ",n[$1],$2,$4}' Assets/_Game/Resources/UI/Dunya/garaj.txt);;
 harita) i Harita '[3,2,1,0,1.0,true,false]' '[4,2,1,0,1.0,true,false]' '[5,2,1,0,1.0,true,false]' '[8,2,1,0,1.0,true,false]' '[9,8,1,0,1.0,true,false]' '[11,6,1,0,1.0,true,false]' '[14,2,1,0,1.0,true,false]' '[15,2,1,0,1.0,true,false]' '[17,2,1,0,1.0,true,false]' '[6,3,1,70,1.0,true,false]' '[7,6,1,70,1.0,true,false]' '[12,2,1,0,1.0,true,false]';;
 ada) i Ada '[1,2]' '[2,1]' '[3,2]' '[4,6]' '[5,2]' '[6,3]' '[7,2]' '[8,2]' '[9,8]' '[10,2]' '[11,2]' '[12,2]' '[13,6]' '[14,2]' '[15,2]' '[16,6]' '[17,2]'; python AgentScripts/ada.py sehir pist kar col orman sahil liman dag volkan otoyol kanyon sanayi metropol maden yeralti neon uzay;;
 kart) i Kart '[1,9,330]' '[2,3,850]' '[3,2,770]' '[4,2,470]' '[5,2,670]' '[6,3,840]' '[7,2,900]' '[8,5,260]' '[9,1,900]' '[10,2,890]' '[11,6,210]' '[12,2,910]' '[13,1,590]' '[14,5,160]' '[15,2,800]' '[16,1,590]' '[17,5,270]';;
esac
