import os

"""
config.py
存放全域常量、模型名稱、資料夾路徑、六大面向定義、退役門檻
"""

# OpenAI API Key（請改成自己的金鑰）
OPENAI_API_KEY = "OpenAI API Key（請改成自己的金鑰）"

# 使用的 LLM 模型名稱
MODEL_NAME = "gpt-4.1"  # 或 "gpt-4" 等

# Prompt 範本根目錄
PROMPT_ROOT = os.path.join(os.path.dirname(__file__), "prompts")


DIMENSIONS = [
    "vocab",
    "grammar",
    "sentence",
    "paragraph",
    "situation",
    "topic"
]

RETIRE_THRESHOLD = 0.8 
MIN_SEEN = 2           

