"""
数据库服务模块
使用 SQLite 存储单词数据
"""

import sqlite3
import os
from typing import List, Optional, Tuple
from datetime import datetime


class Database:
    """单词数据库管理类"""
    
    def __init__(self, db_path: str = None):
        """
        初始化数据库连接
        
        Args:
            db_path: 数据库文件路径，默认为用户目录下的 word_notebook.db
        """
        if db_path is None:
            # 默认存储在用户目录
            db_path = os.path.join(os.path.expanduser("~"), "word_notebook.db")
        
        self.db_path = db_path
        self.conn = None
        self._init_db()
    
    def _init_db(self):
        """初始化数据库表结构"""
        self.conn = sqlite3.connect(self.db_path)
        cursor = self.conn.cursor()
        
        # 创建单词表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS words (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                word TEXT NOT NULL UNIQUE,
                translation TEXT,
                phonetic TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.conn.commit()
    
    def add_word(self, word: str, translation: str, phonetic: str = "") -> bool:
        """
        添加新单词
        
        Args:
            word: 英文单词
            translation: 中文翻译
            phonetic: 音标（可选）
            
        Returns:
            是否添加成功
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO words (word, translation, phonetic)
                VALUES (?, ?, ?)
            ''', (word.lower().strip(), translation, phonetic))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            # 单词已存在，更新翻译
            return self.update_word(word, translation, phonetic)
        except Exception as e:
            print(f"添加单词失败: {e}")
            return False
    
    def update_word(self, word: str, translation: str, phonetic: str = "") -> bool:
        """
        更新单词翻译
        
        Args:
            word: 英文单词
            translation: 中文翻译
            phonetic: 音标
            
        Returns:
            是否更新成功
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE words 
                SET translation = ?, phonetic = ?, updated_at = CURRENT_TIMESTAMP
                WHERE word = ?
            ''', (translation, phonetic, word.lower().strip()))
            self.conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"更新单词失败: {e}")
            return False
    
    def delete_word(self, word_id: int) -> bool:
        """
        删除单词
        
        Args:
            word_id: 单词ID
            
        Returns:
            是否删除成功
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute('DELETE FROM words WHERE id = ?', (word_id,))
            self.conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"删除单词失败: {e}")
            return False
    
    def get_all_words(self) -> List[Tuple]:
        """
        获取所有单词
        
        Returns:
            单词列表 [(id, word, translation, phonetic, created_at, updated_at), ...]
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                SELECT id, word, translation, phonetic, created_at, updated_at 
                FROM words 
                ORDER BY created_at DESC
            ''')
            return cursor.fetchall()
        except Exception as e:
            print(f"获取单词列表失败: {e}")
            return []
    
    def search_words(self, keyword: str) -> List[Tuple]:
        """
        搜索单词
        
        Args:
            keyword: 搜索关键词
            
        Returns:
            匹配的单词列表
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                SELECT id, word, translation, phonetic, created_at, updated_at 
                FROM words 
                WHERE word LIKE ? OR translation LIKE ?
                ORDER BY created_at DESC
            ''', (f'%{keyword}%', f'%{keyword}%'))
            return cursor.fetchall()
        except Exception as e:
            print(f"搜索单词失败: {e}")
            return []
    
    def word_exists(self, word: str) -> bool:
        """
        检查单词是否已存在
        
        Args:
            word: 英文单词
            
        Returns:
            是否存在
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute('SELECT 1 FROM words WHERE word = ?', (word.lower().strip(),))
            return cursor.fetchone() is not None
        except Exception as e:
            print(f"检查单词失败: {e}")
            return False
    
    def get_word_count(self) -> int:
        """
        获取单词总数
        
        Returns:
            单词数量
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM words')
            result = cursor.fetchone()
            return result[0] if result else 0
        except Exception as e:
            print(f"获取单词数量失败: {e}")
            return 0
    
    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
            self.conn = None


# 单例模式
_db_instance: Optional[Database] = None


def get_database() -> Database:
    """获取数据库单例实例"""
    global _db_instance
    if _db_instance is None:
        _db_instance = Database()
    return _db_instance
