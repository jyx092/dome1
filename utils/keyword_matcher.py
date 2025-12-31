"""
关键词匹配器
管理和匹配关键词与回复
"""

import json
import random
import re
from pathlib import Path
from config import config


class KeywordMatcher:
    """
    关键词匹配器类
    管理关键词库和智能回复匹配
    """

    def __init__(self):
        """
        初始化关键词匹配器
        """
        self.keywords = {}
        self.load_keywords()

    def load_keywords(self):
        """
        从JSON文件加载关键词库
        """
        try:
            keywords_file = config.DATA_FILES['keywords']

            if keywords_file.exists():
                with open(keywords_file, 'r', encoding='utf-8') as f:
                    self.keywords = json.load(f)
                print(f"✓ 加载了 {len(self.keywords)} 个关键词")
            else:
                # 使用默认关键词
                self.keywords = config.DEFAULT_KEYWORDS
                self.save_keywords()
                print("✓ 使用默认关键词库")

        except Exception as e:
            print(f"✗ 加载关键词失败: {e}")
            self.keywords = {}

    def save_keywords(self):
        """
        保存关键词库到JSON文件
        Returns:
            bool: 是否保存成功
        """
        try:
            keywords_file = config.DATA_FILES['keywords']
            with open(keywords_file, 'w', encoding='utf-8') as f:
                json.dump(self.keywords, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"✗ 保存关键词失败: {e}")
            return False

    def add_keyword(self, keyword, responses):
        """
        添加新的关键词
        Args:
            keyword: 关键词
            responses: 回复列表
        Returns:
            bool: 是否添加成功
        """
        # 验证输入参数
        if not keyword or not responses:
            print("✗ 关键词和回复都不能为空")
            return False

        # 标准化关键词（小写，去除空格）
        normalized_keyword = keyword.lower().strip()

        # 检查关键词是否已存在
        if normalized_keyword in self.keywords:
            print(f"⚠️ 关键词已存在: {normalized_keyword}")
            return False

        # 确保responses是列表格式
        if isinstance(responses, str):
            responses = [responses]

        # 添加关键词到内存
        self.keywords[normalized_keyword] = responses

        # 保存到文件
        success = self.save_keywords()
        if success:
            print(f"✓ 关键词添加成功: {normalized_keyword}")

        return success

    def update_keyword(self, keyword, responses):
        """
        更新已有关键词的回复
        Args:
            keyword: 关键词
            responses: 新的回复列表
        Returns:
            bool: 是否更新成功
        """
        normalized_keyword = keyword.lower().strip()

        if normalized_keyword in self.keywords:
            self.keywords[normalized_keyword] = responses
            return self.save_keywords()

        return False

    def delete_keyword(self, keyword):
        """
        删除关键词
        Args:
            keyword: 要删除的关键词
        Returns:
            bool: 是否删除成功
        """
        normalized_keyword = keyword.lower().strip()

        if normalized_keyword in self.keywords:
            del self.keywords[normalized_keyword]
            success = self.save_keywords()
            if success:
                print(f"✓ 关键词删除成功: {normalized_keyword}")
            return success

        return False

    def find_best_match(self, text):
        """
        在文本中查找最佳匹配的关键词
        Args:
            text: 输入文本
        Returns:
            dict: 匹配结果，包含关键词、回复和匹配分数
        """
        if not text or not isinstance(text, str):
            return None

        text_lower = text.lower().strip()
        best_match = None
        best_score = 0

        # 遍历所有关键词，寻找最佳匹配
        for keyword, responses in self.keywords.items():
            # 检查关键词是否在文本中
            if keyword in text_lower:
                # 计算匹配分数（综合考虑多个因素）
                score = self._calculate_match_score(text_lower, keyword)

                # 选择分数最高的匹配
                if score > best_score:
                    best_score = score
                    best_match = {
                        'keyword': keyword,
                        'responses': responses,
                        'score': score
                    }

        return best_match

    def _calculate_match_score(self, text, keyword):
        """
        计算关键词匹配分数
        分数越高，匹配度越好
        Args:
            text: 输入文本
            keyword: 关键词
        Returns:
            int: 匹配分数
        """
        score = 0

        # 1. 关键词长度权重（长关键词更重要）
        score += len(keyword) * 10

        # 2. 精确匹配加分
        if text == keyword:
            score += 50  # 完全匹配
        elif text.startswith(keyword):
            score += 20  # 开头匹配
        elif text.endswith(keyword):
            score += 10  # 结尾匹配

        # 3. 位置权重（开头的关键词更重要）
        position = text.find(keyword)
        if position == 0:
            score += 30  # 在文本开头
        elif position < len(text) * 0.3:  # 前30%
            score += 15  # 在文本前部

        return score

    def get_response(self, text):
        """
        获取对输入文本的回复
        Args:
            text: 输入文本
        Returns:
            dict: 回复信息
        """
        # 查找最佳匹配
        match = self.find_best_match(text)

        if match:
            # 随机选择一个回复（增加多样性）
            response_text = random.choice(match['responses'])

            return {
                'success': True,
                'keyword': match['keyword'],
                'response': response_text,
                'matched': True,
                'score': match['score']
            }
        else:
            # 没有匹配的默认回复
            return {
                'success': True,
                'keyword': None,
                'response': f"我听到您说：{text}。我会继续学习更多回答！",
                'matched': False,
                'score': 0
            }

    def get_all_keywords(self):
        """
        获取所有关键词的详细信息
        Returns:
            list: 关键词列表
        """
        return [
            {
                'keyword': keyword,
                'responses': responses,
                'count': len(responses)
            }
            for keyword, responses in self.keywords.items()
        ]

    def get_keyword_count(self):
        """
        获取关键词数量
        Returns:
            int: 关键词数量
        """
        return len(self.keywords)

    def search_keywords(self, search_term):
        """
        搜索关键词
        Args:
            search_term: 搜索词
        Returns:
            list: 搜索结果
        """
        search_term = search_term.lower().strip()
        results = []

        for keyword, responses in self.keywords.items():
            if search_term in keyword.lower():
                results.append({
                    'keyword': keyword,
                    'responses': responses,
                    'count': len(responses)
                })

        return results


# 创建全局关键词匹配器实例
keyword_matcher = KeywordMatcher()
