# -*- coding: utf-8 -*-
"""
生成《Linux 上机考试题库与实操对照手册.docx》
整理全部 15 张考试题目图片（投影仪版 10 组 + 电脑屏幕补充版 5 组），
并结合《Linux 实验上机敲代码对照手册》提供可直接照敲的 Linux 操作参考与去重速查总表。
"""

import os
import docx
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls


# ============================================================
# 1. 题库完整数据（严格核对全部 15 张原图 + 参考 PDF 实操手册）
# ============================================================

PART1_GROUPS = [
    {
        "title": "第一组",
        "commands": "history、useradd、df、grep、tar",
        "items": [
            (
                "1、新建一个普通用户，指定家目录与登录 shell。",
                "useradd",
                "useradd -d /home/u1 -m -s /bin/bash user1\nid user1 && grep \"^user1:\" /etc/passwd",
                "需 root 权限；-d 指定家目录，-m 自动创建家目录，-s 指定登录 Shell（还可用 -u 指定 UID、-g 主组、-G 附加组）。"
            ),
            (
                "2、查看磁盘分区整体空间占用情况，以人类可读单位输出。",
                "df",
                "df -h",
                "-h 按 1024 进制（GiB/MiB）人性化输出；-H 按 1000 进制（GB/MB）；-i 查看 Inode 节点占用率。"
            ),
            (
                "3、查看已经执行过的 shell 历史命令列表。",
                "history",
                "history\nhistory 10",
                "不带数字显示全部历史命令，带数字（如 10）查看最近 10 条；-c 清空内存历史，-a 追加保存，-w 覆盖写入文件。"
            ),
            (
                "4、在文本文件中搜索匹配指定字符串的行。",
                "grep",
                "grep \"root\" /etc/passwd\ngrep -ni \"error\" demo.txt",
                "在文件中搜索匹配行；常用选项：-n 显示行号，-i 忽略大小写，-v 反向排除，-r 递归搜索目录。"
            ),
            (
                "5、将多个文件打包为 tar 归档文件。",
                "tar",
                "touch f1.txt f2.txt\ntar -cvf pack.tar f1.txt f2.txt\ntar -tvf pack.tar",
                "-c 创建归档，-v 显示过程，-f 指定包名（放最后）；-t 不解包查看清单。如需同步压缩可加 -z（.gz）或 -j（.bz2）。"
            ),
        ],
    },
    {
        "title": "第二组",
        "commands": "alias、usermod、ps、du、chmod",
        "items": [
            (
                "1、修改已有用户的附属用户组信息。",
                "usermod",
                "groupadd opsgrp\nusermod -aG opsgrp user1\nid user1",
                "需 root 权限；-G 覆盖设置用户的附属组，-aG 保留原有附属组并追加新组（推荐）。用 id 命令验证生效。"
            ),
            (
                "2、给长命令设置自定义命令别名。",
                "alias",
                "alias lh='ls -lh --color=auto'\nlh\nalias",
                "注意等号 = 两侧绝对不能有空格！敲 alias 查看所有已定义别名；写入 ~/.bashrc 后执行 source ~/.bashrc 可永久生效。"
            ),
            (
                "3、统计目录及文件实际占用磁盘空间大小。",
                "du",
                "du -hs /etc\ndu -ha /etc | head -n 15",
                "-h 人性化单位；-s 仅汇总显示目录总大小；-a 列出目录下所有子目录及每个具体文件的占用大小。"
            ),
            (
                "4、使用数字方式修改文件的读写执行权限。",
                "chmod",
                "touch app.sh\nchmod 755 app.sh && ls -l app.sh",
                "r=4、w=2、x=1，三位数字依次对应属主(u)、属组(g)、其他人(o)。755 即 rwxr-xr-x，640 即 rw-r-----；目录递归加 -R。"
            ),
            (
                "5、查看系统当前进程状态快照信息。",
                "ps",
                "ps aux | head -n 10\nps -ef | head -n 10",
                "ps aux（BSD 风格）看 CPU/内存占用；ps -ef（标准风格）含父进程号 PPID；ps -eo pid,ppid,user,%cpu,comm 自定义列。"
            ),
        ],
    },
    {
        "title": "第三组",
        "commands": "!n、passwd、top、mount、find",
        "items": [
            (
                "1、交互式修改用户账户的登录密码。",
                "passwd",
                "passwd user1\npasswd -S user1",
                "盲输两次新密码（屏幕不显示星号属正常保护）。常用选项：-S 查状态，-l 锁定，-u 解锁，-e 强制下次登录改密，-d 清空密码。"
            ),
            (
                "2、执行历史记录中编号为 n 的那条历史命令。",
                "!n",
                "history 5\n!5",
                "先用 history 查看命令左侧编号，再敲 !编号 执行（实操时把 5 换成屏幕看到的真实编号）；!! 重复上条，!-2 执行倒数第 2 条。"
            ),
            (
                "3、将磁盘分区挂载到指定目录。",
                "mount",
                "mkdir -p /mnt/mydisk\nmount /dev/sdb1 /mnt/mydisk\ndf -h /mnt/mydisk",
                "需 root 权限；若无物理第二盘请用文首【零风险虚拟盘】方案中的 $PART 替代 /dev/sdb1；卸载用 umount /mnt/mydisk。"
            ),
            (
                "4、实时动态监控系统进程与资源占用。",
                "top",
                "top\ntop -d 1 -n 3",
                "进入实时界面后：大写 P 按 CPU 排序，大写 M 按内存排序，数字 1 展开多核，按小写 q 退出；-d 1 -n 3 每秒刷新共 3 次自动退出。"
            ),
            (
                "5、在目录树中递归搜索符合条件的文件。",
                "find",
                "find /etc -name \"*.conf\" 2>/dev/null | head -n 5\nfind ~ -type f",
                "-name 按名称通配搜索，-type f 查普通文件（-type d 查目录），-size +1M 查大于 1MB 文件；2>/dev/null 屏蔽权限报错。"
            ),
        ],
    },
    {
        "title": "第四组",
        "commands": ">、groupadd、kill、lsblk、ln",
        "items": [
            (
                "1、标准输出重定向，把命令输出覆盖写入指定文件。",
                ">",
                "echo \"line 1\" > out.txt\ncat out.txt",
                "> 将标准正确输出（文件描述符 1）覆盖写入目标文件（若文件已有内容会被清空覆盖）。"
            ),
            (
                "2、终止指定 PID 号的进程。",
                "kill",
                "sleep 600 &\npgrep -l sleep\nkill <PID>",
                "用后台 sleep 进程安全测试，把 <PID> 换成查到的真实进程号；若普通终止无效，使用 kill -9 <PID> 强制杀死。"
            ),
            (
                "3、创建一个新的用户组。",
                "groupadd",
                "groupadd -g 3001 team1\ngrep \"team1\" /etc/group",
                "需 root 权限；-g 指定 GID 号，配合 -o 可允许创建与已有组重复 GID 的用户组。"
            ),
            (
                "4、创建文件硬链接或者软符号链接。",
                "ln",
                "echo \"link source\" > src.txt\nln src.txt hard.link\nln -s src.txt soft.link\nls -li src.txt hard.link soft.link",
                "不带 -s 创建硬链接（共享同一 Inode，删原文件仍可读）；带 -s 创建软/符号链接（指向路径，原文件删除即失效）。"
            ),
            (
                "5、查看系统所有块设备、磁盘分区信息。",
                "lsblk",
                "lsblk\nlsblk -fp",
                "树状展示所有磁盘与分区（可看清主盘名 sda/vda/nvme0n1）；-f 显示文件系统类型与 UUID，-p 显示完整设备路径。"
            ),
        ],
    },
    {
        "title": "第五组",
        "commands": "groupdel、pstree、mkfs、bzip2、tee",
        "items": [
            (
                "1、删除一个已经存在的用户组。",
                "groupdel",
                "groupadd tmpgrp\ngroupdel tmpgrp",
                "需 root 权限；注意：若某组仍是现有用户的主组，需先删除该用户或修改其主组后才能删除该组。"
            ),
            (
                "2、对磁盘分区进行文件系统格式化。",
                "mkfs",
                "mkfs -t ext4 -F /dev/sdb1\nblkid /dev/sdb1",
                "需 root 权限！也可敲 mkfs.ext2 或 mkfs.xfs；-F 免确认覆盖。严禁对系统盘 /dev/sda 格式化，建议使用虚拟盘 $PART。"
            ),
            (
                "3、以树形结构展示进程父子关系。",
                "pstree",
                "pstree | head -n 20\npstree -pu | head -n 20",
                "-p 同时显示各进程 PID，-u 显示用户身份切换。若提示命令不存在，执行 yum/apt install -y psmisc 安装。"
            ),
            (
                "4、使用 bzip2 算法对文件进行压缩。",
                "bzip2",
                "cp /etc/services f2.txt\nbzip2 -k f2.txt && ls -lh f2.txt.bz2",
                "生成 .bz2 文件，不加 -k 会删除原文件，加 -k 保留原文件；解压用 bzip2 -d f2.txt.bz2（等价 bunzip2）。"
            ),
            (
                "5、将命令输出同时输出到屏幕和写入文件。",
                "tee",
                "ls -l | tee tee_out.txt\ndate | tee -a tee_out.txt",
                "T 型分流：既在屏幕显示又保存到文件；默认覆盖写入，加 -a 选项表示追加写入文件末尾。"
            ),
        ],
    },
    {
        "title": "第六组",
        "commands": "gpasswd、pgrep、blkid、chown、>>",
        "items": [
            (
                "1、向指定用户组添加组成员。",
                "gpasswd",
                "gpasswd -a user1 team1\ngrep \"team1\" /etc/group",
                "需 root 或组管理员权限；-a 添加成员，-d 移除成员，-A 设置组管理员；不加选项 gpasswd 组名 可设组密码。"
            ),
            (
                "2、根据进程名字查找对应的进程 PID。",
                "pgrep",
                "sleep 600 &\npgrep -l sleep",
                "按进程名模糊匹配查找 PID；-l 同时列出 PID 与进程名（对比：pidof 需输入精确程序名）。"
            ),
            (
                "3、查看块设备的 UUID 与文件系统类型信息。",
                "blkid",
                "blkid\nblkid /dev/sda1",
                "列出块设备分区的 UUID 与 TYPE 文件系统类型，在 root 身份下显示信息最完整。"
            ),
            (
                "4、修改文件所属的用户所有者。",
                "chown",
                "chown user1 app.sh\nchown user1:team1 app.sh\nls -l app.sh",
                "需 root 权限；chown 用户 文件 仅改属主；chown 用户:组 文件 同时改属主和属组；修改目录及子文件加 -R。"
            ),
            (
                "5、将命令输出追加写入目标文件，不覆盖原有内容。",
                ">>",
                "echo \"line 2\" >> out.txt\ncat out.txt",
                ">> 将标准正确输出追加到文件末尾，保留原有内容（若文件不存在会自动创建）。"
            ),
        ],
    },
    {
        "title": "第七组",
        "commands": "chage、pkill、partx、gzip、2>",
        "items": [
            (
                "1、修改用户密码有效期相关配置参数。",
                "chage",
                "chage -m 2 -M 90 -W 7 user1\nchage -l user1",
                "需 root 权限；-m 最短改密间隔天数，-M 最长有效期天数，-W 过期前警告天数，-l（小写 L）查看当前密码策略详情。"
            ),
            (
                "2、根据进程名批量结束一组进程。",
                "pkill",
                "sleep 400 & sleep 400 &\npkill sleep\npgrep -l sleep",
                "按进程名模式匹配批量终止进程（强杀加 -9）；执行后用 pgrep 验证无输出，表示测试进程已全部结束。"
            ),
            (
                "3、读取解析磁盘设备的分区表信息。",
                "partx",
                "partx -s /dev/sda",
                "需 root 权限；-s 显示指定磁盘的分区表概况（先用 lsblk 确认盘名，若为 /dev/nvme0n1 或 /dev/vda 请对应替换）。"
            ),
            (
                "4、使用 gzip 算法完成文件压缩和解压缩。",
                "gzip",
                "cp /etc/services f1.txt\ngzip f1.txt && ls -lh f1.txt.gz\ngzip -d f1.txt.gz",
                "压缩生成 .gz（默认删原文件，保留原文件加 -k）；-d 解压还原（等价 gunzip f1.txt.gz）。"
            ),
            (
                "5、将命令的错误输出重定向到指定文件。",
                "2>",
                "ls /nofile 2> err.txt\ncat err.txt",
                "2 代表标准错误输出（stderr）；2> 覆盖写入错误日志，2>> 追加错误日志，2> /dev/null 丢弃所有报错信息。"
            ),
        ],
    },
    {
        "title": "第八组",
        "commands": "newgrp、systemctl、fdisk、chgrp、unalias",
        "items": [
            (
                "1、临时切换当前登录会话的有效用户组。",
                "newgrp",
                "su - user1\nnewgrp team1\nid\nexit",
                "属于该组可直接切换；非组成员须先由 root 用 gpasswd team1 设组密码并输入密码才能切换。会启动子 Shell，exit 退出。"
            ),
            (
                "2、管理 systemd 的 unit 单元，实现服务启停。",
                "systemctl",
                "systemctl status crond.service\nsystemctl stop crond.service\nsystemctl start crond.service\nsystemctl restart crond.service",
                "需 root 权限；演练推荐用 crond（Ubuntu 换成 cron）避免断连。开机自启用 enable/disable，查列表用 list-units。"
            ),
            (
                "3、使用交互式工具对磁盘进行分区操作。",
                "fdisk",
                "fdisk $DISK\n# 交互依次输入：m → n → p → 回车 → 回车 → +100M → p → w\npartprobe $DISK && lsblk $DISK",
                "需 root 权限！严禁对系统主盘 /dev/sda 分区，请先按文首【零风险虚拟盘】创建 $DISK（或用新空盘 /dev/sdb）。"
            ),
            (
                "4、修改文件所属组。",
                "chgrp",
                "chgrp team1 app.sh && ls -l app.sh\nchgrp -R team1 data_dir",
                "单独修改文件或目录的所属组；对目录及其内部所有子文件递归修改时加 -R 选项。"
            ),
            (
                "5、取消已经定义好的一条命令别名。",
                "unalias",
                "alias myls='ls -a'\nunalias myls",
                "unalias 别名 取消指定的一条别名（注意：unalias -a 会清空当前会话全部别名，慎用）。"
            ),
        ],
    },
    {
        "title": "第九组",
        "commands": "id、hostnamectl、cat、userdel、free",
        "items": [
            (
                "1、查看当前用户的 UID、GID 以及所属全部组信息。",
                "id",
                "id\nid user1",
                "不加参数查看当前登录用户；后接用户名（如 id user1）可查看指定用户的 UID、主组 GID 及全部附属组。"
            ),
            (
                "2、查看与修改系统主机名相关配置。",
                "hostnamectl",
                "hostnamectl\nhostnamectl set-hostname linux-lab",
                "无参数查看主机名、系统/内核版本与架构；set-hostname 永久修改主机名（需 root 权限，重开终端或敲 bash 刷新提示符）。"
            ),
            (
                "3、一次性输出完整文本文件全部内容到终端。",
                "cat",
                "cat /etc/hosts\ncat -n /etc/hosts",
                "从头到尾正序输出完整文本内容；-n 选项可为每行加上行号（对比：tac 为倒序输出）。"
            ),
            (
                "4、删除系统用户连同其家目录全部数据。",
                "userdel",
                "useradd -m deltest\nuserdel -r deltest",
                "需 root 权限；务必带 -r 选项才能连同家目录和邮件池一并彻底删除（不带 -r 会残留家目录）。"
            ),
            (
                "5、查看系统内存、交换分区使用状态。",
                "free",
                "free -h",
                "-h 以人性化单位（MB/GB）直观展示物理内存（Mem）与交换分区（Swap）的总量、已用和可用状态。"
            ),
        ],
    },
    {
        "title": "第十一组",
        "commands": "wc、lastlog、loginctl、less、tar -zxvf",
        "items": [
            (
                "1、统计文件行数、单词数、字节数。",
                "wc",
                "wc /etc/passwd\nwc -l /etc/passwd",
                "默认依次输出：行数、单词数、字节数；单独统计常用 -l（行数）、-w（单词数）、-c（字节数）。"
            ),
            (
                "2、查看所有用户最近一次登录系统的记录。",
                "lastlog",
                "lastlog | head -n 15\nlastlog -u root",
                "显示系统全部账号最近一次登录的时间、端口与来源 IP；-u 用户名 可单独查询指定用户。"
            ),
            (
                "3、管理 systemd 登录会话、用户会话信息。",
                "loginctl",
                "loginctl\nloginctl list-sessions\nloginctl list-users",
                "列出并管理 systemd 下的多用户、多终端登录 session（还可用 loginctl show-session <ID> 查看会话详情）。"
            ),
            (
                "4、分页阅读浏览大文本文件，支持上下翻页。",
                "less",
                "less /etc/services",
                "增强分页查看：支持 ↑/↓、PgUp/PgDn 上下翻页，输入 /关键字 回车搜索（n 下一个），按小写 q 退出。"
            ),
            (
                "5、解压 gzip 压缩过的 tar 归档包。",
                "tar -zxvf",
                "tar -zcvf pack.tar.gz f1.txt f2.txt\nmkdir -p out_gz\ntar -zxvf pack.tar.gz -C out_gz",
                "-z 调用 gzip，-x 解包，-v 显示过程，-f 指定压缩包放最后；-C 指定解压目标目录（不写则解压到当前目录）。"
            ),
        ],
    },
]

PART2_GROUPS = [
    {
        "title": "补充卷 · 第四组（2026.12.15 机考实拍）",
        "commands": "history -w、gpasswd、uptime、rm、bzcat",
        "items": [
            (
                "1、将当前会话的历史命令写入历史命令文件保存。",
                "history -w",
                "history -w\nhistory -w ~/my_hist.txt",
                "-w 将当前内存中的全部历史命令覆盖写入默认 ~/.bash_history，也可后接自定义文件路径保存。"
            ),
            (
                "2、对用户组管理，添加 / 移除组内成员。",
                "gpasswd",
                "gpasswd -a user1 team1\ngpasswd -d user1 team1",
                "-a 添加组成员，-d 移除组成员，-A 指定组管理员；验证可用 grep \"team1\" /etc/group。"
            ),
            (
                "3、查看系统已经运行的时长、平均负载信息。",
                "uptime",
                "uptime",
                "一行显示当前时间、系统已运行总时长、当前登录用户数，以及 1 / 5 / 15 分钟平均负载。"
            ),
            (
                "4、删除普通文件，可递归删除目录。",
                "rm",
                "rm -f a_copy.txt\nrm -rf test_dir",
                "-f 强制删除不逐一提示，-r 递归删除目录及子文件。执行 rm -rf 前务必核对路径，防止误删！"
            ),
            (
                "5、不解压，直接查看 bzip2 压缩文件的内容。",
                "bzcat",
                "bzcat f2.txt.bz2 | head -n 10",
                "无需解压直接把 .bz2 文件内容输出到标准输出（大文件可配合管道 | head 或用 bzless 分页浏览）。"
            ),
        ],
    },
    {
        "title": "补充卷 · 第七组（2026.12.15 机考实拍）",
        "commands": ">> file 2>&1、usermod -G、pstree、rmdir、zless",
        "items": [
            (
                "1、将标准输出与标准错误输出一并追加写入指定文件。",
                ">> file 2>&1",
                "ls /etc/hosts /nofile >> file 2>&1\ncat file",
                "/etc/hosts 产生正确输出(1)，/nofile 产生错误输出(2)；2>&1 将错误流合并到标准输出，共同追加进 file。"
            ),
            (
                "2、修改用户的附属用户组集合。",
                "usermod -G",
                "usermod -G opsgrp user1\nid user1",
                "需 root 权限；-G 直接设定用户的附属组集合（多个组用逗号分隔，如 -G grp1,grp2；追加不覆盖用 -aG）。"
            ),
            (
                "3、以树形结构展示系统进程父子关系。",
                "pstree",
                "pstree | head -n 20\npstree -pu | head -n 20",
                "以树状层次直观展示父子进程关系；-p 显示 PID，-u 显示用户切换。"
            ),
            (
                "4、删除磁盘上的空目录。",
                "rmdir",
                "mkdir empty_dir\nrmdir empty_dir",
                "仅能删除空目录；若目录内仍有文件或子目录会拒绝删除（非空目录需使用 rm -rf）。"
            ),
            (
                "5、不解压，分页查看 gzip 压缩文件的内容。",
                "zless",
                "zless f1.txt.gz",
                "不解压直接以 less 方式分页浏览 .gz 压缩文本，支持上下翻页与 /关键字 搜索，按小写 q 退出。"
            ),
        ],
    },
    {
        "title": "补充卷 · 题组 A（未标组号）",
        "commands": "<、userdel、pstree、pwd、bzip2",
        "items": [
            (
                "1、将文件内容作为命令的标准输入，实现输入重定向。",
                "<",
                "cat < /etc/hosts\nwc -l < /etc/passwd",
                "< 把右侧文件内容定向为左侧命令的标准输入（stdin），常与 cat、wc、tr、mail 等命令配合。"
            ),
            (
                "2、删除系统用户，可选择连同家目录一并删除。",
                "userdel",
                "userdel del1\nuserdel -r del2",
                "不带 -r 仅删除账号保留家目录；带 -r 连同家目录与邮件池一并彻底删除（推荐）。"
            ),
            (
                "3、以树形结构输出系统进程父子依赖关系。",
                "pstree",
                "pstree -pu | head -n 20",
                "展示所有进程的父子派生树；-p 显示 PID，-u 显示所属用户变化。"
            ),
            (
                "4、打印输出当前所在工作目录路径。",
                "pwd",
                "pwd\ncd /var/mail && pwd -L && pwd -P",
                "-L（默认）显示逻辑路径（保留软链接名称）；-P 解析软链接，显示真实物理路径（如 /var/spool/mail）。"
            ),
            (
                "5、使用 bzip2 算法完成文件压缩和解压缩操作。",
                "bzip2",
                "bzip2 f2.txt && ls -lh f2.txt.bz2\nbzip2 -d f2.txt.bz2",
                "默认压缩后删除原文件（加 -k 保留原文件）；-d 选项解压还原（等价 bunzip2）。"
            ),
        ],
    },
    {
        "title": "补充卷 · 题组 B（未标组号）",
        "commands": "<<、usermod、pgrep、rmdir、gzip",
        "items": [
            (
                "1、实现多行输入重定向。",
                "<<",
                "cat << EOF > input_demo.txt\nHello Linux\nLine 2 Test\nEOF",
                "Here Document（多行输入）：敲完首行回车，逐行输入文本，最后单独一行输入大写 EOF 回车结束。"
            ),
            (
                "2、修改已有用户账户属性，如附属组、家目录、登录 Shell。",
                "usermod",
                "usermod -G opsgrp -d /home/u1_new -m -s /bin/bash user1",
                "常用选项：-G 附属组、-g 主组、-d 配合 -m 更改并迁移家目录、-s 修改登录 Shell、-u 改 UID、-l 改登录名、-L/-U 锁/解锁。"
            ),
            (
                "3、根据进程名称查找对应进程 PID 编号。",
                "pgrep",
                "pgrep -l sshd\npgrep -l sleep",
                "按名称模式筛选并输出匹配进程的 PID；加 -l 同时打印进程名称，方便核对。"
            ),
            (
                "4、删除空的目录。",
                "rmdir",
                "mkdir dir1 && rmdir dir1",
                "专门删除空目录的安全命令，遇到非空目录不会误删；递归删除多层空目录可加 -p。"
            ),
            (
                "5、使用 gzip 算法完成文件压缩和解压缩。",
                "gzip",
                "gzip -k f1.txt && ls -lh f1.txt.gz\ngzip -d f1.txt.gz",
                "生成 .gz 压缩文件，-k 保留原文件，-d 解压还原（等价 gunzip）。"
            ),
        ],
    },
    {
        "title": "补充卷 · 题组 C（未标组号）",
        "commands": "pgrep、groupmod、lscpu、mv、tar -xvf",
        "items": [
            (
                "1、根据进程名称查找匹配进程的 PID 编号。",
                "pgrep",
                "pgrep -l sleep",
                "快速检索匹配进程名的 PID（可配合 kill $(pgrep -n sleep) 等组合使用）。"
            ),
            (
                "2、修改已有用户组的 GID 编号或者组名称。",
                "groupmod",
                "groupmod -g 3002 team1\ngroupmod -n team_alpha team1",
                "需 root 权限；-g 修改 GID（配合 -o 允许重复 GID），-n 修改组名（注意：新组名在前，旧组名在后）。"
            ),
            (
                "3、查看 CPU 架构、核心数等处理器信息。",
                "lscpu",
                "lscpu",
                "查看 CPU 架构（如 x86_64）、逻辑核心数、物理插槽、型号、主频及缓存等详细硬件信息。"
            ),
            (
                "4、移动文件 / 目录，实现文件重命名。",
                "mv",
                "mv b.txt b_new.txt\nmv b_new.txt parent/",
                "同一目录下执行 mv 即重命名文件/目录；跨目录执行 mv 则为移动文件/目录到目标位置。"
            ),
            (
                "5、解包 tar 归档文件。",
                "tar -xvf",
                "mkdir -p out_tar\ntar -xvf pack.tar -C out_tar",
                "-x 解包，-v 显示过程，-f 指定归档文件名（必须在最后）；-C 指定解包目录，不加则解到当前目录。"
            ),
        ],
    },
]

# 第三部分：全题库去重高频命令速查总表（按模块分类）
QUICK_SUMMARY = [
    (
        "一、Shell 历史、别名与重定向 / 管道（12 项）",
        [
            ("history / history -w", "查看历史命令 / 将当前内存历史写入文件保存", "history 10；history -w ~/my_hist.txt"),
            ("!n", "执行历史记录中编号为 n 的历史命令", "先查 history 5，再敲 !5"),
            ("alias / unalias", "设置自定义命令别名 / 取消已定义的别名", "alias lh='ls -lh'；unalias lh"),
            ("> / >>", "标准正确输出覆盖重定向 / 追加重定向", "echo hi > out.txt；echo hi2 >> out.txt"),
            ("2> / >> file 2>&1", "错误输出重定向 / 正确与错误合并追加写入文件", "ls /no 2> err.txt；ls /etc/hosts /no >> file 2>&1"),
            ("< / <<", "标准输入重定向 / 多行输入重定向（Here Doc）", "wc -l < /etc/passwd；cat << EOF ... EOF"),
            ("tee", "T 型分流：同时输出到屏幕并写入文件（-a 追加）", "ls -l | tee out.txt；date | tee -a out.txt"),
        ],
    ),
    (
        "二、用户与用户组管理（13 项，均需 root 权限）",
        [
            ("useradd", "新建用户（-d 家目录 -m 建目录 -s Shell -g 主组 -G 附加组）", "useradd -d /home/u1 -m -s /bin/bash user1"),
            ("usermod / usermod -G", "修改已有用户属性（附属组、家目录、Shell、UID 等）", "usermod -aG opsgrp user1；usermod -d /home/new -m user1"),
            ("userdel", "删除用户（-r 连同家目录与邮件池一并删除）", "userdel -r deltest"),
            ("passwd / chage", "交互修改登录密码 / 修改密码有效期策略（-m -M -W -l）", "passwd user1；chage -m 2 -M 90 -W 7 user1"),
            ("id / lastlog", "查看用户 UID/GID/所属组 / 查看所有用户最近登录记录", "id user1；lastlog | head -n 15"),
            ("groupadd / groupmod / groupdel", "新建组 / 修改组 GID(-g)或组名(-n) / 删除组", "groupadd -g 3001 team1；groupmod -n alpha team1；groupdel alpha"),
            ("gpasswd / newgrp", "添加(-a)/移除(-d)组成员与设组密码 / 临时切换有效主组", "gpasswd -a user1 team1；newgrp team1"),
        ],
    ),
    (
        "三、进程、系统状态与服务管理（12 项）",
        [
            ("ps / pstree / top", "进程静态快照 / 树形父子进程 / 动态实时监控", "ps aux；pstree -pu；top（按 q 退出）"),
            ("pgrep / kill / pkill", "按名查 PID / 按 PID 终止进程 / 按名批量结束进程", "pgrep -l sleep；kill <PID>；pkill sleep"),
            ("systemctl", "管理 systemd 的 unit 单元（启停、重启、状态、自启）", "systemctl status/start/stop/restart crond.service"),
            ("loginctl / hostnamectl", "管理 systemd 登录会话 / 查看与修改主机名配置", "loginctl list-sessions；hostnamectl set-hostname host1"),
            ("free / uptime / lscpu", "查内存与 Swap / 查运行时长与负载 / 查 CPU 架构核心数", "free -h；uptime；lscpu"),
        ],
    ),
    (
        "四、磁盘管理与文件系统（8 项，分区/格式化/挂载需 root）",
        [
            ("lsblk / blkid / partx", "查块设备分区树 / 查 UUID 与文件系统类型 / 解析分区表", "lsblk -fp；blkid；partx -s /dev/sda"),
            ("fdisk", "交互式磁盘分区工具（m帮助 n新建 p主分区 w保存）", "fdisk $DISK → partprobe $DISK"),
            ("mkfs / mount", "格式化文件系统 / 挂载分区到目录（卸载 umount）", "mkfs -t ext4 -F $PART；mount $PART /mnt/mydisk"),
            ("df / du", "查磁盘分区整体空间占用 / 统计目录与文件实际占用大小", "df -h；du -hs /etc"),
        ],
    ),
    (
        "五、文件目录操作、搜索与权限安全（13 项）",
        [
            ("pwd / cat / less / wc", "打印工作目录 / 完整输出文本 / 上下分页浏览 / 统计行词字", "pwd -P；cat /etc/hosts；less /etc/services；wc /etc/passwd"),
            ("mv / rm / rmdir", "移动或重命名 / 删除文件或递归删目录 / 仅删空目录", "mv a b；rm -rf dir；rmdir empty_dir"),
            ("find / grep / ln", "目录树递归搜文件 / 文件内搜字符串 / 建硬链接或软链接(-s)", "find /etc -name \"*.conf\"；grep -ni str file；ln -s src soft"),
            ("chmod / chown / chgrp", "数字或符号改权限 / 改属主与属组 / 单独改所属组", "chmod 755 app.sh；chown user1:team1 app.sh；chgrp root app.sh"),
        ],
    ),
    (
        "六、归档打包与压缩查看（7 项）",
        [
            ("tar / tar -xvf / tar -zxvf", "打包归档 / 解包 .tar / 解压 .tar.gz（-C 指定目录）", "tar -cvf p.tar f1；tar -xvf p.tar\ntar -zxvf p.tar.gz -C dir"),
            ("gzip / bzip2", "gzip(.gz) 压缩解压 / bzip2(.bz2) 压缩解压（-d 解压 -k 保留）", "gzip -k f1.txt；gzip -d f1.txt.gz\nbzip2 -k f2.txt；bzip2 -d f2.txt.bz2"),
            ("zless / bzcat", "不解压分页查看 .gz / 不解压直接输出 .bz2 内容", "zless f1.txt.gz\nbzcat f2.txt.bz2 | head -n 10"),
        ],
    ),
]


# 考前规律与开局铺路数据
EXAM_PATTERN_ROWS = [
    ("① Shell 历史 / 别名 / 重定向", "历史保存与复用、别名设置/取消、输入输出重定向、tee 分流", "history / history -w / !n、alias / unalias、> / >> / 2> / >> file 2>&1 / < / <<、tee"),
    ("② 用户与用户组管理（高发区）", "增删改用户、改密与有效期策略、组增删改、成员与主组切换", "usermod / -G（3次）、gpasswd（2次）、userdel（2次）、useradd、passwd、chage、id、lastlog、groupadd/mod/del、newgrp"),
    ("③ 进程 / 系统状态 / 服务", "静态与动态监控、树形父子进程、查杀进程、服务启停与硬件", "pstree（3次）、pgrep（3次）、ps、top、kill、pkill、systemctl、loginctl、hostnamectl、free、uptime、lscpu"),
    ("④ 磁盘 / 文件目录 / 权限安全", "分区格式化挂载、空间统计、增删查链接、属主属组与数字权限", "rmdir（2次）、lsblk、blkid、partx、fdisk、mkfs、mount、df、du、pwd、cat、less、wc、mv、rm、find、grep、ln、chmod、chown、chgrp"),
    ("⑤ 归档打包与压缩查看", "tar 打包解包、gzip/bzip2 压缩解压、不解压直接查看", "tar 系列（3次：tar/-xvf/-zxvf）、gzip（2次）、bzip2（2次）、zless、bzcat"),
]

WARMUP_STEPS = [
    (
        "su -\nmkdir -p ~/exam && cd ~/exam",
        "① 切 root 并建独立考试目录：确认提示符变 #，避免权限不足与污染系统目录（Ubuntu 敲 sudo -i）。"
    ),
    (
        "groupadd g1 && groupadd delg\nuseradd -m -s /bin/bash u1\nuseradd -m del1",
        "② 提前建测试组与测试用户：u1/g1 供改属性、改密、加组、chown/chgrp 用；del1/delg 专门留给 userdel -r 和 groupdel 删除！"
    ),
    (
        "cp /etc/services f1.txt\ncp f1.txt f2.txt\necho \"hello linux\" > src.txt\ntouch app.sh\nmkdir -p empty_dir test_dir out_tar out_gz",
        "③ 提前造素材文件与目录：f1/f2 给压缩打包用（有真实内容）；src.txt 给 ln 软硬链接用；app.sh 给权限题用；empty_dir 专给 rmdir 删；out_* 给 tar -C 解压用。"
    ),
    (
        "sleep 600 &\nsleep 600 &",
        "④ 提前挂 2 个无害后台睡眠进程：专门给 pgrep / kill / pkill 安全演示用，绝不误杀 sshd 等系统进程！"
    ),
    (
        "dd if=/dev/zero of=/root/disk.img bs=1M count=200\nDISK=$(losetup -fP --show /root/disk.img)",
        "⑤（抽到 fdisk/mkfs/mount 且无第二块盘时再敲）：秒建 200MB 零风险虚拟盘 $DISK，严禁动系统主盘 /dev/sda！"
    ),
]

PITFALL_ROWS = [
    (
        "1. 用户与组管理",
        "先有用户(u1/del1)与组(g1/delg)；删组删空组；newgrp 非成员须先设组密码。",
        "• groupdel 不能删某用户的当前主组，必须删新建空组 delg。\n• newgrp：组成员(先 gpasswd -a u1 g1)可直接切；非成员需 root 先 gpasswd g1 设组密码；切完 id 验证后敲 exit 退子 Shell。\n• groupmod -n 新名 旧名（新在前、旧在后！与 mv 相反）；passwd 输密码不显示星号属正常；usermod -G 覆盖附属组，追加用 -aG。"
    ),
    (
        "2. 磁盘分区挂载",
        "严禁动 /dev/sda！用新盘 /dev/sdb 或虚拟盘 $DISK；挂载前必须先格式化并建挂载目录。",
        "• 严格顺序不能跳：fdisk $DISK（n→p→回车→回车→+100M→w）→ partprobe $DISK → PART=$(ls ${DISK}*1 | head -n 1) → mkfs -t ext4 -F $PART → mkdir -p /mnt/mydisk → mount $PART /mnt/mydisk。\n• partx 先看 lsblk 确认主盘叫 sda、vda 还是 nvme0n1。"
    ),
    (
        "3. 进程与服务",
        "先敲 sleep 600 & 造测试进程；systemctl 演练用 crond.service。",
        "• 绝不 kill/pkill 系统关键进程（如 sshd/bash），绝不 systemctl stop sshd 或 NetworkManager 导致断连断网。\n• Ubuntu 下 crond 改叫 cron；pstree 若报未找到先装 psmisc；遇 top / systemctl 分页卡住按小写 q 退出。"
    ),
    (
        "4. 文件目录权限",
        "提前建 src.txt、app.sh、空目录 empty_dir。",
        "• rmdir 只能删空目录（非空目录用 rm -rf）；ln 创建链接前源文件必须存在，完后敲 ls -li 对比 Inode 和 -> 箭头。\n• chmod / chown / chgrp 执行完顺手跟 ls -l app.sh 展示结果；目录递归统一加 -R。"
    ),
    (
        "5. 压缩与 tar 归档",
        "压缩加 -k 保原文件；zless/bzcat 须先有 .gz/.bz2；tar -C 目录须先建。",
        "• gzip / bzip2 默认删除原文件！务必加 -k（如 gzip -k f1.txt）保留原文件供后续题用。\n• tar 中 -f 必须紧跟包名放最后；若加 -C out_gz，out_gz 必须提前 mkdir 建好；bzcat 配合 | head -n 10 防刷屏；zless 按 q 退出。"
    ),
    (
        "6. 历史别名重定向",
        "unalias 前先建临时别名；!n 前先看 history 真实编号。",
        "• alias 等号 = 两边绝对不能有空格！unalias 切忌敲 unalias -a。\n• 测 2> 和 >> file 2>&1 用万能命令 ls /etc/hosts /nofile（前者必存在产生输出1，后者必不存在产生错误2）。\n• << EOF 多行输入结尾的 EOF 必须顶格独占一行且大写一致。"
    ),
]


# ============================================================
# 2. Word XML 底层排版辅助函数
# ============================================================

def set_cell_background(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="CBD5E1", sz="4"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement('w:cantSplit'))


def set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement('w:tblHeader'))


def set_col_widths(table, widths_cm):
    table.autofit = False
    for row in table.rows:
        for idx, width in enumerate(widths_cm):
            row.cells[idx].width = Cm(width)


def set_run_font(run, cn_font="微软雅黑", en_font="Consolas", size_pt=9.5, bold=False, color_rgb=(30, 41, 59)):
    run.bold = bold
    run.font.size = Pt(size_pt)
    run.font.name = en_font
    run.font.color.rgb = RGBColor(*color_rgb)
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.insert(0, rFonts)
    rFonts.set(qn('w:eastAsia'), cn_font)
    rFonts.set(qn('w:ascii'), en_font)
    rFonts.set(qn('w:hAnsi'), en_font)


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(0)

    r1 = p.add_run("Linux 期末上机考试题库与实操对照手册  ·  第 ")
    set_run_font(r1, cn_font="微软雅黑", en_font="微软雅黑", size_pt=8.5, color_rgb=(100, 116, 139))

    fld1 = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls('w'))
    p._p.append(fld1)

    r2 = p.add_run(" 页 / 共 ")
    set_run_font(r2, cn_font="微软雅黑", en_font="微软雅黑", size_pt=8.5, color_rgb=(100, 116, 139))

    fld2 = parse_xml(r'<w:fldSimple %s w:instr="NUMPAGES"/>' % nsdecls('w'))
    p._p.append(fld2)

    r3 = p.add_run(" 页")
    set_run_font(r3, cn_font="微软雅黑", en_font="微软雅黑", size_pt=8.5, color_rgb=(100, 116, 139))


def add_section_banner(doc, badge_text, title_text, subtitle_text=None):
    """参考 PDF 深蓝灰底通栏横幅样式"""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Cm(18.0)
    set_cell_background(cell, "1E293B")
    set_cell_margins(cell, top=110, bottom=110, left=160, right=160)
    set_row_cant_split(tbl.rows[0])

    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2 if subtitle_text else 0)
    p.paragraph_format.keep_with_next = True

    r_badge = p.add_run(f"【{badge_text}】 ")
    set_run_font(r_badge, cn_font="微软雅黑", en_font="微软雅黑", size_pt=11.5, bold=True, color_rgb=(125, 211, 252))

    r_title = p.add_run(title_text)
    set_run_font(r_title, cn_font="微软雅黑", en_font="微软雅黑", size_pt=11.5, bold=True, color_rgb=(255, 255, 255))

    if subtitle_text:
        p2 = cell.add_paragraph()
        p2.paragraph_format.space_before = Pt(1)
        p2.paragraph_format.space_after = Pt(0)
        p2.paragraph_format.keep_with_next = True
        r_sub = p2.add_run(subtitle_text)
        set_run_font(r_sub, cn_font="微软雅黑", en_font="微软雅黑", size_pt=8.5, bold=False, color_rgb=(203, 213, 225))

    # 小间距段落
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    sp.paragraph_format.keep_with_next = True


def add_callout_box(doc, title, bullets, bg_hex="F8FAFC", border_hex="94A3B8"):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color=border_hex, sz="6")
    cell = tbl.cell(0, 0)
    cell.width = Cm(18.0)
    set_cell_background(cell, bg_hex)
    set_cell_margins(cell, top=100, bottom=100, left=150, right=150)
    set_row_cant_split(tbl.rows[0])

    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(4)
    r0 = p0.add_run(title)
    set_run_font(r0, cn_font="微软雅黑", en_font="微软雅黑", size_pt=10, bold=True, color_rgb=(15, 23, 42))

    for idx, (lead, body) in enumerate(bullets):
        p = cell.add_paragraph()
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(2 if idx < len(bullets) - 1 else 0)
        p.paragraph_format.line_spacing = 1.22
        r_dot = p.add_run("• ")
        set_run_font(r_dot, cn_font="微软雅黑", en_font="微软雅黑", size_pt=9, bold=True, color_rgb=(3, 105, 161))
        r_lead = p.add_run(lead)
        set_run_font(r_lead, cn_font="微软雅黑", en_font="微软雅黑", size_pt=9, bold=True, color_rgb=(15, 23, 42))
        r_body = p.add_run(body)
        set_run_font(r_body, cn_font="微软雅黑", en_font="Consolas", size_pt=8.8, bold=False, color_rgb=(51, 65, 85))

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(6)


def add_group_block(doc, group_data):
    """渲染单个考试题组：左侧蓝竖条标题 + 4 列实操对照表"""
    # 组标题段落（带左侧粗竖线）
    p_hdr = doc.add_paragraph()
    p_hdr.paragraph_format.space_before = Pt(6)
    p_hdr.paragraph_format.space_after = Pt(3)
    p_hdr.paragraph_format.keep_with_next = True

    pPr = p_hdr._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:left w:val="single" w:sz="24" w:space="6" w:color="0369A1"/>'
        f'</w:pBdr>'
    )
    pPr.append(pBdr)

    r_g = p_hdr.add_run(f"{group_data['title']}   ")
    set_run_font(r_g, cn_font="微软雅黑", en_font="微软雅黑", size_pt=10.5, bold=True, color_rgb=(15, 23, 42))

    r_lbl = p_hdr.add_run("备选命令：")
    set_run_font(r_lbl, cn_font="微软雅黑", en_font="微软雅黑", size_pt=9, bold=True, color_rgb=(71, 85, 105))

    r_cmds = p_hdr.add_run(f"（ {group_data['commands']} ）")
    set_run_font(r_cmds, cn_font="微软雅黑", en_font="Consolas", size_pt=9.2, bold=True, color_rgb=(3, 105, 161))

    # 4 列表格：题目要求 | 选用命令 | Linux 上机实操参考（直接照敲） | 核心选项与验证要点
    col_widths = [4.1, 2.5, 6.2, 5.2]  # 总宽 18.0 cm
    tbl = doc.add_table(rows=1 + len(group_data["items"]), cols=4)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="CBD5E1", sz="4")

    headers = ["考试题目要求", "选用命令", "Linux 上机实操参考（直接照敲）", "核心选项与验证要点"]
    hdr_row = tbl.rows[0]
    set_row_header(hdr_row)
    set_row_cant_split(hdr_row)
    for i, text in enumerate(headers):
        cell = hdr_row.cells[i]
        set_cell_background(cell, "E2E8F0")
        set_cell_margins(cell, top=55, bottom=55, left=85, right=85)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i == 1 else WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(text)
        set_run_font(r, cn_font="微软雅黑", en_font="微软雅黑", size_pt=8.7, bold=True, color_rgb=(15, 23, 42))

    for row_idx, (q_text, cmd_ans, linux_ops, notes) in enumerate(group_data["items"], start=1):
        row = tbl.rows[row_idx]
        set_row_cant_split(row)

        # Col 0: 题目要求
        c0 = row.cells[0]
        set_cell_background(c0, "FFFFFF")
        set_cell_margins(c0, top=55, bottom=55, left=85, right=85)
        c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_before = Pt(0)
        p0.paragraph_format.space_after = Pt(0)
        p0.paragraph_format.line_spacing = 1.15
        r0 = p0.add_run(q_text)
        set_run_font(r0, cn_font="微软雅黑", en_font="微软雅黑", size_pt=8.7, bold=False, color_rgb=(15, 23, 42))

        # Col 1: 选用命令（浅蓝突出）
        c1 = row.cells[1]
        set_cell_background(c1, "EFF6FF")
        set_cell_margins(c1, top=55, bottom=55, left=60, right=60)
        c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p1.paragraph_format.space_before = Pt(0)
        p1.paragraph_format.space_after = Pt(0)
        r1 = p1.add_run(cmd_ans)
        cmd_size = 8.4 if len(cmd_ans) > 10 else 9.1
        set_run_font(r1, cn_font="微软雅黑", en_font="Consolas", size_pt=cmd_size, bold=True, color_rgb=(3, 105, 161))

        # Col 2: Linux 上机实操参考（参考 PDF 浅灰底等宽加粗代码框）
        c2 = row.cells[2]
        set_cell_background(c2, "F8FAFC")
        set_cell_margins(c2, top=55, bottom=55, left=90, right=85)
        c2.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        lines = linux_ops.split("\n")
        for li, line in enumerate(lines):
            p2 = c2.paragraphs[0] if li == 0 else c2.add_paragraph()
            p2.paragraph_format.space_before = Pt(0)
            p2.paragraph_format.space_after = Pt(1 if li < len(lines) - 1 else 0)
            p2.paragraph_format.line_spacing = 1.12
            is_comment = line.strip().startswith("#")
            r2 = p2.add_run(line)
            set_run_font(
                r2,
                cn_font="微软雅黑",
                en_font="Consolas",
                size_pt=8.2 if is_comment else 8.6,
                bold=not is_comment,
                color_rgb=(100, 116, 139) if is_comment else (15, 23, 42),
            )

        # Col 3: 核心选项与验证要点
        c3 = row.cells[3]
        set_cell_background(c3, "FFFFFF")
        set_cell_margins(c3, top=55, bottom=55, left=85, right=85)
        c3.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p3 = c3.paragraphs[0]
        p3.paragraph_format.space_before = Pt(0)
        p3.paragraph_format.space_after = Pt(0)
        p3.paragraph_format.line_spacing = 1.15
        r3 = p3.add_run(notes)
        set_run_font(r3, cn_font="微软雅黑", en_font="Consolas", size_pt=8.3, bold=False, color_rgb=(51, 65, 85))

    set_col_widths(tbl, col_widths)


def add_summary_table(doc, cat_title, rows_data):
    p_hdr = doc.add_paragraph()
    p_hdr.paragraph_format.space_before = Pt(4.5)
    p_hdr.paragraph_format.space_after = Pt(2)
    p_hdr.paragraph_format.keep_with_next = True
    pPr = p_hdr._p.get_or_add_pPr()
    pPr.append(parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:left w:val="single" w:sz="24" w:space="6" w:color="0F766E"/>'
        f'</w:pBdr>'
    ))
    r = p_hdr.add_run(cat_title)
    set_run_font(r, cn_font="微软雅黑", en_font="微软雅黑", size_pt=9.6, bold=True, color_rgb=(15, 23, 42))

    col_widths = [3.9, 6.7, 7.4]
    tbl = doc.add_table(rows=1 + len(rows_data), cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="CBD5E1", sz="4")

    headers = ["核心命令", "考试功能速记", "标准上机敲法示例"]
    hdr_row = tbl.rows[0]
    set_row_header(hdr_row)
    set_row_cant_split(hdr_row)
    for i, text in enumerate(headers):
        cell = hdr_row.cells[i]
        set_cell_background(cell, "E2E8F0")
        set_cell_margins(cell, top=48, bottom=48, left=85, right=85)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        set_run_font(r, cn_font="微软雅黑", en_font="微软雅黑", size_pt=8.5, bold=True, color_rgb=(15, 23, 42))

    for r_idx, (cmd, desc, ex) in enumerate(rows_data, start=1):
        row = tbl.rows[r_idx]
        set_row_cant_split(row)

        c0, c1, c2 = row.cells[0], row.cells[1], row.cells[2]
        set_cell_background(c0, "F0FDFA")
        set_cell_background(c1, "FFFFFF")
        set_cell_background(c2, "F8FAFC")
        for c in (c0, c1, c2):
            set_cell_margins(c, top=45, bottom=45, left=85, right=85)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_before = p0.paragraph_format.space_after = Pt(0)
        set_run_font(p0.add_run(cmd), cn_font="微软雅黑", en_font="Consolas", size_pt=8.4, bold=True, color_rgb=(15, 118, 110))

        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_before = p1.paragraph_format.space_after = Pt(0)
        p1.paragraph_format.line_spacing = 1.12
        set_run_font(p1.add_run(desc), cn_font="微软雅黑", en_font="微软雅黑", size_pt=8.4, bold=False, color_rgb=(30, 41, 59))

        ex_lines = ex.split("\n")
        for li, line in enumerate(ex_lines):
            p2 = c2.paragraphs[0] if li == 0 else c2.add_paragraph()
            p2.paragraph_format.space_before = Pt(0)
            p2.paragraph_format.space_after = Pt(1 if li < len(ex_lines) - 1 else 0)
            p2.paragraph_format.line_spacing = 1.12
            set_run_font(p2.add_run(line), cn_font="微软雅黑", en_font="Consolas", size_pt=8.3, bold=True, color_rgb=(15, 23, 42))

    set_col_widths(tbl, col_widths)


# ============================================================
# 3. 构建主文档
# ============================================================

def add_prep_tables(doc):
    """渲染考前规律表、开局 1 分钟铺路表、六大模块前置与避坑表"""
    # --- 1. 出题规律表 ---
    p1 = doc.add_paragraph()
    p1.paragraph_format.space_before = Pt(2)
    p1.paragraph_format.space_after = Pt(2.5)
    p1.paragraph_format.keep_with_next = True
    p1._p.get_or_add_pPr().append(parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:left w:val="single" w:sz="24" w:space="6" w:color="0369A1"/></w:pBdr>'
    ))
    set_run_font(p1.add_run("1、15 组题库出题规律（五大模块各抽 1 题 · 一对一不重复配对）"), cn_font="微软雅黑", en_font="微软雅黑", size_pt=9.8, bold=True, color_rgb=(15, 23, 42))

    tbl1 = doc.add_table(rows=1 + len(EXAM_PATTERN_ROWS), cols=3)
    tbl1.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl1, color="CBD5E1", sz="4")
    h1 = ["考试模块（每组抽 1~2 题）", "考查重点", "15 组题库出现命令（标注高频钉子户）"]
    set_row_header(tbl1.rows[0])
    set_row_cant_split(tbl1.rows[0])
    for i, txt in enumerate(h1):
        c = tbl1.rows[0].cells[i]
        set_cell_background(c, "E2E8F0")
        set_cell_margins(c, top=42, bottom=42, left=80, right=80)
        p = c.paragraphs[0]
        p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(0)
        set_run_font(p.add_run(txt), cn_font="微软雅黑", en_font="微软雅黑", size_pt=8.4, bold=True, color_rgb=(15, 23, 42))

    for idx, (mod, focus, cmds) in enumerate(EXAM_PATTERN_ROWS, start=1):
        row = tbl1.rows[idx]
        set_row_cant_split(row)
        c0, c1, c2 = row.cells[0], row.cells[1], row.cells[2]
        set_cell_background(c0, "EFF6FF")
        set_cell_background(c1, "FFFFFF")
        set_cell_background(c2, "F8FAFC")
        for c in (c0, c1, c2):
            set_cell_margins(c, top=40, bottom=40, left=80, right=80)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p0 = c0.paragraphs[0]; p0.paragraph_format.space_before = p0.paragraph_format.space_after = Pt(0)
        set_run_font(p0.add_run(mod), cn_font="微软雅黑", en_font="微软雅黑", size_pt=8.3, bold=True, color_rgb=(3, 105, 161))
        pc1 = c1.paragraphs[0]; pc1.paragraph_format.space_before = pc1.paragraph_format.space_after = Pt(0); pc1.paragraph_format.line_spacing = 1.12
        set_run_font(pc1.add_run(focus), cn_font="微软雅黑", en_font="微软雅黑", size_pt=8.2, bold=False, color_rgb=(30, 41, 59))
        pc2 = c2.paragraphs[0]; pc2.paragraph_format.space_before = pc2.paragraph_format.space_after = Pt(0); pc2.paragraph_format.line_spacing = 1.12
        set_run_font(pc2.add_run(cmds), cn_font="微软雅黑", en_font="Consolas", size_pt=8.1, bold=False, color_rgb=(15, 23, 42))
    set_col_widths(tbl1, [4.3, 5.2, 8.5])

    p_tip = doc.add_paragraph()
    p_tip.paragraph_format.space_before = Pt(3)
    p_tip.paragraph_format.space_after = Pt(5)
    set_run_font(p_tip.add_run("解题技巧："), cn_font="微软雅黑", en_font="微软雅黑", size_pt=8.4, bold=True, color_rgb=(3, 105, 161))
    set_run_font(p_tip.add_run("每组 5 个命令严格一对一配对，先连最确定的，剩余用排除法秒杀；电脑版补充卷 5 组题序高度固定为「①重定向/历史 → ②用户/组 → ③进程/硬件 → ④文件目录 → ⑤压缩/解包」。"), cn_font="微软雅黑", en_font="微软雅黑", size_pt=8.3, bold=False, color_rgb=(51, 65, 85))

    # --- 2. 考场开局 1 分钟万能铺路命令 ---
    p2 = doc.add_paragraph()
    p2.paragraph_format.space_before = Pt(2)
    p2.paragraph_format.space_after = Pt(2.5)
    p2.paragraph_format.keep_with_next = True
    p2._p.get_or_add_pPr().append(parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:left w:val="single" w:sz="24" w:space="6" w:color="0F766E"/></w:pBdr>'
    ))
    set_run_font(p2.add_run("2、考场开局 1 分钟「万能铺路命令」（提前建好用户、组、文件、目录、测试进程，防报错！）"), cn_font="微软雅黑", en_font="微软雅黑", size_pt=9.8, bold=True, color_rgb=(15, 23, 42))

    tbl2 = doc.add_table(rows=1 + len(WARMUP_STEPS), cols=2)
    tbl2.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl2, color="CBD5E1", sz="4")
    set_row_header(tbl2.rows[0])
    set_row_cant_split(tbl2.rows[0])
    for i, txt in enumerate(["开局直接照敲命令（一行一回车）", "提前铺路作用说明"]):
        c = tbl2.rows[0].cells[i]
        set_cell_background(c, "E2E8F0")
        set_cell_margins(c, top=42, bottom=42, left=85, right=85)
        p = c.paragraphs[0]
        p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(0)
        set_run_font(p.add_run(txt), cn_font="微软雅黑", en_font="微软雅黑", size_pt=8.4, bold=True, color_rgb=(15, 23, 42))

    for idx, (code_txt, desc_txt) in enumerate(WARMUP_STEPS, start=1):
        row = tbl2.rows[idx]
        set_row_cant_split(row)
        c0, c1 = row.cells[0], row.cells[1]
        set_cell_background(c0, "F8FAFC")
        set_cell_background(c1, "FFFFFF")
        set_cell_margins(c0, top=42, bottom=42, left=90, right=80)
        set_cell_margins(c1, top=42, bottom=42, left=85, right=85)
        c0.vertical_alignment = c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

        for li, line in enumerate(code_txt.split("\n")):
            pc = c0.paragraphs[0] if li == 0 else c0.add_paragraph()
            pc.paragraph_format.space_before = Pt(0)
            pc.paragraph_format.space_after = Pt(1 if li < len(code_txt.split("\n")) - 1 else 0)
            pc.paragraph_format.line_spacing = 1.12
            set_run_font(pc.add_run(line), cn_font="微软雅黑", en_font="Consolas", size_pt=8.4, bold=True, color_rgb=(15, 23, 42))

        pd = c1.paragraphs[0]
        pd.paragraph_format.space_before = pd.paragraph_format.space_after = Pt(0)
        pd.paragraph_format.line_spacing = 1.14
        set_run_font(pd.add_run(desc_txt), cn_font="微软雅黑", en_font="Consolas", size_pt=8.2, bold=False, color_rgb=(51, 65, 85))
    set_col_widths(tbl2, [8.6, 9.4])

    # 分页到第 2 页放六大模块避坑表 + 通用防错框
    doc.add_page_break()

    p3 = doc.add_paragraph()
    p3.paragraph_format.space_before = Pt(0)
    p3.paragraph_format.space_after = Pt(3)
    p3.paragraph_format.keep_with_next = True
    p3._p.get_or_add_pPr().append(parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:left w:val="single" w:sz="24" w:space="6" w:color="B45309"/></w:pBdr>'
    ))
    set_run_font(p3.add_run("3、六大模块前置条件与高频防翻车避坑清单"), cn_font="微软雅黑", en_font="微软雅黑", size_pt=10.2, bold=True, color_rgb=(15, 23, 42))

    tbl3 = doc.add_table(rows=1 + len(PITFALL_ROWS), cols=3)
    tbl3.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl3, color="CBD5E1", sz="4")
    set_row_header(tbl3.rows[0])
    set_row_cant_split(tbl3.rows[0])
    for i, txt in enumerate(["模块分类", "必须提前准备（前置条件）", "高频报错点与防翻车注意事项"]):
        c = tbl3.rows[0].cells[i]
        set_cell_background(c, "E2E8F0")
        set_cell_margins(c, top=50, bottom=50, left=85, right=85)
        p = c.paragraphs[0]
        p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(0)
        set_run_font(p.add_run(txt), cn_font="微软雅黑", en_font="微软雅黑", size_pt=8.6, bold=True, color_rgb=(15, 23, 42))

    for idx, (mod, prereq, pitfalls) in enumerate(PITFALL_ROWS, start=1):
        row = tbl3.rows[idx]
        set_row_cant_split(row)
        c0, c1, c2 = row.cells[0], row.cells[1], row.cells[2]
        set_cell_background(c0, "FEF3C7")
        set_cell_background(c1, "F8FAFC")
        set_cell_background(c2, "FFFFFF")
        for c in (c0, c1, c2):
            set_cell_margins(c, top=55, bottom=55, left=85, right=85)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

        p0 = c0.paragraphs[0]; p0.paragraph_format.space_before = p0.paragraph_format.space_after = Pt(0)
        set_run_font(p0.add_run(mod), cn_font="微软雅黑", en_font="微软雅黑", size_pt=8.6, bold=True, color_rgb=(146, 64, 14))

        pc1 = c1.paragraphs[0]; pc1.paragraph_format.space_before = pc1.paragraph_format.space_after = Pt(0); pc1.paragraph_format.line_spacing = 1.16
        set_run_font(pc1.add_run(prereq), cn_font="微软雅黑", en_font="Consolas", size_pt=8.3, bold=False, color_rgb=(15, 23, 42))

        plines = pitfalls.split("\n")
        for li, line in enumerate(plines):
            pc2 = c2.paragraphs[0] if li == 0 else c2.add_paragraph()
            pc2.paragraph_format.space_before = Pt(0)
            pc2.paragraph_format.space_after = Pt(2 if li < len(plines) - 1 else 0)
            pc2.paragraph_format.line_spacing = 1.16
            set_run_font(pc2.add_run(line), cn_font="微软雅黑", en_font="Consolas", size_pt=8.3, bold=False, color_rgb=(51, 65, 85))
    set_col_widths(tbl3, [2.8, 4.4, 10.8])

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(6)

    # 底部易混字符与卡住退出速记框
    add_callout_box(
        doc,
        "终端敲代码通用防错提醒",
        [
            ("区分易混字符：", "l 是小写字母 L（如 ls -l、chage -l、pgrep -l、tar -xvf）；1 是数字一（如 head -n 10、2>&1）；| 是管道竖线（Shift + \\）；~ 是波浪号（Esc 下方 Shift + `）。"),
            ("一行一回车，不敲提示符：", "本文档所有灰底代码框均不含 $ 或 #，看到什么敲什么；Linux 严格区分大小写，命令、选项与参数之间必须保留空格。"),
            ("界面卡住急救按键：", "进入 less / zless / top / systemctl status 分页或监控界面后按小写字母 q 立即退出；普通命令卡住按 Ctrl + C 强制终止；多行输入 << EOF 敲大写 EOF 回车结束。"),
        ],
        bg_hex="F8FAFC",
        border_hex="94A3B8",
    )


def build_document(output_path):
    doc = Document()

    # 页面设置：A4 纵向，适中窄边距便于打印对照
    for section in doc.sections:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(1.4)
        section.bottom_margin = Cm(1.4)
        section.left_margin = Cm(1.5)
        section.right_margin = Cm(1.5)
        section.different_first_page_header_footer = False
        add_page_number_footer(section)

    # 设置正文默认样式
    normal = doc.styles['Normal']
    normal.font.name = '微软雅黑'
    normal.font.size = Pt(9.5)
    normal._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

    # ---- 文档大标题 ----
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(3)
    r_t = p_title.add_run("Linux 期末上机考试题库与实操对照手册（全 15 组打印版）")
    set_run_font(r_t, cn_font="微软雅黑", en_font="微软雅黑", size_pt=16.5, bold=True, color_rgb=(15, 23, 42))

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(6)
    r_s = p_sub.add_run(
        "完整收录全部 15 张实拍考题（共 75 小题） · 含出题规律分析、考场开局 1 分钟万能铺路命令、防翻车避坑清单与去重速查总表"
    )
    set_run_font(r_s, cn_font="微软雅黑", en_font="微软雅黑", size_pt=8.9, bold=False, color_rgb=(71, 85, 105))

    # ---- 考前必看：出题规律 + 开局 1 分钟铺路 + 避坑清单（第 1~2 页） ----
    add_section_banner(
        doc,
        "考前必看",
        "出题规律、开局 1 分钟万能铺路命令与六大模块避坑指南",
        "上机考很多命令直接敲会报「对象不存在」或「权限不足」；先花 1 分钟按表铺路，后面抽到任何一组都能零报错一次通过！"
    )
    add_prep_tables(doc)

    # ---- 分页进入第一部分：投影仪版（10 组） ----
    doc.add_page_break()
    add_section_banner(
        doc,
        "第一部分",
        "投影仪版考试题组（第一组 ~ 第九组、第十一组，共 10 组 50 小题）",
        "按组号升序整理，覆盖全部 10 张投影仪实拍考题（注：所提供图片中不含第十组）。每题附对应命令、可直接照敲的 Linux 实操代码及验证要点。"
    )
    for grp in PART1_GROUPS:
        add_group_block(doc, grp)

    # ---- 分页进入第二部分 ----
    doc.add_page_break()
    add_section_banner(
        doc,
        "第二部分",
        "电脑屏幕版 / 补充考试题组（共 5 组 25 小题）",
        "收录 5 张机房电脑屏幕实拍考题（含 2026.12.15 第四组、第七组及 3 张未标组号题组），新增 history -w、uptime、rm、rmdir、mv、pwd、lscpu、groupmod、<、<<、>> file 2>&1、bzcat、zless、tar -xvf 等高频考点。"
    )
    for grp in PART2_GROUPS:
        add_group_block(doc, grp)

    # ---- 分页进入第三部分：去重高频命令速查总表 ----
    doc.add_page_break()
    add_section_banner(
        doc,
        "第三部分",
        "全题库高频考点命令去重速查总表（按知识模块分类）",
        "将全部 15 组考题涉及的 Linux 命令去重归纳为 6 大知识模块，适合考前 5 分钟快速背诵与上机急救速查。"
    )
    for cat_title, rows_data in QUICK_SUMMARY:
        add_summary_table(doc, cat_title, rows_data)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc.save(output_path)
    print(f"SUCCESS: Generated {output_path}")


if __name__ == "__main__":
    out = r"D:\Antigravity\linux-exam-notes\Linux期末上机考试题库与实操对照手册.docx"
    build_document(out)
