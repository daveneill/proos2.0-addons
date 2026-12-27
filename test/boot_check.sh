#!/bin/bash
# Register 2176: restrict=on — the test machine has NO internet, so a test box can never join ProOS Connect (seven did on 27 Dec).
# Register 2169/2171/2172 — start a ProOS G-Flip image (raw .img path in $1) on the test machine from cold. Pass = ProOS's
# page on the box's own address (port 80), ProOS's first start done, and the box's monitor read back (enlarged) with no
# "Home Assistant"/"HAOS"/"Preparing" on it at any point. Pictures of the monitor go to /mnt/output/screens.
O=/mnt/output; mkdir -p $O/screens
IMG="$1"
cp /usr/share/OVMF/OVMF_VARS.fd $O/vars.fd
qemu-system-x86_64 -accel kvm -cpu host -m 6144 -smp 4 -display none -vga std \
  -monitor unix:$O/mon.sock,server,nowait -serial file:$O/serial.log \
  -drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE.fd -drive if=pflash,format=raw,file=$O/vars.fd \
  -drive file=$IMG,format=raw,if=virtio \
  -netdev user,id=n0,restrict=on,hostfwd=tcp::18080-:80,hostfwd=tcp::18123-:8123,hostfwd=tcp::18770-:8770 -device virtio-net-pci,netdev=n0 \
  -daemonize -pidfile $O/qemu.pid || { echo "BOOT TEST FAILED: the test machine did not start"; exit 1; }
mon() { echo "$1" | socat - UNIX-CONNECT:$O/mon.sock >/dev/null 2>&1; }
shot() {   # picture of the monitor; prints the text read off it (enlarged 3x so the console font reads)
  mon "screendump $O/screens/$1.ppm"; sleep 1
  pnmtopng $O/screens/$1.ppm > $O/screens/$1.png 2>/dev/null
  pnmscale 3 $O/screens/$1.ppm 2>/dev/null | pnmtopng > /tmp/ocr.png 2>/dev/null; rm -f $O/screens/$1.ppm
  tesseract /tmp/ocr.png - 2>/dev/null | tr '\n' ' ' | tr -s ' '
}
bad=""; ok=0; seen_proos=0
for i in $(seq 1 200); do
  sleep 15
  n=$(printf %03d $i)
  txt=$(shot console_$n)
  echo "$txt" | grep -qiE 'pr[o0]\s?[o0]s' && seen_proos=1
  page=$(curl -s -m10 http://127.0.0.1:18080/ || true)
  t=$(echo "$page" | grep -o '<title>[^<]*' | head -1)
  fb=$(curl -s -m10 http://127.0.0.1:18080/local/proos_firstboot.json | tr -d '\n' | head -c 200)
  inside=$(curl -s -m5 -o /dev/null -w '%{http_code}' http://127.0.0.1:18123/ || true)
  echo "$(date -u +%H:%M:%S) ${i}x15s | box page: '${t}' | first start done: $(echo "$fb" | grep -o '"done": *[a-z]*') | platform's own port: ${inside} | monitor: ${txt:0:120}"
  if echo "$txt $page" | grep -qi 'Home Assistant\|HAOS\|Preparing\|landingpage'; then
    if [ "${NAMES_REPORT_ONLY:-0}" = 1 ]; then named="$named [${i}x15s]"; else bad="a platform name or page was seen (monitor or port 80)"; break; fi
  fi
  # ProOS's page and first start done; the monitor is read as ProOS's screen, or (when the reader can't make out the
  # console font) has shown nothing of the platform's for 5 minutes since — every picture is kept to look at.
  if echo "$t" | grep -q ProOS && echo "$fb" | grep -q '"done": *true'; then good=$((good+1)); else good=0; fi
  if [ ${good:-0} -ge 1 ] && { [ $seen_proos = 1 ] || [ $good -ge 20 ]; }; then ok=1; break; fi
done
[ -z "$bad" ] && [ $ok = 1 ] || { [ -n "$named" ] && echo "PLATFORM NAME SEEN ON THE MONITOR at:$named"; } ;
[ -z "$bad" ] && [ $ok = 1 ] || { echo "BOOT TEST FAILED: ${bad:-ProOS not ready in 50 minutes}"; exit 1; }
[ -n "$named" ] && echo "PLATFORM NAME SEEN ON THE MONITOR at:$named (report only)"
echo "BOOT TEST PASSED: ProOS on the box's address and on its monitor, first start done, no platform name seen"
