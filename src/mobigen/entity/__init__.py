"""
데이터베이스 엔티티 모듈
"""

from sqlalchemy.ext.declarative import declarative_base

# 공통 Base 클래스
Base = declarative_base()

# 엔티티들을 import
from .news_article_chunk import NewsArticleChunk
from .original_data import OriginalData

__all__ = ["Base", "NewsArticleChunk", "OriginalData"]
