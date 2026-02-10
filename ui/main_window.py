"""
主窗口界面模块 - 精简版
使用 PyQt5 实现单词记录本的用户界面
优化小窗口显示，统计功能移至独立对话框
"""

import sys
import os

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)


def get_resource_path(relative_path):
    """获取资源文件路径，支持 PyInstaller 打包"""
    if hasattr(sys, '_MEIPASS'):
        # PyInstaller 打包后的临时目录
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(project_root, relative_path)

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QLabel, QMessageBox, QHeaderView, QFrame, QStatusBar,
    QComboBox, QMenu, QMenuBar, QAction, QShortcut, QToolBar,
    QStyle
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt5.QtGui import QFont, QColor, QKeySequence, QIcon

from services.database import get_database
from services.translator import get_translator
from services.tts import get_tts
from services.config import get_config
from ui.themes import Themes
from ui.dialogs import GroupDialog, ImportExportDialog, EditWordDialog
from ui.stats_dialog import StatsDialog


class TranslateThread(QThread):
    """翻译线程"""
    finished = pyqtSignal(dict)
    
    def __init__(self, word: str):
        super().__init__()
        self.word = word
    
    def run(self):
        translator = get_translator()
        result = translator.translate(self.word)
        self.finished.emit(result)


class MainWindow(QMainWindow):
    """主窗口类 - 精简版"""
    
    def __init__(self):
        super().__init__()
        self.db = get_database()
        self.tts = get_tts()
        self.config = get_config()
        self.translate_thread = None
        self.current_group_id = None
        
        self._init_ui()
        self._setup_shortcuts()
        self._apply_theme()
        self._load_groups()
        self._load_words()
    
    def _init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle("拾词匣子")
        self.setMinimumSize(600, 400)
        self.resize(
            self.config.get('window_width', 800),
            self.config.get('window_height', 550)
        )
        
        # 设置窗口图标（任务栏图标）
        icon_path = get_resource_path('app_icon.ico')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        # 创建菜单栏
        self._create_menu_bar()
        
        # 主窗口部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(15, 10, 15, 10)
        
        # ========== 工具栏区域 ==========
        toolbar_layout = QHBoxLayout()
        toolbar_layout.setSpacing(8)
        
        # 分组筛选
        self.group_filter = QComboBox()
        self.group_filter.setMinimumWidth(120)
        self.group_filter.setMinimumHeight(32)
        self.group_filter.currentIndexChanged.connect(self._on_group_filter_changed)
        toolbar_layout.addWidget(self.group_filter)
        
        toolbar_layout.addStretch()
        
        # 统计按钮
        self.stats_btn = QPushButton("统计")
        self.stats_btn.setMinimumHeight(32)
        self.stats_btn.setToolTip("查看学习统计 (Ctrl+D)")
        self.stats_btn.clicked.connect(self._show_stats_dialog)
        toolbar_layout.addWidget(self.stats_btn)
        
        # 主题按钮
        self.theme_btn = QPushButton("主题")
        self.theme_btn.setMinimumHeight(32)
        self.theme_btn.setObjectName("themeBtn")
        self.theme_btn.setToolTip("切换主题 (Ctrl+T)")
        self.theme_btn.clicked.connect(self._toggle_theme)
        toolbar_layout.addWidget(self.theme_btn)
        
        # 管理按钮
        self.manage_btn = QPushButton("管理")
        self.manage_btn.setMinimumHeight(32)
        self.manage_btn.setToolTip("管理分组 (Ctrl+G)")
        self.manage_btn.clicked.connect(self._show_group_dialog)
        toolbar_layout.addWidget(self.manage_btn)
        
        main_layout.addLayout(toolbar_layout)
        
        # ========== 输入区域 ==========
        input_frame = QFrame()
        input_frame.setObjectName("inputFrame")
        input_layout = QVBoxLayout(input_frame)
        input_layout.setSpacing(8)
        input_layout.setContentsMargins(12, 12, 12, 12)
        
        # 第一行：输入框
        row1 = QHBoxLayout()
        row1.setSpacing(10)
        
        self.word_input = QLineEdit()
        self.word_input.setPlaceholderText("输入英文单词...")
        self.word_input.setMinimumHeight(36)
        self.word_input.returnPressed.connect(self._on_translate)
        row1.addWidget(self.word_input, stretch=1)
        
        self.translation_input = QLineEdit()
        self.translation_input.setPlaceholderText("翻译...")
        self.translation_input.setMinimumHeight(36)
        row1.addWidget(self.translation_input, stretch=1)
        
        input_layout.addLayout(row1)
        
        # 第二行：按钮
        row2 = QHBoxLayout()
        row2.setSpacing(8)
        
        # 分组选择
        self.group_combo = QComboBox()
        self.group_combo.setMinimumHeight(34)
        self.group_combo.setMinimumWidth(100)
        row2.addWidget(self.group_combo)
        
        row2.addStretch()
        
        # 发音按钮
        self.speak_btn = QPushButton("发音")
        self.speak_btn.setMinimumHeight(34)
        self.speak_btn.clicked.connect(self._on_speak)
        row2.addWidget(self.speak_btn)
        
        # 翻译按钮
        self.translate_btn = QPushButton("翻译")
        self.translate_btn.setMinimumHeight(34)
        self.translate_btn.clicked.connect(self._on_translate)
        row2.addWidget(self.translate_btn)
        
        # 添加按钮
        self.add_btn = QPushButton("添加")
        self.add_btn.setMinimumHeight(34)
        self.add_btn.setObjectName("addBtn")
        self.add_btn.clicked.connect(self._on_add_word)
        row2.addWidget(self.add_btn)
        
        input_layout.addLayout(row2)
        main_layout.addWidget(input_frame)
        
        # ========== 搜索区域 ==========
        search_layout = QHBoxLayout()
        search_layout.setSpacing(8)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("搜索单词或翻译...")
        self.search_input.setMinimumHeight(32)
        self.search_input.textChanged.connect(self._on_search)
        search_layout.addWidget(self.search_input)
        
        main_layout.addLayout(search_layout)
        
        # ========== 单词列表表格 (3列精简) ==========
        self.word_table = QTableWidget()
        self.word_table.setColumnCount(3)
        self.word_table.setHorizontalHeaderLabels(["单词", "翻译", "操作"])
        self.word_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.word_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.word_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.word_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.word_table.setAlternatingRowColors(True)
        self.word_table.verticalHeader().setVisible(False)
        self.word_table.doubleClicked.connect(self._on_word_double_clicked)
        main_layout.addWidget(self.word_table)
        
        # 状态栏
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self._update_status()
    
    def _create_menu_bar(self):
        """创建菜单栏"""
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu("文件")
        
        import_action = QAction("导入单词", self)
        import_action.setShortcut("Ctrl+I")
        import_action.triggered.connect(self._show_import_dialog)
        file_menu.addAction(import_action)
        
        export_action = QAction("导出单词", self)
        export_action.setShortcut("Ctrl+E")
        export_action.triggered.connect(self._show_export_dialog)
        file_menu.addAction(export_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("退出", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 编辑菜单
        edit_menu = menubar.addMenu("编辑")
        
        add_action = QAction("添加单词", self)
        add_action.setShortcut("Ctrl+N")
        add_action.triggered.connect(lambda: self.word_input.setFocus())
        edit_menu.addAction(add_action)
        
        group_action = QAction("管理分组", self)
        group_action.setShortcut("Ctrl+G")
        group_action.triggered.connect(self._show_group_dialog)
        edit_menu.addAction(group_action)
        
        # 视图菜单
        view_menu = menubar.addMenu("视图")
        
        stats_action = QAction("学习统计", self)
        stats_action.setShortcut("Ctrl+D")
        stats_action.triggered.connect(self._show_stats_dialog)
        view_menu.addAction(stats_action)
        
        theme_action = QAction("切换主题", self)
        theme_action.setShortcut("Ctrl+T")
        theme_action.triggered.connect(self._toggle_theme)
        view_menu.addAction(theme_action)
        
        view_menu.addSeparator()
        
        refresh_action = QAction("刷新", self)
        refresh_action.setShortcut("F5")
        refresh_action.triggered.connect(self._refresh_all)
        view_menu.addAction(refresh_action)
    
    def _setup_shortcuts(self):
        """设置快捷键"""
        QShortcut(QKeySequence("Ctrl+F"), self).activated.connect(
            lambda: self.search_input.setFocus()
        )
    
    def _apply_theme(self):
        """应用主题样式"""
        theme_name = self.config.get_theme()
        self.setStyleSheet(Themes.get_theme(theme_name))
        
        if theme_name == 'dark':
            self.theme_btn.setText("浅色")
        else:
            self.theme_btn.setText("深色")
    
    def _toggle_theme(self):
        """切换主题"""
        new_theme = self.config.toggle_theme()
        self._apply_theme()
        self.statusBar.showMessage(
            f"已切换到{'深色' if new_theme == 'dark' else '浅色'}主题", 2000
        )
    
    def _load_groups(self):
        """加载分组列表"""
        self.group_filter.clear()
        self.group_combo.clear()
        
        # 筛选下拉框
        self.group_filter.addItem("全部分组", None)
        # 添加下拉框
        self.group_combo.addItem("选择分组", None)
        
        groups = self.db.get_all_groups()
        for group_id, name, color, word_count in groups:
            self.group_filter.addItem(f"{name} ({word_count})", group_id)
            self.group_combo.addItem(name, group_id)
    
    def _load_words(self):
        """加载单词到表格"""
        keyword = self.search_input.text().strip()
        
        if keyword:
            words = self.db.search_words(keyword, self.current_group_id)
        else:
            words = self.db.get_all_words(self.current_group_id)
        
        self._display_words(words)
    
    def _display_words(self, words):
        """显示单词列表 (3列精简版)"""
        self.word_table.setRowCount(0)
        
        for row_idx, word_data in enumerate(words):
            word_id = word_data[0]
            word = word_data[1]
            translation = word_data[2] or ''
            
            self.word_table.insertRow(row_idx)
            
            # 单词
            word_item = QTableWidgetItem(word)
            word_item.setData(Qt.UserRole, word_data)
            self.word_table.setItem(row_idx, 0, word_item)
            
            # 翻译
            self.word_table.setItem(row_idx, 1, QTableWidgetItem(translation))
            
            # 操作按钮
            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(2, 0, 2, 0)
            btn_layout.setSpacing(2)
            
            # 播放按钮 - 使用内置播放图标
            speak_btn = QPushButton()
            speak_btn.setObjectName("speakBtn")
            speak_btn.setIcon(self.style().standardIcon(QStyle.SP_MediaPlay))
            speak_btn.setFixedSize(22, 20)
            speak_btn.setIconSize(QSize(14, 14))
            speak_btn.setToolTip("播放发音")
            speak_btn.clicked.connect(lambda checked, w=word: self._speak_word(w))
            btn_layout.addWidget(speak_btn)
            
            # 删除按钮 - 使用内置关闭/删除图标
            delete_btn = QPushButton()
            delete_btn.setObjectName("deleteBtn")
            delete_btn.setIcon(self.style().standardIcon(QStyle.SP_DialogCloseButton))
            delete_btn.setFixedSize(22, 20)
            delete_btn.setIconSize(QSize(14, 14))
            delete_btn.setToolTip("删除单词")
            delete_btn.clicked.connect(lambda checked, wid=word_id: self._on_delete_word(wid))
            btn_layout.addWidget(delete_btn)
            
            self.word_table.setCellWidget(row_idx, 2, btn_widget)
        
        self._update_status()
    
    def _on_group_filter_changed(self, index):
        """分组筛选改变"""
        self.current_group_id = self.group_filter.currentData()
        self._load_words()
    
    def _on_translate(self):
        """翻译"""
        word = self.word_input.text().strip()
        
        if not word:
            QMessageBox.warning(self, "提示", "请输入要翻译的单词")
            return
        
        self.translate_btn.setEnabled(False)
        self.translate_btn.setText("...")
        self.translation_input.setText("翻译中...")
        
        self.translate_thread = TranslateThread(word)
        self.translate_thread.finished.connect(self._on_translate_finished)
        self.translate_thread.start()
    
    def _on_translate_finished(self, result):
        """翻译完成"""
        self.translate_btn.setEnabled(True)
        self.translate_btn.setText("翻译")
        
        if result['success']:
            self.translation_input.setText(result['translation'])
            self.statusBar.showMessage("翻译成功", 2000)
        else:
            self.translation_input.setText("")
            QMessageBox.warning(self, "翻译失败", result['error'])
    
    def _on_add_word(self):
        """添加单词"""
        word = self.word_input.text().strip()
        translation = self.translation_input.text().strip()
        
        if not word:
            QMessageBox.warning(self, "提示", "请输入单词")
            return
        
        if not translation:
            self._on_translate()
            return
        
        group_id = self.group_combo.currentData()
        
        if self.db.add_word(word, translation, "", group_id):
            self.statusBar.showMessage(f"已添加: {word}", 2000)
            self.word_input.clear()
            self.translation_input.clear()
            self.word_input.setFocus()
            self._load_words()
            self._load_groups()
        else:
            QMessageBox.warning(self, "错误", "添加失败")
    
    def _on_delete_word(self, word_id):
        """删除单词"""
        reply = QMessageBox.question(
            self, "确认", "删除此单词？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            if self.db.delete_word(word_id):
                self.statusBar.showMessage("已删除", 2000)
                self._load_words()
                self._load_groups()
    
    def _on_word_double_clicked(self, index):
        """双击编辑"""
        row = index.row()
        item = self.word_table.item(row, 0)
        if item:
            word_data = item.data(Qt.UserRole)
            dialog = EditWordDialog(self.db, word_data, self)
            if dialog.exec_():
                self._load_words()
                self._load_groups()
    
    def _on_speak(self):
        """发音"""
        word = self.word_input.text().strip()
        if word:
            self._speak_word(word)
        else:
            QMessageBox.warning(self, "提示", "请输入单词")
    
    def _speak_word(self, word: str):
        """播放发音"""
        if self.tts.speak(word):
            self.statusBar.showMessage(f"播放: {word}", 1500)
    
    def _on_search(self):
        """搜索"""
        self._load_words()
    
    def _show_group_dialog(self):
        """分组管理"""
        dialog = GroupDialog(self.db, self)
        dialog.group_changed.connect(self._on_group_changed)
        dialog.exec_()
    
    def _on_group_changed(self):
        """分组变更"""
        self._load_groups()
        self._load_words()
    
    def _show_stats_dialog(self):
        """显示统计对话框"""
        dialog = StatsDialog(self.db, self)
        dialog.exec_()
    
    def _show_import_dialog(self):
        """导入"""
        dialog = ImportExportDialog(self.db, self, mode='import')
        dialog.import_completed.connect(lambda s, k: (self._load_groups(), self._load_words()))
        dialog.exec_()
    
    def _show_export_dialog(self):
        """导出"""
        dialog = ImportExportDialog(self.db, self, mode='export')
        dialog.exec_()
    
    def _refresh_all(self):
        """刷新"""
        self._load_groups()
        self._load_words()
        self.statusBar.showMessage("已刷新", 1500)
    
    def _update_status(self):
        """更新状态栏"""
        count = self.db.get_word_count()
        current_count = self.word_table.rowCount()
        
        if self.current_group_id:
            group = self.db.get_group_by_id(self.current_group_id)
            if group:
                self.statusBar.showMessage(f"显示 {current_count} 个 | 共 {count} 个单词 | {group[1]}")
                return
        
        self.statusBar.showMessage(f"显示 {current_count} 个 | 共 {count} 个单词")
    
    def resizeEvent(self, event):
        """窗口大小变化"""
        super().resizeEvent(event)
        self.config.set('window_width', self.width())
        self.config.set('window_height', self.height())
    
    def closeEvent(self, event):
        """关闭窗口"""
        self.db.close()
        event.accept()
