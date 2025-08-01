from llm_client import LLMClient
from templates import load_template
import json
import re

def extract_json(text):
    pattern = r"```(?:json)?\s*(.*?)```"
    match = re.search(pattern, text, re.DOTALL)
    if match:
        return match.group(1)
    return text

def analyze_learning_domain(text: str) -> dict:
    """
    分析用戶輸入，識別學習領域並生成相關學習內容
    例如：「我要學習多益」-> 生成多益相關的詞彙、文法等
    """
    client = LLMClient()
    
    # 第一步：識別學習領域
    domain_prompt = f"""
請分析用戶的學習需求，識別學習領域並生成該領域的核心學習內容。

用戶輸入：{text}

請根據以下規則分析：
1. 如果是考試準備（如多益、托福、雅思、英檢等），生成該考試的核心詞彙和文法重點
2. 如果是主題學習（如商務英文、旅遊英文、醫學英文等），生成該主題的專業詞彙
3. 如果是技能學習（如口說、寫作、聽力等），生成該技能的練習重點
4. 如果是一般英文句子，則分析句子的語言特徵

請以JSON格式回傳，包含以下欄位：
- domain_name: 具體領域名稱
- vocab: 該領域的核心詞彙（至少15個）
- grammar: 該領域的文法重點（至少5個）
- sentence: 該領域的常用句型（至少3個）
- situation: 該領域的應用情境
- topic: 該領域的主要話題

範例：
輸入「我要學習多益」應該回傳多益考試相關的商務詞彙、時態文法、商務情境等
輸入「商務英文」應該回傳商務溝通的專業詞彙、正式文法、會議情境等
"""
    
    messages = [
        {"role": "system", "content": "你是一位專業的語言學習分析師，專精於各種考試和主題的英語學習內容規劃。"},
        {"role": "user", "content": domain_prompt}
    ]
    
    result = client.chat(messages, temperature=0.3)
    json_str = extract_json(result)
    
    try:
        domain_analysis = json.loads(json_str)
        return domain_analysis
    except Exception as e:
        print("無法解析領域分析結果，使用備用方案：", result)
        return get_fallback_domain_analysis(text)

def get_fallback_domain_analysis(text: str) -> dict:
    """當LLM分析失敗時的備用領域分析"""
    
    # 簡單的關鍵字匹配
    text_lower = text.lower()
    
    if any(keyword in text_lower for keyword in ['多益', 'toeic']):
        return get_toeic_content()
    elif any(keyword in text_lower for keyword in ['托福', 'toefl']):
        return get_toefl_content()
    elif any(keyword in text_lower for keyword in ['商務', 'business']):
        return get_business_content()
    elif any(keyword in text_lower for keyword in ['旅遊', 'travel']):
        return get_travel_content()
    else:
        # 默認分析文句本身
        words = text.split()
        return {
            "domain_name": "一般英文學習",
            "vocab": words + ["learn", "study", "practice", "improve", "skill"],
            "grammar": ["基本句型", "詞序", "時態"],
            "sentence": [text],
            "situation": ["日常學習"],
            "topic": ["語言學習"]
        }

def get_toeic_content() -> dict:
    """多益學習內容"""
    return {
        "domain_name": "多益TOEIC",
        "vocab": [
            # 商務會議
            "meeting", "conference", "agenda", "presentation", "attendee", "schedule",
            # 財務金錢
            "budget", "revenue", "profit", "expense", "invoice", "payment", "salary", "wage",
            # 人事管理  
            "employee", "supervisor", "manager", "colleague", "department", "position",
            # 商務溝通
            "email", "memo", "report", "proposal", "contract", "agreement",
            # 辦公設備
            "equipment", "facility", "computer", "printer", "telephone", "internet",
            # 商務活動
            "marketing", "promotion", "advertisement", "customer", "client", "service"
        ],
        "grammar": [
            "現在完成式 (have/has + 過去分詞)",
            "被動語態 (be + 過去分詞)", 
            "詞性變化 (名詞、動詞、形容詞、副詞)",
            "時態一致性 (過去式、現在式、未來式)",
            "介系詞用法 (in, on, at, for, since)",
            "關係代名詞 (who, which, that)",
            "條件句 (if clauses)"
        ],
        "sentence": [
            "We have completed the project on schedule.",
            "The meeting will be held in the conference room.",
            "Please submit your report by Friday.",
            "I would like to schedule an appointment.",
            "The company has increased its revenue this quarter."
        ],
        "situation": [
            "商務會議討論",
            "電子郵件溝通", 
            "客戶服務對話",
            "財務報告分析",
            "工作面試情境",
            "辦公室日常交流"
        ],
        "topic": [
            "商務溝通",
            "財務管理",
            "人力資源",
            "市場行銷",
            "專案管理",
            "客戶關係"
        ]
    }

def get_business_content() -> dict:
    """商務英文內容"""
    return {
        "domain_type": "topic", 
        "domain_name": "商務英文",
        "vocab": [
            "negotiation", "partnership", "collaboration", "strategy", "objective",
            "deadline", "milestone", "achievement", "performance", "efficiency",
            "innovation", "competition", "market", "industry", "investment",
            "stakeholder", "shareholder", "board", "executive", "leadership"
        ],
        "grammar": [
            "正式文體結構",
            "商務寫作語法",
            "條件式表達",
            "建議與提案語法",
            "未來計畫表達"
        ],
        "sentence": [
            "I would like to propose a new marketing strategy.",
            "We need to discuss the terms and conditions.",
            "The project is expected to be completed by next month."
        ],
        "situation": ["商務談判", "會議主持", "簡報發表"],
        "topic": ["企業管理", "商業策略", "市場分析"]
    }

def get_travel_content() -> dict:
    """旅遊英文內容"""
    return {
        "domain_type": "topic",
        "domain_name": "旅遊英文", 
        "vocab": [
            "airport", "flight", "boarding", "luggage", "passport", "customs",
            "hotel", "reservation", "check-in", "check-out", "reception",
            "restaurant", "menu", "order", "bill", "tip", "delicious",
            "tourist", "sightseeing", "attraction", "guide", "map", "direction"
        ],
        "grammar": [
            "詢問方向的句型",
            "預訂與取消的表達",
            "描述喜好的形容詞",
            "時間與地點介系詞",
            "禮貌請求語法"
        ],
        "sentence": [
            "Could you tell me how to get to the airport?",
            "I'd like to make a reservation for two nights.",
            "What time does the flight depart?"
        ],
        "situation": ["機場通關", "飯店住宿", "餐廳用餐", "觀光導覽"],
        "topic": ["交通運輸", "住宿服務", "餐飲文化", "旅遊景點"]
    }

def get_toefl_content() -> dict:
    """托福學習內容"""
    return {
        "domain_type": "exam",
        "domain_name": "托福TOEFL",
        "vocab": [
            "academic", "research", "hypothesis", "methodology", "analysis",
            "literature", "theory", "evidence", "conclusion", "argument",
            "campus", "dormitory", "semester", "curriculum", "assignment",
            "professor", "lecture", "seminar", "discussion", "presentation"
        ],
        "grammar": [
            "學術寫作結構",
            "複雜句型結合",
            "論證邏輯表達",
            "引用與參考格式",
            "批判性思考語法"
        ],
        "sentence": [
            "The research demonstrates a significant correlation.",
            "According to the study, there is evidence that...",
            "The professor assigned a challenging project."
        ],
        "situation": ["學術討論", "課堂演講", "研究報告"],
        "topic": ["高等教育", "學術研究", "校園生活"]
    }

# 保持原有的函數作為備用
def analyze_basic_features(text: str) -> dict:
    """原始的語言特徵分析（現在作為備用）"""
    return analyze_learning_domain(text)

def refine_features(features: dict) -> dict:
    """補齊和優化特徵（保持接口一致性）"""
    client = LLMClient()
    feature_text = json.dumps(features, ensure_ascii=False, indent=2)
    
    prompt = f"""
請檢查並補齊以下學習內容分析結果：

{feature_text}

請確保：
- vocab 至少有 15 個相關詞彙
- grammar 至少有 5 個文法重點  
- sentence 至少有 3 個實用句型
- 所有內容都與學習領域高度相關
- 保持原有的 domain_type 和 domain_name

請以JSON格式回傳完整的分析結果。
"""

    messages = [
        {"role": "system", "content": "你是語言學習內容優化專家。"},
        {"role": "user", "content": prompt}
    ]
    
    try:
        result = client.chat(messages, temperature=0.5)
        json_str = extract_json(result)
        return json.loads(json_str)
    except Exception as e:
        print("補齊過程失敗，返回原始結果：", e)
        return features

if __name__ == "__main__":
    # 測試不同類型的輸入
    test_cases = [
        "我要學習多益",
        "商務英文", 
        "旅遊英文",
        "How do I order food in English at a restaurant?"
    ]
    
    for test_input in test_cases:
        print(f"\n=== 測試輸入：{test_input} ===")
        result = analyze_learning_domain(test_input)
        print(f"{result}")