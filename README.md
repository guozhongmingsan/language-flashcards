#  AI 語言學習flashcard系統


## 系統架構

```
├── analyzer.py          # 語言特徵分析器
├── flashcard.py         # 記憶卡生成器  
├── scheduler.py         # 智能排程系統
├── app.py              # 主應用程式
├── llm_client.py       # LLM 客戶端
├── templates.py        # 模板載入器
├── config.py           # 配置文件
└── prompts/            # 提示詞模板目錄
    ├── vocab/
    │   ├── A/
    │   │   ├── 1.txt
    │   │   ├── 2.txt
    │   │   └── 3.txt
    │   ├── B/
    │   └── ...
    ├── grammar/
    ├── sentence/
    ├── paragraph/
    ├── situation/
    └── topic/
```


### 環境需求
- Python 3.8+
- OpenAI API Key

### 安裝步驟

1. **克隆倉庫**
```bash
git clone https://github.com/guozhongmingsan/language-flashcards.git
cd language-flashcards
```

2. **安裝依賴**
```bash
pip install openai
```

3. **配置 API Key**
編輯 `config.py` 文件，設置你的 OpenAI API Key：
```python
OPENAI_API_KEY = "your-openai-api-key-here"
```

4. **運行程式**
```bash
python app.py
```

## 📖 使用說明

### 基本流程

1. **輸入學習內容**
   - 輸入你想學習的內容（例如："我要學習多益"、"商務英文"、具體句子等）
   - 系統會自動分析並生成相關學習材料

2. **選擇學習面向**
   - 從六大面向中選擇你想練習的類型
   - 系統會為該面向生成分級題庫

3. **開始練習**
   - 系統按關卡順序出題（A → B → C → ...）
   - 每關卡出 3 題後自動切換
   - 答對率高的題目會自動退役

4. **查看統計**
   - 檢視各關卡學習進度
   - 追蹤答題正確率和熟練度

### 使用範例

```
=== 語言學習 Flashcard 系統 ===

請選擇操作：
1. 輸入新的學習內容
2. 選擇學習面向  
3. 開始練習
4. 查看統計資料
5. 退出

請輸入選項 (1-5): 1
請輸入要學習的內容: 我要學習多益

正在分析語言特徵...
語言特徵分析完成！

--- 語言特徵分析結果 ---
vocab: ['meeting', 'conference', 'budget', 'revenue', 'employee', ...]
grammar: ['現在完成式', '被動語態', '詞性變化', ...]
situation: ['商務會議討論', '電子郵件溝通', '客戶服務對話', ...]
topic: ['商務溝通', '財務管理', '人力資源', ...]
```

## ⚙️ 配置說明

### config.py 重要參數

```python
# OpenAI API 設定
OPENAI_API_KEY = "your-api-key"


