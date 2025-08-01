from llm_client import LLMClient
from templates import load_template

"""
flashcard.py
根據分析結果、指定面向/子面向/模板，自動生成 Flashcard JSON
"""

class FlashcardGenerator:
    def __init__(self):
        self.client = LLMClient()

    def generate(self, dimension: str, sub_dimension: str, template_name: str, knowledge: dict ,reference_card: dict = None) -> dict:
        """
        依據面向、子面向、模板名稱與知識內容，自動產生一張 flashcard
        - dimension: 'vocab', 'grammar', 'sentence', ...
        - sub_dimension: 'A', 'B', ...（對應你的子資料夾）
        - template_name: 'spelling', 'meaning', ...（對應你的模板檔案）
        - knowledge: analyzer.py 輸出、已補齊的語言特徵 dict

        回傳：
        {
            "front": "卡片正面內容",
            "back": "卡片背面內容",
            "meta": {
                "dimension": ...,
                "sub_dimension": ...,
                "template_name": ...,
                "knowledge": ...
            }
        }
        """
        #print(knowledge)
        # 取得對應題型的 prompt 模板
        template = load_template(dimension, sub_dimension, template_name)
        # 利用知識 dict 動態填入 prompt
        prompt = template.replace("{keyword}", knowledge.get('keyword', ''))

        system_msg = "你是一位專業幫助台灣繁體中文學生的英文學習卡設計師"
    
        # 如果有參考卡片，組合提示
        if reference_card:
            ref_front = reference_card.get("front", "")
            system_msg += "，這段落的內容 是產生這張卡的段落相關資訊：\n{}".format(ref_front)
        # 呼叫 LLM 生成卡片內容
        messages = [
            {"role": "system", "content": system_msg},
            {"role": "user", "content": prompt}
        ]
        result = self.client.chat(messages, temperature=1.0)

        # 預設題型模板用【Front】...【Back】...分割
        front, back = self._parse_card(result)

        return {
            "front": front,
            "back": back,
            "meta": {
                "dimension": dimension,
                "sub_dimension": sub_dimension,
                "template_name": template_name,
                "knowledge": knowledge
            }
        }

    def _parse_card(self, content: str):
        """
        解析 LLM 輸出，切分 Front/Back 內容
        預設模板格式：【Front】...【Back】...
        """
        import re
        match = re.search(r"【Front 面】(.*?)【Back 面】(.*)", content, re.DOTALL)
        if match:
            front = match.group(1).strip()
            back = match.group(2).strip()
        else:
            # 若格式不符，全部放 front，back 留空
            front = content.strip()
            back = ""
        return front, back
    

import random
# 範例用法
if __name__ == "__main__":
    # 你可以直接用 analyzer.py 補齊後的 dict 當作 knowledge
    analyzed = {
        "vocab": ['menu', 'drink', 'server', 'table', 'bill', 'dish', 'reservation', 'tip', 'appetizer', 'main course'],
        "grammar": ['how to + V', 'verb + 主詞', '名詞所有格'],
        "sentence": ['How do I order food in English at a restaurant?'],
        "topic": ['點餐'],
        "situation": ['在餐廳用餐']
    }
    keyword = random.choice(analyzed['topic'])
    gen = FlashcardGenerator()
    card = gen.generate('topic', 'A', '1', {'keyword': keyword})
    card1 = gen.generate('topic', 'B', '1', {'keyword': keyword}, reference_card=card)
    card2 = gen.generate('topic', 'C', '1', {'keyword': keyword}, reference_card=card)
    print("Front:\n", card["front"])
    print("Back:\n", card["back"])
    print("\ncard1:\n")
    print("Front:\n", card1["front"])
    print("Back:\n", card1["back"])
    print("\ncard2:\n")
    print("Front:\n", card2["front"])
    print("Back:\n", card2["back"])
