import random
from config import RETIRE_THRESHOLD, MIN_SEEN
from collections import deque

"""
scheduler.py
管理題庫出題優先級、答題紀錄、退役判斷與題目循環
支援：
1. 每個關卡出3題後強制切換下一關卡
2. 正確率基於最近10次答題記錄計算
3. 按面向篩選題目s
"""

class Scheduler:
    def __init__(self):
        # 題庫：格式範例 {user_id: [ {'dimension':..., 'sub_dimension':..., 'template_name':..., 'knowledge':..., 'stats': {...}}, ... ] }
        self.question_bank = {}
        # 答題紀錄：格式 {user_id: {qid: deque([True, False, ...], maxlen=10)}}
        self.answer_log = {}
        # 關卡切換記錄：格式 {user_id: {'current_level': 'A', 'level_count': 2, 'session_order': ['A', 'B', 'C'], 'current_dimension': 'vocab'}}
        self.session_state = {}

    def start_practice_session(self, user_id, sub_dimensions_order, current_dimension=None):
        """開始新的練習session，重置關卡計數"""
        self.session_state[user_id] = {
            'current_level': sub_dimensions_order[0] if sub_dimensions_order else 'A',
            'level_count': 0,
            'session_order': sub_dimensions_order,
            'level_index': 0,
            'current_dimension': current_dimension  # 新增：記錄當前面向
        }

    def add_item(self, user_id, item):
        """
        將一個題目加入指定用戶的題庫
        item 需帶有題目唯一 id 或 hash
        """
        self.question_bank.setdefault(user_id, []).append(item)

    def next_item(self, user_id, sub_dimensions_order=None, current_dimension=None):
        """
        根據關卡輪換規則決定下一題
        每個關卡出3題後強制切換到下一關卡
        如果關卡題目不足，則出完所有可用題目後切換
        
        Args:
            user_id: 用戶ID
            sub_dimensions_order: 關卡順序列表，如 ['A', 'B', 'C', 'D', 'E']
            current_dimension: 當前學習面向，如 'vocab', 'grammar' 等
        
        Returns:
            tuple: (item, qid)，若題庫為空則回傳 (None, None)
        """
        items = self.question_bank.get(user_id, [])
        if not items:
            return None, None

        # 初始化session狀態（如果尚未初始化）
        if user_id not in self.session_state and sub_dimensions_order:
            self.start_practice_session(user_id, sub_dimensions_order, current_dimension)
        
        # 更新當前面向（如果提供了新的面向）
        if current_dimension:
            self.session_state.setdefault(user_id, {})['current_dimension'] = current_dimension

        session = self.session_state.get(user_id, {})
        current_level = session.get('current_level', 'A')
        
        # 檢查當前關卡的可用題目數
        available_items = self._get_available_items_for_level(user_id, current_level, current_dimension)
        available_count = len(available_items)
        
        # 決定該關卡的切換條件
        max_questions_for_level = min(3, available_count) if available_count > 0 else 3
        
        # 檢查是否需要切換關卡
        should_switch = False
        if session.get('level_count', 0) >= max_questions_for_level:
            should_switch = True
        elif available_count == 0:
            # 當前關卡沒有可用題目，直接切換
            should_switch = True
        
        if should_switch:
            self._switch_to_next_level(user_id, current_dimension)
            session = self.session_state[user_id]
            current_level = session.get('current_level', 'A')
            available_items = self._get_available_items_for_level(user_id, current_level, current_dimension)

        # 尋找當前關卡的可用題目
        if available_items:
            # 從當前關卡選題
            item, qid = self._select_from_level_items(available_items, user_id)
            if item:
                # 增加當前關卡計數
                self.session_state[user_id]['level_count'] += 1
                return item, qid

        # 如果當前關卡沒有可用題目，尋找下一個有題目的關卡
        return self._find_next_available_level(user_id, current_dimension)

    def _switch_to_next_level(self, user_id, current_dimension=None):
        """切換到下一個關卡"""
        session = self.session_state[user_id]
        order = session.get('session_order', [])
        current_index = session.get('level_index', 0)
        current_level = session.get('current_level', 'A')
        level_count = session.get('level_count', 0)
        
        # 檢查當前關卡的可用題目數
        available_items = self._get_available_items_for_level(user_id, current_level, current_dimension)
        available_count = len(available_items)
        max_questions = min(3, available_count) if available_count > 0 else 3
        
        # 顯示切換原因
        if available_count == 0:
            print(f"關卡 {current_level} 沒有可用題目，切換到下一關卡")
        elif level_count >= max_questions and max_questions < 3:
            print(f"關卡 {current_level} 只有 {max_questions} 題，已全部練習完，切換到下一關卡")
        else:
            print(f"關卡 {current_level} 已完成 3 題，切換到下一關卡")
        
        # 切換到下一個關卡
        next_index = (current_index + 1) % len(order)
        session['level_index'] = next_index
        session['current_level'] = order[next_index]
        session['level_count'] = 0

    def _get_available_items_for_level(self, user_id, level, current_dimension=None):
        """獲取指定關卡和面向的可用題目"""
        items = self.question_bank.get(user_id, [])
        available = []
        
        for item in items:
            # 檢查關卡匹配
            if item.get('meta', {}).get('sub_dimension') == level:
                # 如果指定了面向，也要檢查面向匹配
                if current_dimension:
                    if item.get('meta', {}).get('dimension') != current_dimension:
                        continue
                
                # 檢查是否已退役
                if not self.is_retired(user_id, item):
                    qid = self._item_id(item)
                    available.append((item, qid))
        
        return available

    def _find_next_available_level(self, user_id, current_dimension=None):
        """尋找下一個有可用題目的關卡"""
        session = self.session_state.get(user_id, {})
        order = session.get('session_order', [])
        
        # 從當前關卡開始，尋找有可用題目的關卡
        current_index = session.get('level_index', 0)
        
        for i in range(len(order)):
            check_index = (current_index + i) % len(order)
            level = order[check_index]
            available_items = self._get_available_items_for_level(user_id, level, current_dimension)
            
            if available_items:
                # 更新session狀態
                session['level_index'] = check_index
                session['current_level'] = level
                session['level_count'] = 1  # 重置為1（因為即將出題）
                
                item, qid = self._select_from_level_items(available_items, user_id)
                return item, qid
        
        return None, None

    def _select_from_level_items(self, level_items, user_id):
        """
        在同一關卡內選擇題目，優先選擇答錯較多或練習較少的題目
        """
        if not level_items:
            return None, None
        
        # 計算每個題目的優先級
        weighted_items = []
        
        for item, qid in level_items:
            recent_record = self.answer_log.get(user_id, {}).get(qid, deque(maxlen=10))
            total_seen = len(recent_record)
            correct_count = sum(recent_record)
            wrong_count = total_seen - correct_count
            practice_deficit = max(0, MIN_SEEN - total_seen)
            
            # 優先級 = 答錯次數 * 2 + 練習不足程度 * 3
            priority = wrong_count * 2 + practice_deficit * 3
            weighted_items.append((item, qid, priority))
        
        # 按優先級排序
        weighted_items.sort(key=lambda x: x[2], reverse=True)
        
        # 從前30%的高優先級題目中隨機選擇
        top_30_percent = max(1, len(weighted_items) // 3)
        selected = random.choice(weighted_items[:top_30_percent])
        
        return selected[0], selected[1]

    def record_answer(self, user_id, item, correct: bool):
        """
        更新指定用戶的答題紀錄，只保留最近10次記錄
        """
        qid = self._item_id(item)
        
        # 初始化用戶記錄
        if user_id not in self.answer_log:
            self.answer_log[user_id] = {}
        
        # 初始化題目記錄（使用deque，最大長度10）
        if qid not in self.answer_log[user_id]:
            self.answer_log[user_id][qid] = deque(maxlen=10)
        
        # 添加新的答題記錄
        self.answer_log[user_id][qid].append(correct)

    def is_retired(self, user_id, item):
        """
        檢查這一題對這個 user 是否已退役
        基於最近10次答題記錄計算
        """
        qid = self._item_id(item)
        recent_record = self.answer_log.get(user_id, {}).get(qid, deque(maxlen=10))
        
        total_attempts = len(recent_record)
        if total_attempts < MIN_SEEN:
            return False
        
        correct_count = sum(recent_record)
        correct_rate = correct_count / total_attempts
        return correct_rate >= RETIRE_THRESHOLD

    def get_level_stats(self, user_id, level, current_dimension=None):
        """
        獲取指定關卡和面向的統計數據（基於最近10次記錄）
        """
        items = self.question_bank.get(user_id, [])
        level_items = []
        
        for item in items:
            if item.get('meta', {}).get('sub_dimension') == level:
                # 如果指定了面向，也要檢查面向匹配
                if current_dimension:
                    if item.get('meta', {}).get('dimension') != current_dimension:
                        continue
                level_items.append(item)
        
        if not level_items:
            return {'seen': 0, 'correct': 0, 'accuracy': 0.0}
        
        total_seen = 0
        total_correct = 0
        
        for item in level_items:
            qid = self._item_id(item)
            recent_record = self.answer_log.get(user_id, {}).get(qid, deque(maxlen=10))
            
            total_seen += len(recent_record)
            total_correct += sum(recent_record)
        
        accuracy = total_correct / total_seen if total_seen > 0 else 0.0
        
        return {
            'seen': total_seen,
            'correct': total_correct,
            'accuracy': accuracy
        }

    def get_session_info(self, user_id):
        """獲取當前session資訊"""
        session = self.session_state.get(user_id, {})
        current_level = session.get('current_level', 'A')
        current_dimension = session.get('current_dimension')
        level_count = session.get('level_count', 0)
        
        # 計算當前關卡的最大題目數
        available_items = self._get_available_items_for_level(user_id, current_level, current_dimension)
        max_questions = min(3, len(available_items)) if available_items else 3
        remaining = max_questions - level_count
        
        return {
            'current_level': current_level,
            'current_dimension': current_dimension,
            'level_count': level_count,
            'remaining_in_level': remaining,
            'max_questions_in_level': max_questions,
            'session_order': session.get('session_order', [])
        }

    def get_level_progress(self, user_id, sub_dimensions_order, current_dimension=None):
        """
        獲取各關卡的學習進度（基於最近10次記錄）
        """
        level_progress = {}
        
        for sub_dim in sub_dimensions_order:
            items = self.question_bank.get(user_id, [])
            level_items = []
            
            for item in items:
                if item.get('meta', {}).get('sub_dimension') == sub_dim:
                    # 如果指定了面向，也要檢查面向匹配
                    if current_dimension:
                        if item.get('meta', {}).get('dimension') != current_dimension:
                            continue
                    level_items.append(item)
            
            if not level_items:
                level_progress[sub_dim] = {
                    'total': 0,
                    'available': 0,
                    'retired': 0,
                    'completion': 0.0,
                    'recent_accuracy': 0.0
                }
                continue
            
            total_count = len(level_items)
            available_count = 0
            retired_count = 0
            
            for item in level_items:
                if self.is_retired(user_id, item):
                    retired_count += 1
                else:
                    available_count += 1
            
            completion = retired_count / total_count if total_count > 0 else 0
            
            # 獲取關卡最近答題正確率
            level_stats = self.get_level_stats(user_id, sub_dim, current_dimension)
            recent_accuracy = level_stats['accuracy']
            
            level_progress[sub_dim] = {
                'total': total_count,
                'available': available_count,
                'retired': retired_count,
                'completion': completion,
                'recent_accuracy': recent_accuracy
            }
        
        return level_progress

    def _item_id(self, item):
        """
        根據題目內容產生唯一 id
        """
        front = item.get('front', '')
        back = item.get('back', '')
        return hash(front + back)