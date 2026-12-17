"""密码哈希与校验工具"""

from passlib.context import CryptContext


pwd_context = CryptContext(
    schemes=['bcrypt'],
    deprecated='auto',
)


def hash_password(password: str) -> str:
    """对明文密码进行 bcrypt 哈希"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """校验明文密码与哈希密码是否匹配"""
    return pwd_context.verify(plain_password, hashed_password)
