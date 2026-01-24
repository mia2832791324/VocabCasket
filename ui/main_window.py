"""
主窗口界面模块
使用 PyQt5 实现单词记录本的用户界面
"""

import sys
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QLabel, QMessageBox, QHeaderView, QFrame, QStatusBar
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QIcon

# 导入服务
sys.path.insert(0, '..')
from services.database import get_database
from services.translator import get_translator
from services.tts import get_tts


class TranslateThread(QThread):
    """翻译线程，避免阻塞 UI"""
    finished = pyqtSignal(dict)
    
    def __init__(self, word: str):
        super().__init__()
        self.word = word
    
    def run(self):
        translator = get_translator()
        result = translator.translate(self.word)
        self.finished.emit(result)


class MainWindow(QMainWindow):
    """主窗口类"""
    
    def __init__(self):
        super().__init__()
        self.db = get_database()
        self.tts = get_tts()
        self.translate_thread = None
        
        self._init_ui()
        self._load_words()
    
    def _init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle("单词记录本")
        self.setMinimumSize(700, 500)
        self.resize(800, 600)
        
        # 设置样式
        self._apply_styles()
        
        # 主窗口部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title_label = QLabel("单词记录本")
        title_label.setObjectName("titleLabel")
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)
        
        # 输入区域
        input_frame = QFrame()
        input_frame.setObjectName("inputFrame")
        input_layout = QHBoxLayout(input_frame)
        input_layout.setSpacing(10)
        
        # 单词输入框
        self.word_input = QLineEdit()
        self.word_input.setPlaceholderText("输入英文单词...")
        self.word_input.setMinimumHeight(40)
        self.word_input.returnPressed.connect(self._on_add_word)
        input_layout.addWidget(self.word_input, stretch=3)
        
        # 翻译显示框
        self.translation_input = QLineEdit()
        self.translation_input.setPlaceholderText("翻译将显示在这里...")
        self.translation_input.setMinimumHeight(40)
        input_layout.addWidget(self.translation_input, stretch=3)
        
        # 发音按钮
        self.speak_btn = QPushButton("发音")
        self.speak_btn.setMinimumHeight(40)
        self.speak_btn.setMinimumWidth(60)
        self.speak_btn.clicked.connect(self._on_speak)
        input_layout.addWidget(self.speak_btn)
        
        # 翻译按钮
        self.translate_btn = QPushButton("翻译")
        self.translate_btn.setMinimumHeight(40)
        self.translate_btn.setMinimumWidth(60)
        self.translate_btn.clicked.connect(self._on_translate)
        input_layout.addWidget(self.translate_btn)
        
        # 添加按钮
        self.add_btn = QPushButton("添加")
        self.add_btn.setMinimumHeight(40)
        self.add_btn.setMinimumWidth(60)
        self.add_btn.setObjectName("addBtn")
        self.add_btn.clicked.connect(self._on_add_word)
        input_layout.addWidget(self.add_btn)
        
        main_layout.addWidget(input_frame)
        
        # 搜索区域
        search_layout = QHBoxLayout()
        search_label = QLabel("搜索:")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("输入关键词搜索...")
        self.search_input.setMinimumHeight(35)
        self.search_input.textChanged.connect(self._on_search)
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        main_layout.addLayout(search_layout)
        
        # 单词列表表格
        self.word_table = QTableWidget()
        self.word_table.setColumnCount(4)
        self.word_table.setHorizontalHeaderLabels(["单词", "翻译", "音标", "操作"])
        self.word_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.word_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.word_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.word_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.word_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.word_table.setAlternatingRowColors(True)
        self.word_table.verticalHeader().setVisible(False)
        main_layout.addWidget(self.word_table)
        
        # 状态栏
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self._update_status()
    
    def _apply_styles(self):
        """应用界面样式"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            
            QLabel#titleLabel {
                font-size: 24px;
                font-weight: bold;
                color: #333;
                padding: 10px;
            }
            
            QFrame#inputFrame {
                background-color: white;
                border-radius: 8px;
                padding: 10px;
            }
            
            QLineEdit {
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 8px 12px;
                font-size: 14px;
                background-color: white;
            }
            
            QLineEdit:focus {
                border-color: #4a90d9;
            }
            
            QPushButton {
                background-color: #4a90d9;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 16px;
                font-size: 14px;
            }
            
            QPushButton:hover {
                background-color: #357abd;
            }
            
            QPushButton:pressed {
                background-color: #2a5f8f;
            }
            
            QPushButton#addBtn {
                background-color: #5cb85c;
            }
            
            QPushButton#addBtn:hover {
                background-color: #4cae4c;
            }
            
            QPushButton#deleteBtn {
                background-color: #d9534f;
                padding: 5px 10px;
            }
            
            QPushButton#deleteBtn:hover {
                background-color: #c9302c;
            }
            
            QPushButton#speakBtn {
                background-color: #5bc0de;
                padding: 5px 10px;
            }
            
            QPushButton#speakBtn:hover {
                background-color: #46b8da;
            }
            
            QTableWidget {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 5px;
                gridline-color: #eee;
            }
            
            QTableWidget::item {
                padding: 8px;
            }
            
            QHeaderView::section {
                background-color: #f8f8f8;
                padding: 10px;
                border: none;
                border-bottom: 1px solid #ddd;
                font-weight: bold;
            }
            
            QStatusBar {
                background-color: #f8f8f8;
                color: #666;
            }
        """)
    
    def _load_words(self):
        """加载所有单词到表格"""
        words = self.db.get_all_words()
        self._display_words(words)
    
    def _display_words(self, words):
        """显示单词列表"""
        self.word_table.setRowCount(0)
        
        for row_idx, word_data in enumerate(words):
            word_id, word, translation, phonetic, _, _ = word_data
            
            self.word_table.insertRow(row_idx)
            
            # 单词
            word_item = QTableWidgetItem(word)
            word_item.setData(Qt.UserRole, word_id)
            self.word_table.setItem(row_idx, 0, word_item)
            
            # 翻译
            self.word_table.setItem(row_idx, 1, QTableWidgetItem(translation or ""))
            
            # 音标
            self.word_table.setItem(row_idx, 2, QTableWidgetItem(phonetic or ""))
            
            # 操作按钮
            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(5, 2, 5, 2)
            btn_layout.setSpacing(5)
            
            # 发音按钮
            speak_btn = QPushButton("播放")
            speak_btn.setObjectName("speakBtn")
            speak_btn.clicked.connect(lambda checked, w=word: self._speak_word(w))
            btn_layout.addWidget(speak_btn)
            
            # 删除按钮
            delete_btn = QPushButton("删除")
            delete_btn.setObjectName("deleteBtn")
            delete_btn.clicked.connect(lambda checked, wid=word_id: self._on_delete_word(wid))
            btn_layout.addWidget(delete_btn)
            
            self.word_table.setCellWidget(row_idx, 3, btn_widget)
        
        self._update_status()
    
    def _on_translate(self):
        """翻译按钮点击事件"""
        word = self.word_input.text().strip()
        
        if not word:
            QMessageBox.warning(self, "提示", "请输入要翻译的单词")
            return
        
        self.translate_btn.setEnabled(False)
        self.translate_btn.setText("翻译中...")
        self.translation_input.setText("正在翻译...")
        
        # 启动翻译线程
        self.translate_thread = TranslateThread(word)
        self.translate_thread.finished.connect(self._on_translate_finished)
        self.translate_thread.start()
    
    def _on_translate_finished(self, result):
        """翻译完成回调"""
        self.translate_btn.setEnabled(True)
        self.translate_btn.setText("翻译")
        
        if result['success']:
            self.translation_input.setText(result['translation'])
            self.statusBar.showMessage(f"翻译成功", 3000)
        else:
            self.translation_input.setText("")
            QMessageBox.warning(self, "翻译失败", result['error'])
    
    def _on_add_word(self):
        """添加单词按钮点击事件"""
        word = self.word_input.text().strip()
        translation = self.translation_input.text().strip()
        
        if not word:
            QMessageBox.warning(self, "提示", "请输入单词")
            return
        
        if not translation:
            # 如果没有翻译，先翻译
            self._on_translate()
            return
        
        # 添加到数据库
        if self.db.add_word(word, translation):
            self.statusBar.showMessage(f"已添加: {word}", 3000)
            self.word_input.clear()
            self.translation_input.clear()
            self._load_words()
        else:
            QMessageBox.warning(self, "错误", "添加失败，请重试")
    
    def _on_delete_word(self, word_id):
        """删除单词"""
        reply = QMessageBox.question(
            self, "确认删除", 
            "确定要删除这个单词吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            if self.db.delete_word(word_id):
                self.statusBar.showMessage("删除成功", 3000)
                self._load_words()
            else:
                QMessageBox.warning(self, "错误", "删除失败")
    
    def _on_speak(self):
        """发音按钮点击事件"""
        word = self.word_input.text().strip()
        if word:
            self._speak_word(word)
        else:
            QMessageBox.warning(self, "提示", "请输入要发音的单词")
    
    def _speak_word(self, word: str):
        """播放单词发音"""
        if self.tts.speak(word):
            self.statusBar.showMessage(f"正在播放: {word}", 2000)
        else:
            self.statusBar.showMessage("播放失败或正在播放中", 2000)
    
    def _on_search(self):
        """搜索框文本变化事件"""
        keyword = self.search_input.text().strip()
        
        if keyword:
            words = self.db.search_words(keyword)
        else:
            words = self.db.get_all_words()
        
        self._display_words(words)
    
    def _update_status(self):
        """更新状态栏"""
        count = self.db.get_word_count()
        self.statusBar.showMessage(f"共 {count} 个单词")
    
    def closeEvent(self, event):
        """窗口关闭事件"""
        self.db.close()
        event.accept()
