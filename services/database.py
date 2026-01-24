"""
数据库服务模块
使用 SQLite 存储单词数据，支持分组和统计功能
"""

import sqlite3
import os
from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime, timedelta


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
        self.conn: Optional[sqlite3.Connection] = None
        self._init_db()
    
    def _init_db(self):
        """初始化数据库表结构"""
        self.conn = sqlite3.connect(self.db_path)
        cursor = self.conn.cursor()
        
        # 创建分组表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS groups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                color TEXT DEFAULT '#4a90d9',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建单词表（包含分组外键）
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS words (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                word TEXT NOT NULL UNIQUE,
                translation TEXT,
                phonetic TEXT,
                example TEXT,
                group_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (group_id) REFERENCES groups(id) ON DELETE SET NULL
            )
        ''')
        
        # 检查并添加缺失的列（兼容旧数据库）
        self._migrate_db(cursor)
        
        # 创建默认分组
        cursor.execute("SELECT COUNT(*) FROM groups")
        if cursor.fetchone()[0] == 0:
            cursor.execute("INSERT INTO groups (name, color) VALUES ('默认', '#4a90d9')")
            cursor.execute("INSERT INTO groups (name, color) VALUES ('重要', '#e74c3c')")
            cursor.execute("INSERT INTO groups (name, color) VALUES ('已掌握', '#27ae60')")
        
        self.conn.commit()
    
    def _migrate_db(self, cursor):
        """数据库迁移，添加新列"""
        # 获取 words 表的列信息
        cursor.execute("PRAGMA table_info(words)")
        columns = [col[1] for col in cursor.fetchall()]
        
        # 添加缺失的列
        if 'group_id' not in columns:
            cursor.execute("ALTER TABLE words ADD COLUMN group_id INTEGER")
        if 'example' not in columns:
            cursor.execute("ALTER TABLE words ADD COLUMN example TEXT")
    
    # ==================== 分组管理 ====================
    
    def add_group(self, name: str, color: str = '#4a90d9') -> int:
        """
        添加新分组
        
        Args:
            name: 分组名称
            color: 分组颜色
            
        Returns:
            新分组ID，失败返回 -1
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "INSERT INTO groups (name, color) VALUES (?, ?)",
                (name.strip(), color)
            )
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            return -1
        except Exception as e:
            print(f"添加分组失败: {e}")
            return -1
    
    def update_group(self, group_id: int, name: str, color: str) -> bool:
        """更新分组信息"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "UPDATE groups SET name = ?, color = ? WHERE id = ?",
                (name.strip(), color, group_id)
            )
            self.conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"更新分组失败: {e}")
            return False
    
    def delete_group(self, group_id: int) -> bool:
        """删除分组（单词不会被删除，只是解除关联）"""
        try:
            cursor = self.conn.cursor()
            # 先将该分组的单词设为无分组
            cursor.execute("UPDATE words SET group_id = NULL WHERE group_id = ?", (group_id,))
            # 删除分组
            cursor.execute("DELETE FROM groups WHERE id = ?", (group_id,))
            self.conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"删除分组失败: {e}")
            return False
    
    def get_all_groups(self) -> List[Tuple]:
        """获取所有分组"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                SELECT g.id, g.name, g.color, COUNT(w.id) as word_count
                FROM groups g
                LEFT JOIN words w ON g.id = w.group_id
                GROUP BY g.id
                ORDER BY g.created_at
            ''')
            return cursor.fetchall()
        except Exception as e:
            print(f"获取分组列表失败: {e}")
            return []
    
    def get_group_by_id(self, group_id: int) -> Optional[Tuple]:
        """根据ID获取分组"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT id, name, color FROM groups WHERE id = ?", (group_id,))
            return cursor.fetchone()
        except Exception as e:
            print(f"获取分组失败: {e}")
            return None
    
    # ==================== 单词管理 ====================
    
    def add_word(self, word: str, translation: str, phonetic: str = "", 
                 group_id: int = None, example: str = "") -> bool:
        """
        添加新单词
        
        Args:
            word: 英文单词
            translation: 中文翻译
            phonetic: 音标（可选）
            group_id: 分组ID（可选）
            example: 例句（可选）
            
        Returns:
            是否添加成功
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO words (word, translation, phonetic, group_id, example)
                VALUES (?, ?, ?, ?, ?)
            ''', (word.lower().strip(), translation, phonetic, group_id, example))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            # 单词已存在，更新翻译
            return self.update_word(word, translation, phonetic, group_id, example)
        except Exception as e:
            print(f"添加单词失败: {e}")
            return False
    
    def update_word(self, word: str, translation: str, phonetic: str = "",
                    group_id: int = None, example: str = "") -> bool:
        """更新单词信息"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE words 
                SET translation = ?, phonetic = ?, group_id = ?, example = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE word = ?
            ''', (translation, phonetic, group_id, example, word.lower().strip()))
            self.conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"更新单词失败: {e}")
            return False
    
    def update_word_group(self, word_id: int, group_id: int) -> bool:
        """更新单词的分组"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "UPDATE words SET group_id = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (group_id, word_id)
            )
            self.conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"更新单词分组失败: {e}")
            return False
    
    def delete_word(self, word_id: int) -> bool:
        """删除单词"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('DELETE FROM words WHERE id = ?', (word_id,))
            self.conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"删除单词失败: {e}")
            return False
    
    def get_all_words(self, group_id: int = None) -> List[Tuple]:
        """
        获取所有单词
        
        Args:
            group_id: 可选，按分组筛选
            
        Returns:
            单词列表 [(id, word, translation, phonetic, example, group_id, group_name, group_color, created_at), ...]
        """
        try:
            cursor = self.conn.cursor()
            if group_id is not None:
                cursor.execute('''
                    SELECT w.id, w.word, w.translation, w.phonetic, w.example,
                           w.group_id, g.name, g.color, w.created_at
                    FROM words w
                    LEFT JOIN groups g ON w.group_id = g.id
                    WHERE w.group_id = ?
                    ORDER BY w.created_at DESC
                ''', (group_id,))
            else:
                cursor.execute('''
                    SELECT w.id, w.word, w.translation, w.phonetic, w.example,
                           w.group_id, g.name, g.color, w.created_at
                    FROM words w
                    LEFT JOIN groups g ON w.group_id = g.id
                    ORDER BY w.created_at DESC
                ''')
            return cursor.fetchall()
        except Exception as e:
            print(f"获取单词列表失败: {e}")
            return []
    
    def search_words(self, keyword: str, group_id: int = None) -> List[Tuple]:
        """搜索单词"""
        try:
            cursor = self.conn.cursor()
            if group_id is not None:
                cursor.execute('''
                    SELECT w.id, w.word, w.translation, w.phonetic, w.example,
                           w.group_id, g.name, g.color, w.created_at
                    FROM words w
                    LEFT JOIN groups g ON w.group_id = g.id
                    WHERE (w.word LIKE ? OR w.translation LIKE ?) AND w.group_id = ?
                    ORDER BY w.created_at DESC
                ''', (f'%{keyword}%', f'%{keyword}%', group_id))
            else:
                cursor.execute('''
                    SELECT w.id, w.word, w.translation, w.phonetic, w.example,
                           w.group_id, g.name, g.color, w.created_at
                    FROM words w
                    LEFT JOIN groups g ON w.group_id = g.id
                    WHERE w.word LIKE ? OR w.translation LIKE ?
                    ORDER BY w.created_at DESC
                ''', (f'%{keyword}%', f'%{keyword}%'))
            return cursor.fetchall()
        except Exception as e:
            print(f"搜索单词失败: {e}")
            return []
    
    def word_exists(self, word: str) -> bool:
        """检查单词是否已存在"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('SELECT 1 FROM words WHERE word = ?', (word.lower().strip(),))
            return cursor.fetchone() is not None
        except Exception as e:
            print(f"检查单词失败: {e}")
            return False
    
    def get_word_count(self) -> int:
        """获取单词总数"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM words')
            result = cursor.fetchone()
            return result[0] if result else 0
        except Exception as e:
            print(f"获取单词数量失败: {e}")
            return 0
    
    # ==================== 统计功能 ====================
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取学习统计数据"""
        try:
            cursor = self.conn.cursor()
            stats = {}
            
            # 总单词数
            cursor.execute("SELECT COUNT(*) FROM words")
            stats['total_words'] = cursor.fetchone()[0]
            
            # 今日新增
            today = datetime.now().strftime('%Y-%m-%d')
            cursor.execute(
                "SELECT COUNT(*) FROM words WHERE date(created_at) = ?",
                (today,)
            )
            stats['today_added'] = cursor.fetchone()[0]
            
            # 本周新增
            week_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
            cursor.execute(
                "SELECT COUNT(*) FROM words WHERE date(created_at) >= ?",
                (week_ago,)
            )
            stats['week_added'] = cursor.fetchone()[0]
            
            # 本月新增
            month_ago = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
            cursor.execute(
                "SELECT COUNT(*) FROM words WHERE date(created_at) >= ?",
                (month_ago,)
            )
            stats['month_added'] = cursor.fetchone()[0]
            
            # 分组统计
            cursor.execute('''
                SELECT g.name, g.color, COUNT(w.id)
                FROM groups g
                LEFT JOIN words w ON g.id = w.group_id
                GROUP BY g.id
            ''')
            stats['group_stats'] = cursor.fetchall()
            
            # 最近7天每日新增趋势
            cursor.execute('''
                SELECT date(created_at) as day, COUNT(*) as count
                FROM words
                WHERE date(created_at) >= date('now', '-7 days')
                GROUP BY date(created_at)
                ORDER BY day
            ''')
            stats['daily_trend'] = cursor.fetchall()
            
            # 最近添加的5个单词
            cursor.execute('''
                SELECT word, translation, created_at
                FROM words
                ORDER BY created_at DESC
                LIMIT 5
            ''')
            stats['recent_words'] = cursor.fetchall()
            
            return stats
        except Exception as e:
            print(f"获取统计数据失败: {e}")
            return {
                'total_words': 0,
                'today_added': 0,
                'week_added': 0,
                'month_added': 0,
                'group_stats': [],
                'daily_trend': [],
                'recent_words': []
            }
    
    # ==================== 导入导出 ====================
    
    def get_all_words_for_export(self) -> List[Dict]:
        """获取所有单词用于导出"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                SELECT w.word, w.translation, w.phonetic, w.example, g.name, w.created_at
                FROM words w
                LEFT JOIN groups g ON w.group_id = g.id
                ORDER BY w.created_at DESC
            ''')
            rows = cursor.fetchall()
            return [
                {
                    'word': r[0],
                    'translation': r[1],
                    'phonetic': r[2] or '',
                    'example': r[3] or '',
                    'group': r[4] or '',
                    'created_at': r[5]
                }
                for r in rows
            ]
        except Exception as e:
            print(f"导出数据失败: {e}")
            return []
    
    def import_words(self, words: List[Dict]) -> Tuple[int, int]:
        """
        批量导入单词
        
        Args:
            words: 单词列表，每个元素为字典 {word, translation, phonetic, example, group}
            
        Returns:
            (成功数, 跳过数)
        """
        success = 0
        skipped = 0
        
        try:
            cursor = self.conn.cursor()
            
            for w in words:
                word = w.get('word', '').strip().lower()
                if not word:
                    skipped += 1
                    continue
                
                translation = w.get('translation', '')
                phonetic = w.get('phonetic', '')
                example = w.get('example', '')
                group_name = w.get('group', '')
                
                # 查找或创建分组
                group_id = None
                if group_name:
                    cursor.execute("SELECT id FROM groups WHERE name = ?", (group_name,))
                    result = cursor.fetchone()
                    if result:
                        group_id = result[0]
                    else:
                        cursor.execute("INSERT INTO groups (name) VALUES (?)", (group_name,))
                        group_id = cursor.lastrowid
                
                # 插入或更新单词
                try:
                    cursor.execute('''
                        INSERT INTO words (word, translation, phonetic, example, group_id)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (word, translation, phonetic, example, group_id))
                    success += 1
                except sqlite3.IntegrityError:
                    # 单词已存在，更新
                    cursor.execute('''
                        UPDATE words 
                        SET translation = ?, phonetic = ?, example = ?, group_id = ?,
                            updated_at = CURRENT_TIMESTAMP
                        WHERE word = ?
                    ''', (translation, phonetic, example, group_id, word))
                    success += 1
            
            self.conn.commit()
        except Exception as e:
            print(f"导入失败: {e}")
        
        return success, skipped
    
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
