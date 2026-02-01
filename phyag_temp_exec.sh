#!/bin/bash

echo "=== USER IDENTITY ==="
echo "Username: $(whoami)"
echo "User ID: $(id -u)"
echo "Groups: $(id -gn)"

echo -e "\n=== DEVICE INFORMATION ==="
if command -v getprop &> /dev/null; then
    MODEL=$(getprop ro.product.model)
    BRAND=$(getprop ro.product.brand)
    ANDROID_VER=$(getprop ro.build.version.release)
    echo "Device: $BRAND $MODEL"
    echo "Android Version: $ANDROID_VER"
else
    echo "Device info not available via getprop."
fi
echo "Kernel: $(uname -r)"
echo "Architecture: $(uname -m)"

echo -e "\n=== NETWORK ==="
if command -v ifconfig &> /dev/null; then
    echo "IP Address (wlan0): $(ifconfig wlan0 2>/dev/null | grep -oE 'inet (addr:)?([0-9]*\.){3}[0-9]*' | grep -oE '([0-9]*\.){3}[0-9]*' || echo 'Not connected')"
elif command -v ip &> /dev/null; then
    echo "IP Address (wlan0): $(ip addr show wlan0 2>/dev/null | grep 'inet ' | awk '{print $2}' | cut -d/ -f1 || echo 'Not connected')"
else
    echo "Network tools not found."
fi

echo -e "\n=== TERMUX ENVIRONMENT ==="
echo "Home: $HOME"
echo "Shell: $SHELL"
echo "Termux Version: $TERMUX_VERSION"
echo "Uptime: $(uptime -p)"

echo -e "\n=== STORAGE ==="
df -h /data/data/com.termux/files/home | awk 'NR==2 {print "Free Space: " $4 " / " $2}'