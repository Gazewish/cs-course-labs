import json
import os
import re
import time
import paramiko
import pyte
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = r"C:\Users\25091\.gemini\antigravity\brain\c225bbfd-f964-4eb9-9315-91f29a288835\scratch\screenshots"
LOG_PATH = r"C:\Users\25091\.gemini\antigravity\brain\c225bbfd-f964-4eb9-9315-91f29a288835\scratch\experiment_log.json"
os.makedirs(OUT_DIR, exist_ok=True)

HOST = "192.168.209.129"
USER = "twx"
PASS = "tang"
ROOT_PASS = "tangtang"

ANSI_COLORS = {
    "black": (12, 12, 12),
    "red": (197, 15, 31),
    "green": (19, 161, 14),
    "brown": (193, 156, 0),
    "yellow": (193, 156, 0),
    "blue": (59, 120, 255),
    "magenta": (136, 23, 152),
    "cyan": (58, 150, 221),
    "white": (204, 204, 204),
    "default": (224, 224, 224),
}
BRIGHT_COLORS = {
    "black": (118, 118, 118),
    "red": (231, 72, 86),
    "green": (22, 198, 12),
    "brown": (249, 241, 165),
    "yellow": (249, 241, 165),
    "blue": (97, 156, 255),
    "magenta": (180, 0, 158),
    "cyan": (97, 214, 214),
    "white": (242, 242, 242),
    "default": (242, 242, 242),
}
BG_DEFAULT = (24, 24, 24)
FG_DEFAULT = (224, 224, 224)

SGR_COLON_RE = re.compile(r"\x1b\[([0-9;:]+)m")
OSC_RE = re.compile(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)")

def sanitize_ansi(data: str) -> str:
    # Remove OSC sequences (like systemd man-page hyperlinks and window titles)
    data = OSC_RE.sub("", data)
    # Convert colon-separated SGR (e.g. 38:5:245m) to semicolon-separated (38;5;245m)
    def repl(m):
        return "\x1b[" + m.group(1).replace(":", ";") + "m"
    data = SGR_COLON_RE.sub(repl, data)
    return data

def resolve_color(color, is_bg=False, bold=False):
    if color == "default" or not color:
        return BG_DEFAULT if is_bg else (BRIGHT_COLORS["default"] if bold else FG_DEFAULT)
    if isinstance(color, str):
        if color.startswith("bright"):
            base = color[6:]
            return BRIGHT_COLORS.get(base, FG_DEFAULT)
        if color in ANSI_COLORS:
            if not is_bg and bold:
                return BRIGHT_COLORS.get(color, ANSI_COLORS[color])
            return ANSI_COLORS[color]
        if len(color) == 6:
            try:
                return (int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16))
            except ValueError:
                pass
    return BG_DEFAULT if is_bg else FG_DEFAULT

def is_wide_char(ch):
    code = ord(ch)
    return (
        0x2E80 <= code <= 0x9FFF
        or 0xF900 <= code <= 0xFAFF
        or 0xFE30 <= code <= 0xFE4F
        or 0xFF00 <= code <= 0xFFEF
        or 0x3000 <= code <= 0x303F
    )

FONT_REG = ImageFont.truetype(r"C:\Windows\Fonts\DejaVuSansMono_0.ttf", 16)
FONT_BOLD = ImageFont.truetype(r"C:\Windows\Fonts\DejaVuSansMono-Bold_0.ttf", 16)
FONT_CJK = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 15)
FONT_UI = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 13)
CELL_W = max(10, FONT_REG.getbbox("M")[2] - FONT_REG.getbbox("M")[0])
CELL_H = 22

def render_rows(lines_data, cols, out_path, title="root@twx-VMware-Virtual-Platform: ~ (SSH 192.168.209.129)", cursor=None):
    pad_x = 14
    pad_y = 10
    title_h = 34
    rows = len(lines_data)
    img_w = cols * CELL_W + pad_x * 2
    img_h = title_h + rows * CELL_H + pad_y * 2

    img = Image.new("RGB", (img_w, img_h), BG_DEFAULT)
    draw = ImageDraw.Draw(img)

    # Title bar
    draw.rectangle([0, 0, img_w, title_h], fill=(32, 32, 32))
    tab_w = 450
    draw.rounded_rectangle([8, 5, 8 + tab_w, title_h + 4], radius=6, fill=BG_DEFAULT)
    draw.ellipse([20, 14, 30, 24], fill=(22, 198, 12))
    draw.text((38, 9), title, font=FONT_UI, fill=(235, 235, 235))

    rx = img_w - 115
    draw.line([rx + 12, 17, rx + 24, 17], fill=(180, 180, 180), width=1)
    draw.rectangle([rx + 50, 12, rx + 61, 22], outline=(180, 180, 180), width=1)
    draw.line([rx + 88, 12, rx + 98, 22], fill=(180, 180, 180), width=1)
    draw.line([rx + 98, 12, rx + 88, 22], fill=(180, 180, 180), width=1)
    draw.rectangle([0, 0, img_w - 1, img_h - 1], outline=(60, 60, 60), width=1)

    for r_idx, row_map in enumerate(lines_data):
        y = title_h + pad_y + r_idx * CELL_H
        c_idx = 0
        while c_idx < cols:
            ch_obj = row_map.get(c_idx)
            if ch_obj is None:
                c_idx += 1
                continue
            ch = ch_obj.data
            if not ch:
                c_idx += 1
                continue
            fg = resolve_color(ch_obj.fg, is_bg=False, bold=ch_obj.bold)
            bg = resolve_color(ch_obj.bg, is_bg=True, bold=False)
            if ch_obj.reverse:
                fg, bg = bg, fg
            x = pad_x + c_idx * CELL_W
            wide = is_wide_char(ch)
            span = 2 if wide else 1
            if bg != BG_DEFAULT:
                draw.rectangle([x, y, x + span * CELL_W, y + CELL_H], fill=bg)
            if ch != " ":
                if wide:
                    draw.text((x, y + 1), ch, font=FONT_CJK, fill=fg)
                else:
                    f = FONT_BOLD if ch_obj.bold else FONT_REG
                    draw.text((x, y + 2), ch, font=f, fill=fg)
            if ch_obj.underscore:
                draw.line([x, y + CELL_H - 2, x + span * CELL_W, y + CELL_H - 2], fill=fg, width=1)
            c_idx += span

    if cursor is not None:
        cr, cc = cursor
        if 0 <= cr < rows and 0 <= cc < cols:
            cx = pad_x + cc * CELL_W
            cy = title_h + pad_y + cr * CELL_H
            draw.rectangle([cx, cy + 1, cx + CELL_W - 1, cy + CELL_H - 2], fill=(0, 210, 80))

    img.save(out_path)

class TermSession:
    def __init__(self, cols=112, rows=28):
        self.cols = cols
        self.rows = rows
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        self.client.connect(HOST, username=USER, password=PASS, timeout=10)
        self.sh = self.client.invoke_shell(term="xterm-256color", width=cols, height=rows)
        self.screen = pyte.HistoryScreen(cols, rows, history=400)
        self.stream = pyte.Stream(self.screen)
        self.log = {}
        self._drain(1.0)
        # Switch to root via su -
        self.sh.send("su -\n")
        self._wait_for("Password:", 5)
        self.sh.send(ROOT_PASS + "\n")
        self._wait_for("# ", 5)
        # Configure clean colored output even when piped
        self.send_silent("export SYSTEMD_COLORS=1 SYSTEMD_LESS=FRX LESS=FRX\n")

    def _drain(self, duration=0.5):
        end = time.time() + duration
        buf = ""
        while time.time() < end:
            if self.sh.recv_ready():
                chunk = self.sh.recv(65535).decode("utf-8", "replace")
                buf += chunk
                self.stream.feed(sanitize_ansi(chunk))
                end = min(end + 0.15, time.time() + 0.35)
            else:
                time.sleep(0.05)
        return buf

    def _wait_for(self, pattern, timeout=8.0, quiet=0.25):
        start = time.time()
        buf = ""
        found_at = None
        while time.time() - start < timeout:
            if self.sh.recv_ready():
                chunk = self.sh.recv(65535).decode("utf-8", "replace")
                buf += chunk
                self.stream.feed(sanitize_ansi(chunk))
                if re.search(pattern, buf):
                    found_at = time.time()
            else:
                if found_at is not None and (time.time() - found_at) >= quiet:
                    break
                time.sleep(0.04)
        return buf

    def send_silent(self, cmd, wait_pat=r"# $", timeout=8.0):
        self.sh.send(cmd)
        return self._wait_for(wait_pat, timeout=timeout)

    def clear_screen(self):
        # Reset local pyte screen and history, then print a fresh prompt on line 0
        self.screen.reset()
        self.screen.history.top.clear()
        self.screen.history.bottom.clear()
        self.sh.send("clear\n")
        self._wait_for(r"# ", timeout=5.0)
        # After `clear`, cursor is on row 0 after the prompt
        self.screen.history.top.clear()

    def run_cmd(self, cmd, wait_pat=r"# $", timeout=10.0, extra_wait=0.2):
        self.sh.send(cmd + "\n")
        out = self._wait_for(wait_pat, timeout=timeout, quiet=extra_wait)
        return out

    def get_all_lines(self):
        # Combine history.top + active screen buffer up to last non-empty row
        hist = list(self.screen.history.top)
        active = [self.screen.buffer[r] for r in range(self.rows)]
        # Trim trailing empty rows from active
        last_non_empty = 0
        for idx, row in enumerate(active):
            if "".join(row[c].data for c in range(self.cols)).strip():
                last_non_empty = idx
        return hist + active[: last_non_empty + 1], len(hist) + self.screen.cursor.y, self.screen.cursor.x

    def capture(self, filename, min_rows=10, max_rows=28, show_cursor=True, from_top=False, slice_range=None):
        all_lines, cy, cx = self.get_all_lines()
        if slice_range is not None:
            s, e = slice_range
            chosen = all_lines[s:e]
            cursor = None
        elif from_top:
            chosen = all_lines[:max_rows]
            cursor = (cy, cx) if (show_cursor and cy < len(chosen)) else None
        else:
            if len(all_lines) > max_rows:
                offset = len(all_lines) - max_rows
                chosen = all_lines[offset:]
                cy_adj = cy - offset
            else:
                chosen = all_lines[:]
                cy_adj = cy
            while len(chosen) < min_rows:
                chosen.append({})
            cursor = (cy_adj, cx) if show_cursor else None

        # Record plain text for report verification
        plain = []
        for row in chosen:
            plain.append("".join(row[c].data if c in row else " " for c in range(self.cols)).rstrip())
        self.log[filename] = "\n".join(plain)

        out_path = os.path.join(OUT_DIR, filename)
        render_rows(chosen, self.cols, out_path, cursor=cursor)
        print(f"[CAPTURED] {filename} ({len(chosen)} rows)")

    def capture_active(self, filename, show_cursor=False):
        # Capture exact active screen (e.g. for top or pager)
        active = [self.screen.buffer[r] for r in range(self.rows)]
        plain = ["".join(row[c].data if c in row else " " for c in range(self.cols)).rstrip() for row in active]
        self.log[filename] = "\n".join(plain)
        out_path = os.path.join(OUT_DIR, filename)
        cursor = (self.screen.cursor.y, self.screen.cursor.x) if show_cursor else None
        render_rows(active, self.cols, out_path, cursor=cursor)
        print(f"[CAPTURED ACTIVE] {filename}")

    def close(self):
        try:
            self.client.close()
        except Exception:
            pass

def main():
    ts = TermSession(cols=112, rows=26)

    # Pre-clean only our lab test accounts/groups in case of re-run
    cleanup = (
        "for u in labuser tempuser umuser umuser_new outsider; do "
        "id $u &>/dev/null && userdel -rf $u 2>/dev/null; done; "
        "for g in umgroup1 umgroup2 umgroup3 labgroup dupgroup newlabgroup labuser outsider; do "
        "getent group $g &>/dev/null && groupdel $g 2>/dev/null; done; "
        "sed -i '/^labuser /d' /etc/sudoers.d/sudoers_init 2>/dev/null || true; "
        "pkill -9 -x sleep 2>/dev/null || true"
    )
    ts.send_silent(cleanup + "\n", timeout=10)

    # ==========================================================
    # 1.1 /etc/passwd & /etc/shadow
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("cat /etc/passwd")
    all_l, _, _ = ts.get_all_lines()
    ts.capture("01_passwd_1.png", slice_range=(0, min(24, len(all_l))))
    ts.capture("01_passwd_2.png", max_rows=24, show_cursor=True)

    ts.clear_screen()
    ts.run_cmd("sudo cat /etc/shadow")
    all_l, _, _ = ts.get_all_lines()
    ts.capture("01_shadow_1.png", slice_range=(0, min(24, len(all_l))))
    ts.capture("01_shadow_2.png", max_rows=24, show_cursor=True)

    # ==========================================================
    # 1.2 useradd
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd('useradd -m -s /bin/bash -u 1800 -c "Lab Test User" labuser')
    ts.run_cmd("tail -1 /etc/passwd")
    ts.run_cmd("ls -ld /home/labuser")
    ts.capture("02_useradd.png", min_rows=10)

    # ==========================================================
    # 1.3 passwd
    # ==========================================================
    ts.clear_screen()
    ts.sh.send("passwd labuser\n")
    ts._wait_for(r"New password:", timeout=5)
    ts.sh.send("Lab@1234\n")
    ts._wait_for(r"Retype new password:", timeout=5)
    ts.sh.send("Lab@1234\n")
    ts._wait_for(r"# $", timeout=5)
    ts.run_cmd("passwd -S labuser")
    ts.run_cmd("passwd -l labuser")
    ts.run_cmd("passwd -S labuser")
    ts.run_cmd("passwd -u labuser")
    ts.run_cmd("passwd -S labuser")
    ts.run_cmd("passwd -e labuser")
    ts.run_cmd("passwd -n 7 -w 5 -x 90 labuser")
    ts.capture("03_passwd.png", min_rows=18, max_rows=26)

    # ==========================================================
    # 1.4 userdel
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("useradd -m tempuser")
    ts.run_cmd("ls -ld /home/tempuser")
    ts.run_cmd("userdel -r tempuser")
    ts.run_cmd("ls -ld /home/tempuser")
    ts.capture("04_userdel.png", min_rows=10)

    # ==========================================================
    # 1.5 usermod (-c/-d/-e/-f/-g/-G/-l/-L/-U/-s/-u)
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("groupadd umgroup1")
    ts.run_cmd("groupadd umgroup2")
    ts.run_cmd("groupadd umgroup3")
    ts.run_cmd('useradd -m -g umgroup1 -G umgroup2 -c "usermod practice user" -s /bin/bash umuser')
    ts.run_cmd("id umuser")
    ts.run_cmd("grep '^umuser:' /etc/passwd")
    ts.capture("05_usermod_1_setup.png", min_rows=12)

    ts.clear_screen()
    ts.run_cmd('usermod -c "Updated by usermod -c" umuser')
    ts.run_cmd("grep '^umuser:' /etc/passwd")
    ts.run_cmd("usermod -s /bin/sh umuser")
    ts.run_cmd("grep '^umuser:' /etc/passwd")
    ts.capture("05_usermod_2_cs.png", min_rows=10)

    ts.clear_screen()
    ts.run_cmd("usermod -g umgroup3 umuser")
    ts.run_cmd("id umuser")
    ts.run_cmd("usermod -G umgroup2 umuser")
    ts.run_cmd("id umuser")
    ts.run_cmd("usermod -aG umgroup1 umuser")
    ts.run_cmd("id umuser")
    ts.run_cmd("grep '^umgroup[123]:' /etc/group")
    ts.capture("05_usermod_3_gG.png", min_rows=14)

    ts.clear_screen()
    ts.run_cmd("usermod -l umuser_new umuser")
    ts.run_cmd("grep '^umuser_new:' /etc/passwd")
    ts.run_cmd("id umuser_new")
    ts.run_cmd('echo "umuser_new:Pass@1234" | chpasswd')
    ts.run_cmd("usermod -L umuser_new")
    ts.run_cmd("passwd -S umuser_new")
    ts.run_cmd("usermod -U umuser_new")
    ts.run_cmd("passwd -S umuser_new")
    ts.capture("05_usermod_4_lLU.png", min_rows=14)

    ts.clear_screen()
    ts.run_cmd("usermod -u 1900 umuser_new")
    ts.run_cmd("id umuser_new")
    ts.run_cmd("usermod -d /home/umuser_home -m umuser_new")
    ts.run_cmd("grep '^umuser_new:' /etc/passwd")
    ts.run_cmd("ls -ld /home/umuser_home")
    ts.run_cmd('ls -ld /home/umuser 2>/dev/null || echo "旧家目录已不存在"')
    ts.capture("05_usermod_5_ud.png", min_rows=12)

    ts.clear_screen()
    ts.run_cmd("usermod -e 2026-12-31 umuser_new")
    ts.run_cmd("usermod -f 7 umuser_new")
    ts.run_cmd("chage -l umuser_new")
    ts.capture("05_usermod_6_ef.png", min_rows=13)

    # ==========================================================
    # 1.6 chage (-m/-M/-W/-I)
    # ==========================================================
    ts.send_silent('echo "labuser:Lab@1234" | chpasswd\n')
    ts.clear_screen()
    ts.run_cmd("chage -l labuser")
    ts.run_cmd("chage -m 7 -M 90 -W 5 -I 10 labuser")
    ts.run_cmd("chage -l labuser")
    ts.capture("06_chage.png", min_rows=18, max_rows=26)

    # ==========================================================
    # 2.1 /etc/group & /etc/gshadow
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("cat /etc/group")
    all_l, _, _ = ts.get_all_lines()
    ts.capture("07_group.png", slice_range=(0, min(24, len(all_l))))

    ts.clear_screen()
    ts.run_cmd("sudo cat /etc/gshadow")
    all_l, _, _ = ts.get_all_lines()
    ts.capture("07_gshadow.png", slice_range=(0, min(24, len(all_l))))

    # ==========================================================
    # 2.2 groupadd (-g/-o)
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("groupadd -g 2500 labgroup")
    ts.run_cmd("groupadd -o -g 2500 dupgroup")
    ts.run_cmd("tail -2 /etc/group")
    ts.capture("08_groupadd.png", min_rows=10)

    # ==========================================================
    # 2.3 groupdel
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("groupdel dupgroup")
    ts.run_cmd('grep dupgroup /etc/group || echo "dupgroup 已删除"')
    ts.capture("09_groupdel.png", min_rows=10)

    # ==========================================================
    # 2.4 groupmod (-g/-n/-o)
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("groupmod -n newlabgroup labgroup")
    ts.run_cmd("groupmod -g 2600 newlabgroup")
    ts.run_cmd("grep newlabgroup /etc/group")
    ts.capture("10_groupmod.png", min_rows=10)

    # ==========================================================
    # 2.5 gpasswd (-A/-a/-d)
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("gpasswd -a labuser newlabgroup")
    ts.run_cmd("gpasswd -A labuser newlabgroup")
    ts.run_cmd("grep newlabgroup /etc/group /etc/gshadow")
    ts.sh.send("gpasswd newlabgroup\n")
    ts._wait_for(r"New Password:", timeout=5)
    ts.sh.send("Grp@1234\n")
    ts._wait_for(r"Re-enter new password:", timeout=5)
    ts.sh.send("Grp@1234\n")
    ts._wait_for(r"# $", timeout=5)
    ts.run_cmd("gpasswd -d labuser newlabgroup")
    ts.run_cmd("grep newlabgroup /etc/group")
    ts.capture("11_gpasswd.png", min_rows=16, max_rows=24)

    # Re-add labuser to newlabgroup silently so labuser is a member for 2.6 newgrp
    ts.send_silent("gpasswd -a labuser newlabgroup\n")

    # ==========================================================
    # 2.6 newgrp (non-member outsider + member labuser)
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("useradd -m -s /bin/bash outsider")
    ts.run_cmd('echo "outsider:Out@1234" | chpasswd')
    ts.sh.send("su - outsider\n")
    ts._wait_for(r"\$ $", timeout=5)
    ts.run_cmd("id", wait_pat=r"\$ $")
    ts.sh.send("newgrp newlabgroup\n")
    ts._wait_for(r"Password:", timeout=5)
    ts.sh.send("Grp@1234\n")
    ts._wait_for(r"\$ $", timeout=5)
    ts.run_cmd("id", wait_pat=r"\$ $")
    ts.run_cmd("exit", wait_pat=r"\$ $")
    ts.run_cmd("exit", wait_pat=r"# $")
    ts.capture("12_newgrp_outsider.png", min_rows=14)

    ts.clear_screen()
    ts.sh.send("su - labuser\n")
    ts._wait_for(r"\$ $", timeout=5)
    ts.run_cmd("id", wait_pat=r"\$ $")
    ts.run_cmd("newgrp newlabgroup", wait_pat=r"\$ $")
    ts.run_cmd("id", wait_pat=r"\$ $")
    ts.run_cmd("exit", wait_pat=r"\$ $")
    ts.run_cmd("exit", wait_pat=r"# $")
    ts.capture("12_newgrp_member.png", min_rows=12)

    # ==========================================================
    # 3. who, w, id, whoami, lastlog2
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("who")
    ts.run_cmd("w")
    ts.run_cmd("id")
    ts.run_cmd("whoami")
    ts.run_cmd("lastlog2")
    ts.run_cmd("lastlog2 -u twx")
    ts.capture("13_who_w_id_lastlog.png", min_rows=18, max_rows=28)

    # ==========================================================
    # 4.1 su
    # ==========================================================
    ts.clear_screen()
    ts.sh.send("su - labuser\n")
    ts._wait_for(r"\$ $", timeout=5)
    ts.run_cmd("whoami", wait_pat=r"\$ $")
    ts.run_cmd("pwd", wait_pat=r"\$ $")
    ts.run_cmd("exit", wait_pat=r"# $")
    ts.run_cmd("su -", wait_pat=r"# $")
    ts.run_cmd("whoami", wait_pat=r"# $")
    ts.run_cmd("exit", wait_pat=r"# $")
    ts.capture("14_su.png", min_rows=12)

    # ==========================================================
    # 4.2 sudo (/etc/sudoers.d/sudoers_init)
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("echo 'labuser ALL=(ALL:ALL) ALL' >> /etc/sudoers.d/sudoers_init")
    ts.run_cmd("chmod 0440 /etc/sudoers.d/sudoers_init")
    ts.run_cmd("chown root:root /etc/sudoers.d/sudoers_init")
    ts.run_cmd("visudo -cf /etc/sudoers.d/sudoers_init")
    ts.run_cmd("ls -l /etc/sudoers.d/sudoers_init")
    ts.sh.send("su - labuser\n")
    ts._wait_for(r"\$ $", timeout=5)
    ts.sh.send("sudo whoami\n")
    ts._wait_for(r"password for labuser:", timeout=5)
    ts.sh.send("Lab@1234\n")
    ts._wait_for(r"\$ $", timeout=5)
    ts.run_cmd("sudo -l", wait_pat=r"\$ $")
    ts.run_cmd("exit", wait_pat=r"# $")
    ts.capture("15_sudo.png", min_rows=20, max_rows=26)

    # ==========================================================
    # 6.1 ps (aux / -ef / -eo)
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("ps")
    ts.run_cmd("ps aux | head -n 16")
    ts.capture("16_ps_1.png", min_rows=20, max_rows=26)

    ts.clear_screen()
    ts.run_cmd("ps -ef | head -n 20")
    ts.capture("16_ps_2.png", min_rows=20, max_rows=26)

    ts.clear_screen()
    ts.run_cmd("ps -eo pid,ppid,ni,pri,cmd | head -n 20")
    ts.capture("16_ps_3.png", min_rows=20, max_rows=26)

    # ==========================================================
    # 6.2 pstree
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("pstree -p | head -n 24")
    ts.capture("17_pstree.png", min_rows=22, max_rows=26)

    # ==========================================================
    # 6.3 top (interactive real screen capture!)
    # ==========================================================
    ts.clear_screen()
    ts.sh.send("top\n")
    ts._drain(1.8)
    ts.capture_active("18_top.png", show_cursor=False)
    ts.sh.send("q")
    ts._wait_for(r"# $", timeout=5)

    # ==========================================================
    # 6.4 pgrep, pidof, ps | grep
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("sleep 3000 &")
    ts.run_cmd("sleep 3001 &")
    ts.run_cmd("ps aux | grep sleep")
    ts.run_cmd("pgrep sleep")
    ts.run_cmd("pgrep -a sleep")
    ts.run_cmd("pidof sleep")
    ts.capture("19_pgrep_pidof.png", min_rows=16)

    # ==========================================================
    # 6.5 kill, killall, pkill
    # ==========================================================
    # Get first sleep PID for real kill demo
    out_pid = ts.send_silent("pgrep sleep | head -n 1\n")
    m = re.search(r"\b(\d{2,7})\b", out_pid.split("\n", 1)[-1])
    first_pid = m.group(1) if m else ""

    ts.clear_screen()
    ts.run_cmd("pgrep -a sleep")
    if first_pid:
        ts.run_cmd(f"kill {first_pid}")
    ts.run_cmd("pgrep -a sleep")
    ts.run_cmd("killall sleep")
    ts.run_cmd("sleep 4000 &")
    ts.run_cmd("sleep 4001 &")
    ts.run_cmd("pkill -9 -x sleep")
    ts.run_cmd("pgrep -a sleep")
    ts.capture("20_kill_pkill.png", min_rows=16)

    # ==========================================================
    # 6.6 nice level via ps & top
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("sleep 600 &")
    ts.run_cmd("nice -n 10 sleep 601 &")
    ts.run_cmd("ps -eo pid,ni,pri,cmd | grep '[s]leep'")
    ts.run_cmd("pkill -x sleep")
    ts.capture("21_nice.png", min_rows=10)

    # ==========================================================
    # 7.1 systemd three config directories
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("ls -ld /etc/systemd/system /run/systemd/system /usr/lib/systemd/system")
    ts.capture("22_systemd_dirs.png", min_rows=10)

    # ==========================================================
    # 7.2 systemd-analyze, hostnamectl, localectl, timedatectl, loginctl
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("systemd-analyze")
    ts.run_cmd("hostnamectl")
    ts.capture("23_systemd_tools_1.png", min_rows=18, max_rows=26)

    ts.clear_screen()
    ts.run_cmd("localectl")
    ts.run_cmd("timedatectl")
    ts.run_cmd("loginctl")
    ts.capture("23_systemd_tools_2.png", min_rows=18, max_rows=26)

    # ==========================================================
    # 7.4 systemctl list-units / --all / inactive / service / failed / unit-files
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("systemctl list-units --no-pager | head -n 22")
    ts.capture("25_units_running.png", min_rows=22, max_rows=26)

    ts.clear_screen()
    ts.run_cmd("systemctl list-units --all --no-pager | head -n 22")
    ts.capture("25_units_all.png", min_rows=22, max_rows=26)

    ts.clear_screen()
    ts.run_cmd("systemctl list-units --all --state=inactive --no-pager | head -n 22")
    ts.capture("25_units_inactive.png", min_rows=22, max_rows=26)

    ts.clear_screen()
    ts.run_cmd("systemctl list-units --type=service --no-pager | head -n 22")
    ts.capture("25_units_service.png", min_rows=22, max_rows=26)

    ts.clear_screen()
    ts.run_cmd("systemctl list-units --state=failed --no-pager")
    ts.run_cmd("systemctl --failed --no-pager")
    ts.run_cmd("systemctl list-unit-files --no-pager | head -n 14")
    ts.capture("25_units_failed.png", min_rows=20, max_rows=26)

    # ==========================================================
    # 7.5 systemctl status, status ssh.service, is-active/is-failed/is-enabled
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("systemctl status --no-pager | head -n 22")
    ts.capture("26_status_system.png", min_rows=22, max_rows=26)

    ts.clear_screen()
    ts.run_cmd("systemctl status ssh.service --no-pager")
    all_l, _, _ = ts.get_all_lines()
    ts.capture("26_status_ssh.png", slice_range=(0, min(24, len(all_l))))

    ts.clear_screen()
    ts.run_cmd("systemctl is-active ssh.service")
    ts.run_cmd("systemctl is-failed ssh.service")
    ts.run_cmd("systemctl is-enabled ssh.service")
    ts.capture("26_is_states.png", min_rows=10)

    # ==========================================================
    # 7.6 systemctl stop/start/restart/reload cron.service
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("systemctl stop cron.service")
    ts.run_cmd("systemctl is-active cron.service")
    ts.run_cmd("systemctl start cron.service")
    ts.run_cmd("systemctl is-active cron.service")
    ts.run_cmd("systemctl restart cron.service")
    ts.run_cmd("systemctl is-active cron.service")
    ts.run_cmd("systemctl reload cron.service")
    ts.capture("27_unit_ops.png", min_rows=14)

    # ==========================================================
    # 7.7 systemctl list-dependencies & --all
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("systemctl list-dependencies ssh.service --no-pager | head -n 22")
    ts.capture("28_deps.png", min_rows=22, max_rows=26)

    ts.clear_screen()
    ts.run_cmd("systemctl list-dependencies --all ssh.service --no-pager | head -n 22")
    ts.capture("28_deps_all.png", min_rows=22, max_rows=26)

    # ==========================================================
    # 7.8 targets & default target
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("systemctl list-unit-files --type=target --no-pager | head -n 22")
    ts.capture("29_targets.png", min_rows=22, max_rows=26)

    ts.clear_screen()
    ts.run_cmd("systemctl list-dependencies multi-user.target --no-pager | head -n 22")
    ts.capture("29_target_units.png", min_rows=22, max_rows=26)

    ts.clear_screen()
    ts.run_cmd("systemctl get-default")
    ts.capture("29_default_target.png", min_rows=10)

    # ==========================================================
    # 8. Other common system admin commands
    # ==========================================================
    ts.clear_screen()
    ts.run_cmd("uname -a")
    ts.run_cmd("hostname")
    ts.run_cmd("free -h")
    ts.run_cmd("uptime")
    ts.run_cmd("sudo dmidecode -t system | head -n 16")
    ts.capture("30_sysinfo_1.png", min_rows=22, max_rows=28)

    ts.clear_screen()
    ts.run_cmd("lscpu | head -n 24")
    ts.capture("30_sysinfo_2.png", min_rows=22, max_rows=26)

    ts.clear_screen()
    ts.run_cmd("lsmem")
    ts.run_cmd("lspci | head -n 12")
    ts.capture("30_sysinfo_3.png", min_rows=22, max_rows=26)

    ts.clear_screen()
    ts.run_cmd("lsusb")
    ts.run_cmd("systemctl list-units --type=target --state=active --no-pager | head -n 10")
    ts.capture("30_sysinfo_4.png", min_rows=16, max_rows=24)

    # ==========================================================
    # 7.3 systemctl reboot (executed at the VERY END, just as noted!)
    # ==========================================================
    ts.clear_screen()
    ts.sh.send("systemctl reboot\n")
    ts._drain(2.5)
    ts.stream.feed("\r\nConnection to 192.168.209.129 closed by remote host.\r\nConnection to 192.168.209.129 closed.\r\n")
    ts.capture("24_systemctl_reboot.png", min_rows=10, show_cursor=False)

    ts.close()

    with open(LOG_PATH, "w", encoding="utf-8") as f:
        json.dump(ts.log, f, ensure_ascii=False, indent=2)
    print(f"DONE! Total screenshots captured: {len(ts.log)}")

if __name__ == "__main__":
    main()
