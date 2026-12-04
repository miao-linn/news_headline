from fastapi import FastAPI, HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from utils.exception import general_exception_handler, http_exception_handler, integrity_error_handler, sqlalchemy_error_handler


def register_exception_handlers(app: FastAPI):
    # 具体在前, 抽象在后
    app.add_exception_handler(HTTPException, http_exception_handler)        # 业务
    app.add_exception_handler(IntegrityError, integrity_error_handler)      # 数据完整性约束
    app.add_exception_handler(SQLAlchemyError, sqlalchemy_error_handler)    # SQLAlchemy 数据库
    app.add_exception_handler(Exception, general_exception_handler)         # 通用
