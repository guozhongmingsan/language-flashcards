from analyzer import analyze_basic_features, refine_features
from flashcard import FlashcardGenerator
from scheduler import Scheduler
from config import DIMENSIONS, PROMPT_ROOT
import random
import json
import os

class FlashcardApp:
    def __init__(self):
        self.scheduler = Scheduler()
        self.generator = FlashcardGenerator()
        self.current_user = "demo_user"
        self.current_dimension = None
        self.current_sub_dimension = None
        self.analyzed_features = {}
        
        # 動態載入面向結構
        self.dimension_structure = self.load_dimension_structure()
        
        print("=== 語言學習 Flashcard 系統 ===")

    def load_dimension_structure(self):
        """動態載入面向結構從 prompts 目錄"""        
        structure = {}
        
        for dimension in DIMENSIONS:
            dimension_path = os.path.join(PROMPT_ROOT, dimension)
            if os.path.exists(dimension_path):
                structure[dimension] = {}
                
                # 掃描子面向目錄 (A, B, C, D, E...)
                sub_dirs = [d for d in os.listdir(dimension_path) 
                           if os.path.isdir(os.path.join(dimension_path, d))]
                sub_dirs.sort()  # 確保順序 A, B, C...
                
                for sub_dim in sub_dirs:
                    sub_path = os.path.join(dimension_path, sub_dim)
                    
                    # 掃描模板檔案 (1.txt, 2.txt, 3.txt...)
                    template_files = [f[:-4] for f in os.listdir(sub_path) 
                                    if f.endswith('.txt')]
                    template_files.sort()  # 確保順序 1, 2, 3...
                    
                    structure[dimension][sub_dim] = template_files
            else:
                structure[dimension] = {
                    'A': ['1', '2', '3'],
                    'B': ['1', '2', '3'],
                    'C': ['1', '2', '3'],
                    'D': ['1', '2', '3']
                }
        
        return structure

    def get_sub_dimensions(self, dimension):
        """取得指定面向的所有子面向"""
        return list(self.dimension_structure.get(dimension, {}).keys())

    def get_templates(self, dimension, sub_dimension):
        """取得指定子面向的所有模板"""
        return self.dimension_structure.get(dimension, {}).get(sub_dimension, [])

    def start(self):
        """主要運行循環"""
        while True:
            try:
                self.main_menu()
            except KeyboardInterrupt:
                print("\n感謝使用！再見！")
                break
            except Exception as e:
                print(f"發生錯誤：{e}")

    def main_menu(self):
        """主選單"""
        print("\n" + "="*50)
        print("請選擇操作：")
        print("1. 輸入新的學習內容")
        print("2. 選擇學習面向")
        print("3. 開始練習")
        print("4. 查看統計資料")
        print("5. 退出")
        
        choice = input("請輸入選項 (1-5): ").strip()
        
        if choice == '1':
            self.input_content()
        elif choice == '2':
            self.select_dimension()
        elif choice == '3':
            self.practice_session()
        elif choice == '4':
            self.show_statistics()
        elif choice == '5':
            print("感謝使用 再見")
            exit()
        else:
            print("無效選項，請重新選擇。")

    def input_content(self):
        """輸入學習內容並分析"""
        print("\n--- 輸入學習內容 ---")
        user_input = input("請輸入要學習的內容: ").strip()
        
        if not user_input:
            print("內容不能為空！")
            return
            
        print("正在分析語言特徵...")
        
        try:
            # 第一步：基本分析
            basic_features = analyze_basic_features(user_input)
            print("初步分析完成")
            
            # 第二步：補齊特徵
            self.analyzed_features = refine_features(basic_features)
            print("語言特徵分析完成！")
            
            # 顯示分析結果
            self.show_analysis_result()
            
        except Exception as e:
            print(f"分析過程發生錯誤：{e}")
            # 提供備用的分析結果
            self.analyzed_features = self.get_fallback_features(user_input)
            print("使用備用分析結果")
            self.show_analysis_result()

    def get_fallback_features(self, text):
        """當 LLM 分析失敗時的備用分析"""
        words = text.lower().split()
        return {
            "vocab": words[:10] if len(words) >= 10 else words + ["word", "learn", "practice"],
            "grammar": ["sentence structure", "word order", "tense"],
            "sentence": [text],
            "paragraph": [text],
            "situation": ["general learning"],
            "topic": ["language practice"]
        }

    def show_analysis_result(self):
        """顯示分析結果"""
        print("\n--- 語言特徵分析結果 ---")
        for key, value in self.analyzed_features.items():
            print(f"{key}: {value[:]}..." if len(value) > 3 else f"{key}: {value}")

    def select_dimension(self):
        """選擇學習面向"""
        if not self.analyzed_features:
            print("請先輸入學習內容！")
            return
            
        print("\n--- 選擇學習面向 ---")
        print("可用的學習面向：")
        for i, dim in enumerate(DIMENSIONS, 1):
            print(f"{i}. {dim}")
        
        try:
            choice = int(input("請選擇面向 (1-6): ")) - 1
            if 0 <= choice < len(DIMENSIONS):
                self.current_dimension = DIMENSIONS[choice]
                print(f"已選擇面向: {self.current_dimension}")
                
                # 初始化該面向的題庫
                self.initialize_question_bank()
                self.show_dimension_structure()
            else:
                print("無效選項！")
        except ValueError:
            print("請輸入有效數字！")

    def show_dimension_structure(self):
        """顯示當前面向的結構資訊"""
        if not self.current_dimension:
            return
            
        print(f"\n--- {self.current_dimension} 面向結構 ---")
        sub_dimensions = self.get_sub_dimensions(self.current_dimension)
        
        total_templates = 0
        for sub_dim in sub_dimensions:
            templates = self.get_templates(self.current_dimension, sub_dim)
            template_count = len(templates)
            total_templates += template_count
            print(f"關卡 {sub_dim}: {template_count} 個題型 {templates}")
        
        print(f"總計: {len(sub_dimensions)} 個關卡, {total_templates} 種題型")

    def initialize_question_bank(self):
        """初始化指定面向的題庫"""
        if not self.current_dimension or not self.analyzed_features:
            return
            
        print(f"正在為 {self.current_dimension} 面向生成題庫...")
        
        # 動態取得子面向
        sub_dimensions = self.get_sub_dimensions(self.current_dimension)
        
        # 為每個子面向生成題目
        for sub_dim in sub_dimensions:
            self.current_sub_dimension = sub_dim
            print(f"正在生成關卡 {sub_dim} 的題目...")
            
            # 確保每個關卡至少有3道題目
            self.ensure_minimum_questions_for_level(sub_dim, min_count=3)
        
        print("題庫初始化完成！")

    def ensure_minimum_questions_for_level(self, sub_dimension, min_count=3):
        """確保指定關卡有足夠的題目數量"""
        # 計算當前關卡的可用題目數
        items = self.scheduler.question_bank.get(self.current_user, [])
        current_level_items = []
        for item in items:
            if (item.get('meta', {}).get('sub_dimension') == sub_dimension and 
                item.get('meta', {}).get('dimension') == self.current_dimension):
                current_level_items.append(item)
        
        # 過濾出未退役的題目
        available_count = 0
        for item in current_level_items:
            if not self.scheduler.is_retired(self.current_user, item):
                available_count += 1
        
        # 如果可用題目不足，生成更多題目
        needed = min_count - available_count
        if needed > 0:
            print(f" 關卡 {sub_dimension} 需要生成 {needed} 道題目 (當前可用: {available_count})")
            
            # 動態取得模板
            templates = self.get_templates(self.current_dimension, sub_dimension)
            
            generated = 0
            attempts = 0
            max_attempts = needed * 3  # 避免無限循環
            
            while generated < needed and attempts < max_attempts:
                # 循環使用模板
                template = templates[attempts % len(templates)] if templates else '1'
                
                try:
                    # 隨機選擇知識點
                    knowledge_key = random.choice(list(self.analyzed_features.keys()))
                    if self.current_dimension == 'vocab':
                        knowledge_key = 'vocab'
                    elif self.current_dimension == 'grammar' and sub_dimension=='A':
                        knowledge_key = 'vocab'
                    elif self.current_dimension == 'grammar':
                        knowledge_key = 'grammar'
                    elif self.current_dimension == 'sentence':
                        knowledge_key = 'situation'
                    elif self.current_dimension == 'paragraph':
                        knowledge_key = 'topic'
                    elif self.current_dimension == 'situation':
                        knowledge_key = 'situation'
                    elif self.current_dimension == 'topic':
                        knowledge_key = 'topic'
                    if self.analyzed_features[knowledge_key]:
                        if self.current_dimension == 'topic' or self.current_dimension == 'situation' or self.current_dimension == 'paragraph' or self.current_dimension == 'sentence':
                            # 特殊處理情境和主題
                            keyword = self.analyzed_features[knowledge_key]
                        else:
                            keyword = random.choice(self.analyzed_features[knowledge_key])
                        knowledge = {'keyword': keyword}
                        
                        # 生成題目
                        card = self.generator.generate(
                            self.current_dimension, 
                            sub_dimension, 
                            template, 
                            knowledge
                        )
                        
                        # 添加到題庫
                        self.scheduler.add_item(self.current_user, card)
                        generated += 1
                        
                except Exception as e:
                    print(f" 生成題目失敗 ({sub_dimension}-{template}): {e}")
                    # 生成備用題目
                    fallback_card = self.create_fallback_card(sub_dimension, template)
                    self.scheduler.add_item(self.current_user, fallback_card)
                    generated += 1
                
                attempts += 1
            
            print(f" 關卡 {sub_dimension} 成功生成 {generated} 道題目")

    def check_and_replenish_level(self, sub_dimension):
        """檢查關卡是否需要補充題目"""
        # 獲取關卡統計 (傳入當前面向)
        level_stats = self.scheduler.get_level_stats(self.current_user, sub_dimension, self.current_dimension)
        level_accuracy = level_stats['accuracy']
        
        # 如果正確率還沒達標，檢查可用題目數量
        if level_accuracy < 0.90:  # 90% 正確率
            # 計算當前關卡的可用題目數
            items = self.scheduler.question_bank.get(self.current_user, [])
            current_level_items = []
            for item in items:
                if (item.get('meta', {}).get('sub_dimension') == sub_dimension and 
                    item.get('meta', {}).get('dimension') == self.current_dimension):
                    current_level_items.append(item)
            
            available_count = 0
            for item in current_level_items:
                if not self.scheduler.is_retired(self.current_user, item):
                    available_count += 1
            
            # 如果可用題目少於3道，補充題目
            if available_count < 3:
                print(f"關卡 {sub_dimension} 可用題目不足 ({available_count}/3)，正在補充...")
                self.ensure_minimum_questions_for_level(sub_dimension, min_count=3)
            else:
                print(f"關卡 {sub_dimension} 題目充足 ({available_count} 道可用)")
        else:
            print(f"關卡 {sub_dimension} 正確率已達標 ({level_accuracy:.1%})，無需補充題目")

    def create_fallback_card(self, sub_dim, template):
        """創建備用題目"""
        return {
            "front": f"請學習這個內容 (面向: {self.current_dimension}, 關卡: {sub_dim}, 題型: {template})",
            "back": "這是一個練習題目",
            "meta": {
                "dimension": self.current_dimension,
                "sub_dimension": sub_dim,
                "template_name": template,
                "knowledge": {"keyword": "practice"}
            }
        }

    def practice_session(self):
        """練習環節"""
        if not self.current_dimension:
            print("請先選擇學習面向！")
            return
        
        print(f"\n--- 開始練習 ({self.current_dimension}) ---")
        
        # 顯示關卡順序和進度
        sub_dimensions = self.get_sub_dimensions(self.current_dimension)
        progress = self.scheduler.get_level_progress(self.current_user, sub_dimensions, self.current_dimension)
        
        # 初始化練習session (傳入當前面向)
        self.scheduler.start_practice_session(self.current_user, sub_dimensions, self.current_dimension)
        
        print(f"關卡順序: {' → '.join(sub_dimensions)}")
        print("關卡輪換規則: 每個關卡出3題後自動切換")
        print("正確率計算: 基於每個關卡最近10次答題記錄")
        
        print("\n各關卡進度:")
        for sub_dim in sub_dimensions:
            if sub_dim in progress:
                prog_info = progress[sub_dim]
                completion = prog_info['completion']
                recent_acc = prog_info.get('recent_accuracy', 0)
                available_count = prog_info.get('available', 0)
                
                status = "已完成" if completion >= 0.8 else f"學習中"
                accuracy_info = f"正確率: {recent_acc:.0%}" if recent_acc > 0 else "尚未開始"
                print(f" 關卡 {sub_dim}: {status} ({accuracy_info}, {available_count} 道可用題目)")
        
        print("\n輸入 'q' 退出練習")
        
        question_count = 0
        while question_count < 100:  # 限制每次練習 100 題
            # 取得當前面向的關卡順序
            sub_dimensions_order = self.get_sub_dimensions(self.current_dimension)
            
            # 取得下一題（按關卡順序，傳入當前面向）
            item, qid = self.scheduler.next_item(self.current_user, sub_dimensions_order, self.current_dimension)
            
            if not item:
                print("目前沒有可用題目，正在生成新題目...")
                self.generate_more_questions()
                item, qid = self.scheduler.next_item(self.current_user, sub_dimensions_order, self.current_dimension)
                
                if not item:
                    print("無法生成更多題目，練習結束。")
                    break
            
            # 顯示題目
            print(f"\n--- 第 {question_count + 1} 題 ---")
            
            # 顯示當前session資訊
            session_info = self.scheduler.get_session_info(self.current_user)
            current_level = session_info['current_level']
            level_count = session_info['level_count']
            max_questions = session_info['max_questions_in_level']
            remaining = session_info['remaining_in_level']
            
            print(f"當前關卡：{current_level} (第 {level_count}/{max_questions} 題，還剩 {remaining} 題)")
            if max_questions < 3:
                print(f"此關卡只有 {max_questions} 道可用題目")
            print(f"題目：{item['front']}")
            
            user_answer = input("您的答案 (或輸入 'q' 退出): ").strip()
            
            if user_answer.lower() == 'q':
                break
            
            # 顯示正確答案
            print(f"正確答案：{item['back']}")
            
            # 使用 LLM 判斷答案正確性
            print("正在評估您的答案...")
            correct = self.evaluate_answer(item['front'], item['back'], user_answer)
            
            # 記錄答題結果
            self.scheduler.record_answer(self.current_user, item, correct)
            
            if correct:
                print("V 答對了！很棒！")
            else:
                print("X 答錯了，繼續加油！")
            
            # 檢查是否退役
            if self.scheduler.is_retired(self.current_user, item):
                print(" 這題已經熟練了，不會再出現！")
                
                # 檢查該關卡是否需要補充新題目
                sub_dim = item['meta']['sub_dimension']
                self.check_and_replenish_level(sub_dim)
            
            question_count += 1
        
        print("\n練習結束！")
        self.show_session_summary()

    def evaluate_answer(self, question, correct_answer, user_answer):
        """使用 LLM 評估用戶答案是否正確"""
        try:
            from llm_client import LLMClient
            client = LLMClient()
            
            # 構建評估 prompt
            evaluation_prompt = f"""請評估學生的答案是否正確。

題目：{question}
標準答案：{correct_answer}
學生答案：{user_answer}

評估規則：
1. 如果學生答案在意思上與標準答案相符，即使用詞稍有不同也算正確
2. 對於拼寫類題目，必須完全正確
3. 對於翻譯類題目，只要意思正確即可
4. 考慮語言學習的容錯性，給予合理的評分標準

請回答「正確」或「錯誤」，不需要其他解釋。"""
            
            messages = [
                {"role": "system", "content": "你是一位專業的語言學習評估老師，請公正地評估學生答案。"},
                {"role": "user", "content": evaluation_prompt}
            ]
            
            result = client.chat(messages, temperature=0.1)  # 低溫度確保一致性
            
            # 解析 LLM 回應
            result_lower = result.lower().strip()
            if "正確" in result_lower or "correct" in result_lower:
                return True
            elif "錯誤" in result_lower or "wrong" in result_lower or "incorrect" in result_lower:
                return False
            else:
                # 如果無法明確判斷，採用保守策略
                print(f"!!!  LLM 評估結果不明確：{result}")
                print("採用人工判斷...")
                manual_result = input("您認為自己答對了嗎？(y/n): ").strip().lower()
                return manual_result == 'y'
                
        except Exception as e:
            print(f"!!!  LLM 評估失敗：{e}")
            print("改用人工判斷...")
            # 降級到人工判斷
            manual_result = input("您認為自己答對了嗎？(y/n): ").strip().lower()
            return manual_result == 'y'

    def generate_more_questions(self):
        """當題目不足時生成更多題目"""
        if not self.current_dimension or not self.analyzed_features:
            return
        
        # 動態取得子面向
        sub_dimensions = self.get_sub_dimensions(self.current_dimension)
        
        print("檢查各關卡題目數量...")
        
        # 為每個關卡檢查並補充題目
        for sub_dim in sub_dimensions:
            level_stats = self.scheduler.get_level_stats(self.current_user, sub_dim, self.current_dimension)
            level_accuracy = level_stats['accuracy']
            # 如果正確率還沒達標（小於90%），確保該關卡至少有3道題目
            if level_accuracy < 0.90:
                self.ensure_minimum_questions_for_level(sub_dim, min_count=3)
            else:
                print(f"  關卡 {sub_dim}: 正確率已達標 ({level_accuracy:.1%})，跳過題目生成")

    def update_level_stats(self, sub_dimension, correct):
        """更新關卡統計"""
        if sub_dimension not in self.level_stats:
            self.level_stats[sub_dimension] = {'correct': 0, 'total': 0}
        
        self.level_stats[sub_dimension]['total'] += 1
        if correct:
            self.level_stats[sub_dimension]['correct'] += 1

    def get_level_accuracy(self, sub_dimension):
        """取得關卡正確率"""
        if sub_dimension not in self.level_stats or self.level_stats[sub_dimension]['total'] == 0:
            return 0.0
        
        stats = self.level_stats[sub_dimension]
        return stats['correct'] / stats['total']

    def show_session_summary(self):
        """顯示練習總結"""
        print("\n--- 練習總結 ---")
        if self.current_dimension:
            sub_dimensions = self.get_sub_dimensions(self.current_dimension)
            for sub_dim in sub_dimensions:
                # 使用scheduler的關卡統計 (傳入當前面向)
                level_stats = self.scheduler.get_level_stats(self.current_user, sub_dim, self.current_dimension)
                accuracy = level_stats['accuracy']
                seen = level_stats['seen']
                correct = level_stats['correct']
                print(f"關卡 {sub_dim}: 最近正確率 {accuracy:.1%} ({correct}/{seen} 題)")
        
        # 顯示session資訊
        session_info = self.scheduler.get_session_info(self.current_user)
        print(f"\n本次練習停在關卡: {session_info['current_level']}")

    def show_statistics(self):
        """顯示統計資料"""
        print("\n--- 統計資料 ---")
        
        print(f"當前學習面向: {self.current_dimension or '未選擇'}")
        
        if self.current_dimension:
            print(f"面向結構: {self.current_dimension}")
            sub_dimensions = self.get_sub_dimensions(self.current_dimension)
            
            # 顯示每個子面向的模板數量
            for sub_dim in sub_dimensions:
                templates = self.get_templates(self.current_dimension, sub_dim)
                print(f"  關卡 {sub_dim}: {len(templates)} 個題型模板")
        
        # 檢查是否有練習記錄
        user_log = self.scheduler.answer_log.get(self.current_user, {})
        if not user_log:
            print("\n尚無練習紀錄")
            return
        
        print("\n各關卡表現 (基於最近10次答題記錄):")
        
        if self.current_dimension:
            sub_dimensions = self.get_sub_dimensions(self.current_dimension)
            
            # 顯示關卡進度 (傳入當前面向)
            progress = self.scheduler.get_level_progress(self.current_user, sub_dimensions, self.current_dimension)
            
            for sub_dim in sub_dimensions:
                # 使用scheduler的統計數據 (傳入當前面向)
                level_stats = self.scheduler.get_level_stats(self.current_user, sub_dim, self.current_dimension)
                
                if level_stats['seen'] > 0:
                    accuracy = level_stats['accuracy']
                    seen = level_stats['seen']
                    correct = level_stats['correct']
                    
                    # 顯示進度信息
                    if sub_dim in progress:
                        prog_info = progress[sub_dim]
                        completion = prog_info['completion']
                        retired = prog_info['retired']
                        total = prog_info['total']
                        available = prog_info['available']
                        
                        # 檢查是否需要題目保證
                        need_guarantee = accuracy < 0.90
                        guarantee_status = f" | 保證 ≥3 題" if need_guarantee else ""
                        
                        print(f"  關卡 {sub_dim}: 最近正確率 {accuracy:.1%} ({correct}/{seen}) | 可用題目: {available}{guarantee_status}")
                        print(f"    完成度: {retired}/{total} ({completion:.1%})")
                    else:
                        print(f"  關卡 {sub_dim}: 最近正確率 {accuracy:.1%} ({correct}/{seen})")
                else:
                    if sub_dim in progress:
                        prog_info = progress[sub_dim]
                        available = prog_info['available']
                        print(f"  關卡 {sub_dim}: 尚未練習 | 可用題目: {available} | 保證 ≥3 題")
                    else:
                        print(f"  關卡 {sub_dim}: 尚未練習")
        
        # 顯示答題紀錄概況 (只計算當前面向的題目)
        items = self.scheduler.question_bank.get(self.current_user, [])
        current_dimension_items = []
        retired_count = 0
        
        if self.current_dimension:
            for item in items:
                if item.get('meta', {}).get('dimension') == self.current_dimension:
                    current_dimension_items.append(item)
                    if self.scheduler.is_retired(self.current_user, item):
                        retired_count += 1
        
        total_questions = len(current_dimension_items)
        print(f"\n當前面向總題目數: {total_questions}")
        print(f"已熟練題目: {retired_count}")
        print(f"熟練率: {retired_count/total_questions:.1%}" if total_questions > 0 else "熟練率: 0%")
        
        # 顯示當前session狀態
        if hasattr(self.scheduler, 'session_state') and self.current_user in self.scheduler.session_state:
            session_info = self.scheduler.get_session_info(self.current_user)
            max_questions = session_info['max_questions_in_level']
            print(f"\n當前練習狀態:")
            print(f"  當前面向: {session_info['current_dimension']}")
            print(f"  當前關卡: {session_info['current_level']}")
            print(f"  本關卡已出題: {session_info['level_count']}/{max_questions}")
            print(f"  剩餘題數: {session_info['remaining_in_level']}")
            if max_questions < 3:
                print(f"此關卡只有 {max_questions} 道可用題目")
        
        print(f"\n提醒: 正確率基於每個關卡最近10次答題記錄計算")

if __name__ == "__main__":
    app = FlashcardApp()
    app.start()