import mobigen
from mobigen.logger.logger import get_logger


class Statistics:
    def __init__(self):
        self.read_news = 0
        self.skip_news_already_processed = 0
        self.keyword_extracted_news = 0
        self.no_have_content_news = 0
        self.err_keyword_extracted_news = 0
        self.embedding_news = 0
        self.err_embedding_news = 0
        self.saved_news = 0
        self.err_saved_news = 0


class StatisticsService:
    def __init__(self):
        self.logger = get_logger(__name__)
        self.statistics = Statistics()

    def add_read_news(self, count: int):
        self.statistics.read_news += count

    def add_skip_news_already_processed(self):
        self.statistics.skip_news_already_processed += 1

    def add_keyword_extracted_news(self):
        self.statistics.keyword_extracted_news += 1

    def add_no_have_content_news(self):
        self.statistics.no_have_content_news += 1

    def add_err_keyword_extracted_news(self):
        self.statistics.err_keyword_extracted_news += 1

    def add_embedding_news(self):
        self.statistics.embedding_news += 1

    def add_err_embedding_news(self):
        self.statistics.err_embedding_news += 1

    def add_saved_news(self):
        self.statistics.saved_news += 1

    def add_err_saved_news(self):
        self.statistics.err_saved_news += 1

    def get_statistics(self):
        return self.statistics

    def print_statistics(self):
        self.logger.info(f"--------------------------------")
        self.logger.info(f"Read news: {self.statistics.read_news}")
        self.logger.info(f"Keyword extracted news: {self.statistics.keyword_extracted_news}")
        self.logger.info(f"Embedding news: {self.statistics.embedding_news}")
        self.logger.info(f"Saved news: {self.statistics.saved_news}")
        self.logger.info(f"--------------------------------")
        self.logger.info(
            f"Skip news already processed: {self.statistics.skip_news_already_processed}"
        )
        self.logger.info(
            f"Error keyword extracted news: {self.statistics.err_keyword_extracted_news}"
        )
        self.logger.info(f"No have content news: {self.statistics.no_have_content_news}")
        self.logger.info(f"Error embedding news: {self.statistics.err_embedding_news}")
        self.logger.info(f"Error saved news: {self.statistics.err_saved_news}")
