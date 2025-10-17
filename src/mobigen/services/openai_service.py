"""
OpenAI 를 이용한 서비스 클래스
"""

import json
from typing import Dict, List

from openai import OpenAI

from mobigen.configuration.config import OpenAIConfig
from mobigen.logger.logger import get_logger
from mobigen.models.embedding import EmbeddingRequest, EmbeddingResult
from mobigen.models.keyword_extract import KeywordExtract
from mobigen.utils.util import chunk_korean_text, tokenizer


class OpenAIService:
    """
    OpenAI 를 이용한 서비스 클래스
    """

    def __init__(self, config: OpenAIConfig):
        self.config = config
        self.client = OpenAI(api_key=config.api_key)
        self.logger = get_logger(__name__)

    def extract_entities(self, title: str, content: str) -> KeywordExtract:
        """
        뉴스 데이터로부터 엔티티(키워드) 추출
        """
        prompt = """
당신은 자동차 뉴스 검색엔진을 위한 키워드 추출 전문가입니다. 
주어진 뉴스의 제목과 본문에서 자동차 관련 검색에 유용한 키워드들을 체계적으로 추출해주세요.

추출 기준:
1. 인물: 언급된 인물의 이름 (정치인, 기업인, 연예인, 전문가 등)
2. 조직: 회사명, 정부기관, 단체, 국가명 등
3. 장소: 도시, 지역, 국가, 건물명 등
4. 제품/서비스: 상품명, 브랜드명, 서비스명 등
5. 이벤트: 사건명, 행사명, 날짜 등
6. 주제: 핵심 주제, 분야, 카테고리 등
7. 기술: 기술명, 용어, 개념 등

출력 형식:
- 각 카테고리별로 최대 10개까지 추출
- 인물의 경우 기자로 판단되는 경우 제외
- 중복 제거
- 검색에 유용한 구체적이고 명확한 키워드만 추출
- 일반적인 단어나 불필요한 조사, 어미는 제외
- JSON 형식으로 출력

예시:
{
  "인물": ["김철수", "이영희", "홍길동"],
  "조직": ["현대자동차", "기아자동차", "현대모비스", "정부", "국토교통부", "한국자동차연구원"],
  "장소": ["서울", "강남구", "울산", "코엑스"],
  "제품/서비스": ["현대차", "소나타", "모닝", "디젤", "하이브리드", "팰리세이드"],
  "이벤트": ["한미무역관세", "환율변동", "현대차 전시회", "올해의차", "신차 출시"],
  "기술": ["자율주행", "전기차", "배터리", "자동차 전자 시스템"]
}
"""

        try:
            response = self.client.chat.completions.create(
                model=self.config.chat_model,
                messages=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": f"제목: {title}\n\n본문: {content}"},
                ],
                response_format={"type": "json_object"},
                temperature=0.2,  # 일관성 있는 결과를 위해 낮은 temperature
            )

            response_content = response.choices[0].message.content
            response_data = json.loads(response_content)

            # KeywordExtract 객체로 변환하여 반환
            return KeywordExtract.from_openai_response(response_data)

        except Exception as e:
            self.logger.error(f"키워드 추출 실패: {e}")
            # 빈 KeywordExtract 객체 반환
            return KeywordExtract()

    def embed(self, input: List[EmbeddingRequest]) -> List[EmbeddingResult]:
        """
        input: 임베딩 요청 리스트
        return: 임베딩 결과 리스트 (순서 동일)
        """
        # 각 텍스트를 토큰 제한에 맞게 청킹
        safe_texts = []
        embedding_results = []

        for i, request in enumerate(input):
            if request.data_content is None or request.data_content == "":
                continue
            token_count = len(tokenizer.encode(request.data_content))

            if token_count <= self.config.chunk_token:
                safe_texts.append(request.data_content)
                embedding_results.append(
                    EmbeddingResult(
                        data_id=request.data_id,
                        chunk_id=0,
                        chunk_content=request.data_content,
                        embedding=None,
                    )
                )
                self.logger.info(f"News[{request.data_id}] 1개 청크")
            else:
                # 토큰 제한 초과 시 청킹
                chunks = chunk_korean_text(request.data_content, max_tokens=self.config.chunk_token)
                for j, chunk in enumerate(chunks):
                    safe_texts.append(chunk)
                    embedding_results.append(
                        EmbeddingResult(
                            data_id=request.data_id, chunk_id=j, chunk_content=chunk, embedding=None
                        )
                    )
                self.logger.info(f"News[{request.data_id}] {len(chunks)}개 청크")

        # 배치 단위로 임베딩 처리
        for i in range(0, len(safe_texts), self.config.embedding_batch_size):
            batch = safe_texts[i : i + self.config.embedding_batch_size]

            try:
                resp = self.client.embeddings.create(model=self.config.embedding_model, input=batch)
                batch_embeddings = [item.embedding for item in resp.data]
                for j, embedding in enumerate(batch_embeddings):
                    embedding_results[i + j].embedding = embedding

            except Exception as e:
                self.logger.error(f"임베딩 처리 실패 : {e}")
                raise

        return embedding_results
