from typing import Annotated, List, Optional

from pydantic import BaseModel, Field


class KeywordExtract(BaseModel):
    """
    OpenAI 서비스의 extract_entities 메서드 결과를 위한 데이터 모델
    """

    # 인물: 언급된 인물의 이름 (정치인, 기업인, 연예인, 전문가 등)
    people: Annotated[List[str], Field(default_factory=list, description="인물 키워드 목록")]

    # 조직: 회사명, 정부기관, 단체, 국가명 등
    organizations: Annotated[List[str], Field(default_factory=list, description="조직 키워드 목록")]

    # 장소: 도시, 지역, 국가, 건물명 등
    locations: Annotated[List[str], Field(default_factory=list, description="장소 키워드 목록")]

    # 제품/서비스: 상품명, 브랜드명, 서비스명 등
    products_services: Annotated[
        List[str], Field(default_factory=list, description="제품/서비스 키워드 목록")
    ]

    # 이벤트: 사건명, 행사명, 날짜 등
    events: Annotated[List[str], Field(default_factory=list, description="이벤트 키워드 목록")]

    # 주제: 핵심 주제, 분야, 카테고리 등
    topics: Annotated[List[str], Field(default_factory=list, description="주제 키워드 목록")]

    # 기술: 기술명, 용어, 개념 등
    technologies: Annotated[List[str], Field(default_factory=list, description="기술 키워드 목록")]

    @classmethod
    def from_openai_response(cls, response_data: dict) -> "KeywordExtract":
        """
        OpenAI API 응답 딕셔너리를 KeywordExtract 객체로 변환

        Args:
            response_data: OpenAI API에서 반환된 딕셔너리

        Returns:
            KeywordExtract 객체
        """
        # 한국어 키를 영어 키로 매핑
        key_mapping = {
            "인물": "people",
            "조직": "organizations",
            "장소": "locations",
            "제품/서비스": "products_services",
            "이벤트": "events",
            "주제": "topics",
            "기술": "technologies",
        }

        # 매핑된 데이터로 객체 생성
        mapped_data = {}
        for korean_key, english_key in key_mapping.items():
            mapped_data[english_key] = response_data.get(korean_key, [])

        return cls(**mapped_data)

    def to_openai_format(self) -> dict:
        """
        OpenAI API 형식의 딕셔너리로 변환

        Returns:
            OpenAI API 형식의 딕셔너리
        """
        return {
            "인물": self.people,
            "조직": self.organizations,
            "장소": self.locations,
            "제품/서비스": self.products_services,
            "이벤트": self.events,
            "주제": self.topics,
            "기술": self.technologies,
        }

    def get_all_keywords(self) -> List[str]:
        """
        모든 카테고리의 키워드를 하나의 리스트로 반환

        Returns:
            모든 키워드의 리스트
        """
        all_keywords = []
        all_keywords.extend(self.people)
        all_keywords.extend(self.organizations)
        all_keywords.extend(self.locations)
        all_keywords.extend(self.products_services)
        all_keywords.extend(self.events)
        all_keywords.extend(self.topics)
        all_keywords.extend(self.technologies)
        return all_keywords

    def get_keyword_count(self) -> int:
        """
        전체 키워드 개수를 반환

        Returns:
            전체 키워드 개수
        """
        return len(self.get_all_keywords())

    def get_category_counts(self) -> dict:
        """
        카테고리별 키워드 개수를 반환

        Returns:
            카테고리별 키워드 개수 딕셔너리
        """
        return {
            "인물": len(self.people),
            "조직": len(self.organizations),
            "장소": len(self.locations),
            "제품/서비스": len(self.products_services),
            "이벤트": len(self.events),
            "주제": len(self.topics),
            "기술": len(self.technologies),
        }
