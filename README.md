# News Data Pipeline Application

뉴스 데이터 파이프라인 애플리케이션입니다.

## 기능

- 뉴스 데이터 수집 및 처리
- PostgreSQL 데이터베이스 연동 (psycopg2 + SQLAlchemy ORM)
- OpenAI API를 통한 텍스트 임베딩 생성
- PostgreSQL의 full-text search 및 vector similarity search 지원

## 설치

```bash
# 의존성 설치
pip install -e .

# 또는 개발 의존성 포함
pip install -e ".[dev]"
```

## 데이터베이스 설정

### PostgreSQL 확장 설치

```sql
-- pgvector 확장 설치 (임베딩 검색용)
CREATE EXTENSION IF NOT EXISTS vector;

-- full-text search용 확장
CREATE EXTENSION IF NOT EXISTS pg_trgm;
```

## SQLAlchemy ORM 사용법

### 엔티티 모델

프로젝트에는 다음과 같은 SQLAlchemy ORM 엔티티들이 정의되어 있습니다:

- `NewsArticleChunk`: 뉴스 기사 청크 테이블 (임베딩 및 full-text search 지원)
- `OriginalData`: 원본 데이터 테이블

### 기본 사용법

```python
from mobigen.configuration.config import DatabaseConfig
from mobigen.repository.news_data_repository import NewsDataRepository
import datetime

# 데이터베이스 설정
config = DatabaseConfig(...)
repo = NewsDataRepository(config, use_orm=True)

# 뉴스 기사 생성
article = repo.create_news_article(
    title="AI 기술의 발전",
    url="https://example.com/ai-news",
    publisher="테크뉴스",
    published_at=datetime.datetime.now(),
    reporter="김기자",
    summary="AI 기술 동향"
)

# 기사 조회
found_article = repo.get_news_article_by_id(article.article_id)

# 기사 검색
search_results = repo.search_news_articles(
    title="AI",
    publisher="테크뉴스",
    limit=10
)

# 청크 생성
chunk = repo.create_news_article_chunk(
    article_id=article.article_id,
    chunk_index=0,
    title="AI 개요",
    content="인공지능 기술에 대한 내용...",
    keywords=["AI", "인공지능"],
    embedding="[0.1, 0.2, 0.3, ...]",  # 1536차원 벡터
    published_at=article.published_at
)

# 텍스트 검색 (PostgreSQL full-text search)
text_results = repo.search_chunks_by_text("인공지능", limit=5)

# 임베딩 유사도 검색
embedding_results = repo.search_chunks_by_embedding_similarity(
    "[0.1, 0.2, 0.3, ...]", 
    limit=5, 
    threshold=0.7
)
```

### 고급 기능

#### 1. Full-Text Search
PostgreSQL의 `tsvector`와 `tsquery`를 사용한 고성능 텍스트 검색:

```python
# search_tsv 컬럼이 자동으로 생성되어 full-text search 지원
results = repo.search_chunks_by_text("검색어", limit=10)
```

#### 2. Vector Similarity Search
pgvector 확장을 사용한 임베딩 유사도 검색:

```python
# 코사인 유사도 기반 검색
similar_chunks = repo.search_chunks_by_embedding_similarity(
    embedding_vector, 
    threshold=0.8
)
```

#### 3. 관계형 쿼리
SQLAlchemy의 relationship을 통한 관련 데이터 조회:

```python
# 기사와 관련된 모든 청크 조회
chunks = repo.get_chunks_by_article_id(article_id)

# 또는 직접 ORM 사용
with repo.session_manager.get_session_context() as session:
    article = session.query(NewsArticle).filter(
        NewsArticle.article_id == article_id
    ).first()
    
    # 관계를 통한 청크 조회
    chunks = article.chunks
```

### 세션 관리

```python
from mobigen.repository.sqlalchemy_session import get_session_context

# 컨텍스트 매니저를 사용한 세션 관리
with get_session_context() as session:
    # 데이터베이스 작업
    article = session.query(NewsArticle).first()
    # 자동으로 커밋/롤백 처리
```

## 예제 실행

```bash
# ORM 사용 예제 실행
python src/mobigen/examples/orm_usage_example.py
```

## 기존 psycopg2 호환성

기존 코드와의 호환성을 위해 psycopg2 모드도 지원합니다:

```python
# psycopg2 모드로 리포지토리 생성
repo = NewsDataRepository(config, use_orm=False)

# 기존 방식으로 쿼리 실행
results = repo.execute_query("SELECT * FROM news_articles", fetch=True)
```

## 설정

`config/config.yml` 파일에서 데이터베이스 설정을 관리합니다:

```yaml
database:
  type: postgresql
  host: localhost
  port: 5432
  database: news_db
  user: postgres
  password: password
  schema: public
```
