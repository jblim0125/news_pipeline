from typing import List

from mobigen.entity.news_article_chunk import NewsArticleChunk
from mobigen.entity.original_data import OriginalData
from mobigen.logger.logger import get_logger
from mobigen.models.embedding import EmbeddingRequest
from mobigen.models.keyword_extract import KeywordExtract
from mobigen.repository.news_article_repo import NewsArticleChunkRepository
from mobigen.repository.original_data_repo import OriginalDataRepository
from mobigen.services.openai_service import OpenAIService
from mobigen.services.statistics import StatisticsService


class PipelineService:
    def __init__(
        self,
        original_data_repository: OriginalDataRepository,
        news_article_chunk_repository: NewsArticleChunkRepository,
        openai_service: OpenAIService,
    ):
        self.original_data_repository = original_data_repository
        self.news_article_chunk_repository = news_article_chunk_repository
        self.openai_service = openai_service
        self.logger = get_logger(__name__)
        self.statistics_service = StatisticsService()

    def run(self):
        # 1. 원본 데이터 조회
        offset = 0
        limit = 100
        while True:
            self.logger.info(f"원본 데이터 조회: offset={offset}, limit={limit}")
            original_data = self.original_data_repository.get_by_offset_and_limit(offset, limit)
            offset += limit
            if original_data:
                self.statistics_service.add_read_news(len(original_data))
                self.logger.info(f"원본 데이터 조회 결과: {len(original_data)}개")
                self.process_original_data(original_data)
            else:
                break

        self.statistics_service.print_statistics()

    def process_original_data(self, original_data: List[OriginalData]):
        for data in original_data:
            # skip if already processed
            if self.news_article_chunk_repository.get_by_article_id(data.id):
                self.logger.info(f"SKIP: 뉴스 기사 ID:{data.id}, 제목:{data.title} : 이미 처리됨")
                self.statistics_service.add_skip_news_already_processed()
                continue

            # 본문 데이터 결정: contents가 있으면 contents, 없으면 title 사용
            content_for_processing = data.contents
            if data.contents is None or data.contents == "":
                self.logger.warning(
                    f"본문 없음 - 제목으로 처리: 뉴스 기사 ID:{data.id}, 제목:{data.title}"
                )
                content_for_processing = data.title
                self.statistics_service.add_no_have_content_news()

            # 키워드 추출 (제목과 본문 또는 제목 사용)
            analysis_result = self.openai_service.extract_entities(
                data.title, content_for_processing
            )

            # 키워드 추출 실패 확인 (API 에러 또는 빈 결과)
            if analysis_result is None or analysis_result.get_keyword_count() == 0:
                error_type = "API 에러" if analysis_result is None else "키워드 추출 결과 없음"
                self.logger.error(
                    f"키워드 추출 실패 ({error_type}) - 뉴스 ID: {data.id}, 제목: {data.title}"
                )
                self.statistics_service.add_err_keyword_extracted_news()
                continue

            self.logger.debug(f"키워드 추출 결과: {analysis_result}")
            self.statistics_service.add_keyword_extracted_news()

            # 임베딩 처리 (본문 또는 제목 사용)
            embedding_results = self.openai_service.embed(
                [EmbeddingRequest(data_id=str(data.id), data_content=content_for_processing)]
            )
            if len(embedding_results) == 0:
                self.logger.error(f"임베딩 처리 실패 - 뉴스 ID: {data.id}, 제목: {data.title}")
                self.statistics_service.add_err_embedding_news()
                continue

            self.logger.debug(
                f"문단 및 청크 단위 임베딩 처리 결과 청크 수: {len(embedding_results)}"
            )
            self.statistics_service.add_embedding_news()

            for embedding_result in embedding_results:
                # 뉴스 기사 청크 생성
                news_article_chunk = NewsArticleChunk(
                    article_id=data.id,
                    chunk_index=embedding_result.chunk_id,
                    title=data.title,
                    content=embedding_result.chunk_content,
                    embedding=embedding_result.embedding,
                    keywords=analysis_result.to_openai_format(),
                    source=data.publisher,
                    published_at=data.published_date,
                )
                chunk_data = self.news_article_chunk_repository.create(news_article_chunk)
                self.logger.info(
                    f"뉴스 기사: 아이디:{data.id} 제목:{data.title} 청크 Idx:{embedding_result.chunk_id} 청크 ID:{chunk_data.chunk_id} 저장(생성) 성공"
                )
                self.statistics_service.add_saved_news()
