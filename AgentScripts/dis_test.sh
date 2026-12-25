#!/bin/bash
# Unity açılmadan EditMode testleri (önce dis_derle.py ile derlenir). Kullanım: bash AgentScripts/dis_test.sh [ad süzgeci]
N=$(ls -d Library/PackageCache/com.unity.ext.nunit@*/net472/unity-custom | head -1); E=C:/Unity/Editors/6000.6.9f1/Editor/Data/Managed/UnityEngine
MSYS2_ARG_CONV_EXCL="*" dotnet Logs/dis/kosucu/kosucu.dll Logs/dis/ApexBrake.Tests.EditMode.dll "Logs/dis;$N;$E" "$1"
