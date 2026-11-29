#!/usr/bin/env bash
# ============================================================
# 译练 CET - 云端数据库定时备份脚本（在云服务器宿主机上运行）
# 用法：
#   1) 放入云服务器，如 /opt/yilian-cet/backup.sh
#   2) 赋予执行权限：chmod +x backup.sh
#   3) 用 crontab 定时执行，例如每天凌晨 3 点：
#        crontab -e
#        0 3 * * * /opt/yilian-cet/backup.sh >> /opt/yilian-cet/backup.log 2>&1
# 说明：
#   - 备份的是 docker 命名卷 appdata 里的 SQLite 文件；
#   - 备份前用 docker exec 对数据库做完整性校验；
#   - 备份文件按时间戳命名，保留最近 N 份（默认 14 份），自动清理更早的。
# ============================================================

set -euo pipefail

# ---------- 可配置项 ----------
COMPOSE_DIR="/opt/yilian-cet"            # 项目目录（含 docker-compose.yml）
CONTAINER="yilian-cet-app"                # 应用容器名
BACKUP_DIR="${COMPOSE_DIR}/backups"       # 备份目录
KEEP_COUNT=14                             # 保留最近多少份备份
DB_IN_CONTAINER="/data/yilian_cet.db"     # 容器内数据库路径

TIMESTAMP=$(date +%Y%m%d-%H%M%S)
BACKUP_FILE="${BACKUP_DIR}/yilian_cet.db.bak-${TIMESTAMP}"

mkdir -p "${BACKUP_DIR}"

echo "[$(date '+%F %T')] 开始备份..."

# 1) 完整性校验（只读，不中断服务）
if ! docker exec "${CONTAINER}" python -c \
    "import sqlite3; r=sqlite3.connect('${DB_IN_CONTAINER}').execute('PRAGMA integrity_check;').fetchone(); raise SystemExit(0 if r[0]=='ok' else 1)"; then
    echo "[错误] 数据库完整性校验失败，取消备份" >&2
    exit 1
fi

# 2) 复制数据库到宿主机备份目录
docker cp "${CONTAINER}:${DB_IN_CONTAINER}" "${BACKUP_FILE}"

echo "[完成] 已备份 -> ${BACKUP_FILE} ($(du -h "${BACKUP_FILE}" | cut -f1))"

# 3) 清理过期备份，只保留最近 KEEP_COUNT 份
ls -1t "${BACKUP_DIR}"/yilian_cet.db.bak-* 2>/dev/null | tail -n +$((KEEP_COUNT + 1)) | while read -r old; do
    echo "[清理] 删除过期备份：${old}"
    rm -f "${old}"
done

echo "[$(date '+%F %T')] 备份任务结束"
