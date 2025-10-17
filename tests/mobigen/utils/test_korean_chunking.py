"""
한국어 텍스트 청킹 기능 테스트
"""

import unittest

import pytest

from mobigen.utils.util import (
    MAX_TOKENS_PER_CHUNK,
    chunk_korean_text,
    chunk_paragraphs,
    get_token_count,
    split_korean_paragraphs,
    split_korean_sentences,
    tokenize,
)


class TestKoreanChunking:
    """한국어 청킹 기능 테스트 클래스"""

    def test_tokenize(self):
        """토큰화 기능 테스트"""
        text = "안녕하세요. 반갑습니다."
        tokens = tokenize(text)
        assert isinstance(tokens, list)
        assert len(tokens) > 0

        # 빈 텍스트 테스트
        empty_tokens = tokenize("")
        assert empty_tokens == []

    def test_split_korean_sentences(self):
        """한국어 문장 분할 테스트"""
        text = "첫 번째 문장입니다. 두 번째 문장입니다! 세 번째 문장입니다?"
        sentences = split_korean_sentences(text)

        assert len(sentences) == 3
        assert "첫 번째 문장입니다" in sentences[0]
        assert "두 번째 문장입니다" in sentences[1]
        assert "세 번째 문장입니다" in sentences[2]

        # 빈 텍스트 테스트
        empty_sentences = split_korean_sentences("")
        assert empty_sentences == []

    def test_split_korean_paragraphs(self):
        """한국어 문단 분할 테스트"""
        text = """
        첫 번째 문단입니다.
        이 문단은 여러 문장으로 구성되어 있습니다.
        
        두 번째 문단입니다.
        이것도 여러 문장이 있습니다.
        
        세 번째 문단입니다.
        """

        paragraphs = split_korean_paragraphs(text)
        assert len(paragraphs) == 3
        assert "첫 번째 문단입니다" in paragraphs[0]
        assert "두 번째 문단입니다" in paragraphs[1]
        assert "세 번째 문단입니다" in paragraphs[2]

        # 빈 텍스트 테스트
        empty_paragraphs = split_korean_paragraphs("")
        assert empty_paragraphs == []

    def test_chunk_paragraphs(self):
        """문단 청킹 테스트"""
        paragraphs = ["짧은 문단 1", "짧은 문단 2", "짧은 문단 3"]

        chunks = chunk_paragraphs(paragraphs, max_tokens=10)
        assert len(chunks) > 0
        assert all(isinstance(chunk, str) for chunk in chunks)

        # 빈 문단 리스트 테스트
        empty_chunks = chunk_paragraphs([])
        assert empty_chunks == []

    def test_chunk_korean_text(self):
        """한국어 텍스트 청킹 통합 테스트"""
        text = """
        인공지능 기술이 빠르게 발전하고 있습니다. 
        특히 자연어 처리 분야에서는 놀라운 성과를 보이고 있습니다.
        
        머신러닝과 딥러닝 기술이 핵심입니다.
        이러한 기술들은 다양한 산업 분야에 적용되고 있습니다.
        
        앞으로의 발전 방향은 더욱 흥미로울 것 같습니다.
        """

        chunks = chunk_korean_text(text, max_tokens=50)
        assert len(chunks) > 0
        assert all(isinstance(chunk, str) for chunk in chunks)

        # 각 청크의 토큰 수 확인 (1토큰 여유를 둠)
        for chunk in chunks:
            token_count = get_token_count(chunk)
            assert token_count <= 51  # 1토큰 여유

        # 빈 텍스트 테스트
        empty_chunks = chunk_korean_text("")
        assert empty_chunks == []

    def test_get_token_count(self):
        """토큰 수 계산 테스트"""
        text = "안녕하세요. 반갑습니다."
        token_count = get_token_count(text)
        assert isinstance(token_count, int)
        assert token_count > 0

        # 빈 텍스트 테스트
        empty_count = get_token_count("")
        assert empty_count == 0

    def test_long_paragraph_handling(self):
        """긴 문단 처리 테스트"""
        # 매우 긴 문단 생성 (2000자 이상)
        long_text = "이것은 매우 긴 문단입니다. " * 100

        paragraphs = split_korean_paragraphs(long_text)
        assert len(paragraphs) > 0

        # 문장 단위로 분할되었는지 확인
        for para in paragraphs:
            assert len(para) <= 2000

    def test_special_characters(self):
        """특수문자 처리 테스트"""
        text = "안녕하세요! 반갑습니다? 정말 좋습니다."
        sentences = split_korean_sentences(text)
        assert len(sentences) == 3

        # 각 문장이 올바르게 분할되었는지 확인
        assert "안녕하세요" in sentences[0]
        assert "반갑습니다" in sentences[1]
        assert "정말 좋습니다" in sentences[2]

    def test_whitespace_handling(self):
        """공백 처리 테스트"""
        text = "   첫 번째 문단   \n\n   두 번째 문단   \n\n   세 번째 문단   "
        paragraphs = split_korean_paragraphs(text)

        # 공백이 제거되었는지 확인
        for para in paragraphs:
            assert not para.startswith(" ")
            assert not para.endswith(" ")

    def test_max_tokens_limit(self):
        """최대 토큰 수 제한 테스트"""
        # 토큰 수가 많은 텍스트 생성
        text = "이것은 토큰 수가 많은 텍스트입니다. " * 50

        chunks = chunk_korean_text(text, max_tokens=20)

        # 각 청크의 토큰 수가 제한을 초과하지 않는지 확인
        for chunk in chunks:
            token_count = get_token_count(chunk)
            assert token_count <= 20
