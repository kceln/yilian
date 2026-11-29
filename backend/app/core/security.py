"""密码哈希与管理员认证相关工具。

只使用 Python 标准库（`hashlib` / `secrets` / `hmac`），不引入额外依赖。
密码一律 PBKDF2-SHA256 加盐哈希存储，**绝不存明文**；校验用恒定时间比较，
避免时序侧信道泄露。
"""

from __future__ import annotations

import hashlib
import hmac
import secrets

# PBKDF2 迭代次数与派生长度。2026 年 OWASP 建议 SHA256 至少 600k 次；
# 开发环境取一个兼顾安全与性能的值，生产可调高。
PBKDF2_ITERATIONS = 260_000
SALT_BYTES = 16
KEY_BYTES = 32


def hash_password(password: str) -> str:
    """生成 ``pbkdf2_sha256$<iterations>$<salt_hex>$<hash_hex>`` 格式的密码哈希。"""
    salt = secrets.token_bytes(SALT_BYTES)
    derived = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS, dklen=KEY_BYTES
    )
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt.hex()}${derived.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """校验明文密码是否匹配存储的哈希（恒定时间比较）。"""
    try:
        algorithm, iterations_s, salt_hex, hash_hex = stored_hash.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        iterations = int(iterations_s)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
    except (ValueError, TypeError):
        return False
    derived = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, iterations, dklen=len(expected)
    )
    return hmac.compare_digest(derived, expected)
