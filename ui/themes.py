"""
主题样式模块 - 精简版
定义浅色和深色主题的 QSS 样式
"""


class Themes:
    """主题样式定义"""
    
    # 浅色主题
    LIGHT = """
        /* 主窗口 */
        QMainWindow {
            background-color: #f5f5f5;
        }
        
        /* 菜单栏 */
        QMenuBar {
            background-color: #ffffff;
            border-bottom: 1px solid #e0e0e0;
            padding: 3px;
        }
        QMenuBar::item {
            padding: 4px 8px;
            background: transparent;
        }
        QMenuBar::item:selected {
            background-color: #e8f0fe;
            border-radius: 4px;
        }
        QMenu {
            background-color: #ffffff;
            border: 1px solid #e0e0e0;
            border-radius: 4px;
            padding: 4px;
        }
        QMenu::item {
            padding: 6px 20px;
            border-radius: 4px;
        }
        QMenu::item:selected {
            background-color: #e8f0fe;
        }
        
        /* 输入框架 */
        QFrame#inputFrame {
            background-color: white;
            border-radius: 8px;
            border: 1px solid #e0e0e0;
        }
        
        /* 输入框 */
        QLineEdit {
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 6px 10px;
            font-size: 13px;
            background-color: white;
        }
        QLineEdit:focus {
            border-color: #4a90d9;
        }
        
        /* 下拉框 */
        QComboBox {
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 6px 10px;
            font-size: 13px;
            background-color: white;
        }
        QComboBox:focus {
            border-color: #4a90d9;
        }
        QComboBox::drop-down {
            border: none;
            width: 20px;
        }
        QComboBox QAbstractItemView {
            background-color: white;
            border: 1px solid #ddd;
            selection-background-color: #e8f0fe;
        }
        
        /* 按钮 */
        QPushButton {
            background-color: #4a90d9;
            color: white;
            border: none;
            border-radius: 5px;
            padding: 6px 12px;
            font-size: 13px;
            min-width: 50px;
        }
        QPushButton:hover {
            background-color: #357abd;
        }
        QPushButton:pressed {
            background-color: #2a5f8f;
        }
        QPushButton:disabled {
            background-color: #cccccc;
        }
        QPushButton#addBtn {
            background-color: #5cb85c;
        }
        QPushButton#addBtn:hover {
            background-color: #4cae4c;
        }
        QPushButton#deleteBtn {
            background-color: #d9534f;
            padding: 0px;
            min-width: 20px;
            min-height: 18px;
            border-radius: 0px;
        }
        QPushButton#deleteBtn:hover {
            background-color: #c9302c;
        }
        QPushButton#speakBtn {
            background-color: #5bc0de;
            padding: 0px;
            min-width: 20px;
            min-height: 18px;
            border-radius: 0px;
        }
        QPushButton#speakBtn:hover {
            background-color: #46b8da;
        }
        QPushButton#themeBtn {
            background-color: #f0f0f0;
            color: #333;
            border: 1px solid #ddd;
        }
        QPushButton#themeBtn:hover {
            background-color: #e0e0e0;
        }
        
        /* 表格 */
        QTableWidget {
            background-color: white;
            border: 1px solid #ddd;
            border-radius: 5px;
            gridline-color: #eee;
            font-size: 13px;
        }
        QTableWidget::item {
            padding: 6px;
        }
        QTableWidget::item:selected {
            background-color: #e8f0fe;
            color: #333;
        }
        QHeaderView::section {
            background-color: #f8f8f8;
            padding: 8px;
            border: none;
            border-bottom: 1px solid #ddd;
            font-weight: bold;
            font-size: 13px;
        }
        
        /* 状态栏 */
        QStatusBar {
            background-color: #f8f8f8;
            color: #666;
            border-top: 1px solid #e0e0e0;
            font-size: 12px;
        }
        
        /* 滚动条 */
        QScrollBar:vertical {
            background-color: #f5f5f5;
            width: 8px;
            border-radius: 4px;
        }
        QScrollBar::handle:vertical {
            background-color: #c0c0c0;
            border-radius: 4px;
            min-height: 30px;
        }
        QScrollBar::handle:vertical:hover {
            background-color: #a0a0a0;
        }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            height: 0px;
        }
        
        /* 对话框 */
        QDialog {
            background-color: #ffffff;
        }
        
        /* 统计卡片 */
        QFrame#statsCard {
            background-color: #ffffff;
            border-radius: 8px;
            border: 1px solid #e0e0e0;
        }
        QScrollArea {
        background-color: #f5f5f5;
        border: none;
        }
        
    """
    
    # 深色主题
    DARK = """
        /* 主窗口 */
        QMainWindow {
            background-color: #1e1e1e;
        }
        
        /* 菜单栏 */
        QMenuBar {
            background-color: #252526;
            border-bottom: 1px solid #3c3c3c;
            padding: 3px;
            color: #cccccc;
        }
        QMenuBar::item {
            padding: 4px 8px;
            background: transparent;
        }
        QMenuBar::item:selected {
            background-color: #094771;
            border-radius: 4px;
        }
        QMenu {
            background-color: #252526;
            border: 1px solid #3c3c3c;
            border-radius: 4px;
            padding: 4px;
            color: #cccccc;
        }
        QMenu::item {
            padding: 6px 20px;
            border-radius: 4px;
        }
        QMenu::item:selected {
            background-color: #094771;
        }
        
        /* 输入框架 */
        QFrame#inputFrame {
            background-color: #252526;
            border-radius: 8px;
            border: 1px solid #3c3c3c;
        }
        
        /* 输入框 */
        QLineEdit {
            border: 1px solid #3c3c3c;
            border-radius: 5px;
            padding: 6px 10px;
            font-size: 13px;
            background-color: #3c3c3c;
            color: #e0e0e0;
        }
        QLineEdit:focus {
            border-color: #0078d4;
        }
        
        /* 下拉框 */
        QComboBox {
            border: 1px solid #3c3c3c;
            border-radius: 5px;
            padding: 6px 10px;
            font-size: 13px;
            background-color: #3c3c3c;
            color: #e0e0e0;
        }
        QComboBox:focus {
            border-color: #0078d4;
        }
        QComboBox::drop-down {
            border: none;
            width: 20px;
        }
        QComboBox QAbstractItemView {
            background-color: #3c3c3c;
            border: 1px solid #555;
            color: #e0e0e0;
            selection-background-color: #094771;
        }
        
        /* 按钮 */
        QPushButton {
            background-color: #0078d4;
            color: white;
            border: none;
            border-radius: 5px;
            padding: 6px 12px;
            font-size: 13px;
            min-width: 50px;
        }
        QPushButton:hover {
            background-color: #1a86d8;
        }
        QPushButton:pressed {
            background-color: #005a9e;
        }
        QPushButton:disabled {
            background-color: #555555;
            color: #888888;
        }
        QPushButton#addBtn {
            background-color: #107c10;
        }
        QPushButton#addBtn:hover {
            background-color: #0e8c0e;
        }
        QPushButton#deleteBtn {
            background-color: #d13438;
            padding: 0px;
            min-width: 20px;
            min-height: 18px;
            border-radius: 0px;
        }
        QPushButton#deleteBtn:hover {
            background-color: #e81123;
        }
        QPushButton#speakBtn {
            background-color: #00b7c3;
            padding: 0px;
            min-width: 20px;
            min-height: 18px;
            border-radius: 0px;
        }
        QPushButton#speakBtn:hover {
            background-color: #00c9d6;
        }
        QPushButton#themeBtn {
            background-color: #3c3c3c;
            color: #e0e0e0;
            border: 1px solid #555;
        }
        QPushButton#themeBtn:hover {
            background-color: #4c4c4c;
        }
        
        /* 表格 */
        QTableWidget {
            background-color: #1e1e1e;
            border: 1px solid #3c3c3c;
            border-radius: 5px;
            gridline-color: #3c3c3c;
            color: #e0e0e0;
            font-size: 13px;
        }
        QTableWidget::item {
            padding: 6px;
        }
        QTableWidget::item:alternate {
            background-color: #252526;
        }
        QTableWidget::item:selected {
            background-color: #094771;
            color: #ffffff;
        }
        QHeaderView::section {
            background-color: #252526;
            color: #e0e0e0;
            padding: 8px;
            border: none;
            border-bottom: 1px solid #3c3c3c;
            font-weight: bold;
            font-size: 13px;
        }
        
        /* 状态栏 */
        QStatusBar {
            background-color: #007acc;
            color: #ffffff;
            font-size: 12px;
        }
        
        /* 滚动条 */
        QScrollBar:vertical {
            background-color: #1e1e1e;
            width: 8px;
            border-radius: 4px;
        }
        QScrollBar::handle:vertical {
            background-color: #5a5a5a;
            border-radius: 4px;
            min-height: 30px;
        }
        QScrollBar::handle:vertical:hover {
            background-color: #7a7a7a;
        }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            height: 0px;
        }
        
        /* 对话框 */
        QDialog {
            background-color: #252526;
            color: #e0e0e0;
        }
        
        /* 标签 */
        QLabel {
            color: #e0e0e0;
        }
        
        /* 统计卡片 */
        QFrame#statsCard {
            background-color: #252526;
            border-radius: 8px;
            border: 1px solid #3c3c3c;
        }
        QScrollArea {
        background-color: #1e1e1e;
        border: none;
        }
        QWidget#scrollContent {
            background-color: #1e1e1e;
        }
    """
    
    @classmethod
    def get_theme(cls, theme_name: str) -> str:
        """获取主题样式"""
        if theme_name == 'dark':
            return cls.DARK
        return cls.LIGHT
