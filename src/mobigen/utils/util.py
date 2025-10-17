"""
Utility functions for the News Data Pipeline application.
"""

import re
from typing import List

import tiktoken

# GPT-4o 기준 토크나이저
tokenizer = tiktoken.get_encoding("cl100k_base")
MAX_TOKENS_PER_CHUNK = 512


def tokenize(text: str) -> List[int]:
    """
    텍스트를 토큰으로 변환합니다.

        text: 토큰화할 텍스트

    Returns:
        토큰 ID 리스트
    """
    return tokenizer.encode(text)


def split_korean_paragraphs(text: str) -> List[str]:
    """
    한국어 텍스트를 문단 단위로 분할합니다.

    Args:
        text: 분할할 한국어 텍스트

    Returns:
        문단 리스트
    """
    if not text or not text.strip():
        return []

    # 문단 구분자로 분할 (빈 줄, 줄바꿈 등)
    paragraphs = re.split(r"\n\s*\n", text.strip())

    # 각 문단의 앞뒤 공백 제거 및 빈 문단 제거
    paragraphs = [para.strip() for para in paragraphs if para.strip()]

    # 문단이 너무 길면 문장 단위로 추가 분할
    refined_paragraphs = []
    for para in paragraphs:
        if len(para) > 2000:  # 너무 긴 문단은 문장 단위로 분할
            sentences = split_korean_sentences(para)
            refined_paragraphs.extend(sentences)
        else:
            refined_paragraphs.append(para)

    return refined_paragraphs


def split_korean_sentences(text: str) -> List[str]:
    """
    한국어 텍스트를 문장 단위로 분할합니다.

    Args:
        text: 분할할 한국어 텍스트

    Returns:
        문장 리스트
    """
    if not text or not text.strip():
        return []

    # 한국어 문장 종료 패턴 (마침표, 느낌표, 물음표)
    sentence_endings = r"[.!?]+\s*"
    sentences = re.split(sentence_endings, text.strip())

    # 빈 문장 제거 및 공백 정리
    sentences = [sent.strip() for sent in sentences if sent.strip()]

    return sentences


def chunk_paragraphs(paragraphs: List[str], max_tokens: int = MAX_TOKENS_PER_CHUNK) -> List[str]:
    """
    문단 리스트를 토큰 수 제한에 맞춰 청크로 분할합니다.

    Args:
        paragraphs: 문단 리스트
        max_tokens: 청크당 최대 토큰 수

    Returns:
        청크 리스트
    """
    if not paragraphs:
        return []

    chunks = []
    current_chunk = []
    current_token_count = 0

    for para in paragraphs:
        para_tokens = tokenize(para)
        para_token_count = len(para_tokens)

        # 개별 문단이 토큰 제한을 초과하는 경우 문장 단위로 분할
        if para_token_count > max_tokens:
            # 현재 청크가 비어있지 않으면 저장
            if current_chunk:
                chunks.append(" ".join(current_chunk))
                print(f"청크 생성 완료: {current_token_count} 토큰")
                current_chunk = []
                current_token_count = 0

            # 긴 문단을 문장 단위로 분할하여 처리
            sentences = split_korean_sentences(para)
            for sentence in sentences:
                sentence_tokens = tokenize(sentence)
                sentence_token_count = len(sentence_tokens)

                if current_token_count + sentence_token_count > max_tokens:
                    if current_chunk:
                        chunks.append(" ".join(current_chunk))
                        print(f"청크 생성 완료: {current_token_count} 토큰")
                    current_chunk = [sentence]
                    current_token_count = sentence_token_count
                else:
                    current_chunk.append(sentence)
                    current_token_count += sentence_token_count
        else:
            # 현재 청크에 추가했을 때 토큰 수가 초과하는 경우
            if current_token_count + para_token_count > max_tokens:
                # 현재 청크가 비어있지 않으면 저장
                if current_chunk:
                    chunks.append(" ".join(current_chunk))
                    print(f"청크 생성 완료: {current_token_count} 토큰")

                # 새로운 청크 시작
                current_chunk = [para]
                current_token_count = para_token_count
            else:
                # 현재 청크에 문단 추가
                current_chunk.append(para)
                current_token_count += para_token_count

    # 마지막 청크 처리
    if current_chunk:
        chunks.append(" ".join(current_chunk))
        print(f"마지막 청크 생성 완료: {current_token_count} 토큰")

    print(f"총 {len(chunks)}개의 청크로 분할 완료")
    return chunks


def chunk_korean_text(text: str, max_tokens: int = MAX_TOKENS_PER_CHUNK) -> List[str]:
    """
    한국어 텍스트를 문단 단위로 청킹합니다.

    Args:
        text: 청킹할 한국어 텍스트
        max_tokens: 청크당 최대 토큰 수

    Returns:
        청크 리스트
    """
    if not text or not text.strip():
        print("빈 텍스트가 입력되었습니다.")
        return []

    print(f"한국어 텍스트 청킹 시작: {len(text)} 문자")

    # 1단계: 문단 단위로 분할
    paragraphs = split_korean_paragraphs(text)
    print(f"문단 분할 완료: {len(paragraphs)}개 문단")

    # 2단계: 토큰 수 제한에 맞춰 청킹
    chunks = chunk_paragraphs(paragraphs, max_tokens)

    # 3단계: 청크 정보 로깅
    for i, chunk in enumerate(chunks):
        chunk_tokens = len(tokenize(chunk))
        print(f"청크 {i+1}: {chunk_tokens} 토큰, {len(chunk)} 문자")

    return chunks


def get_token_count(text: str) -> int:
    """
    텍스트의 토큰 수를 반환합니다.

    Args:
        text: 토큰 수를 계산할 텍스트

    Returns:
        토큰 수
    """
    return len(tokenize(text))
