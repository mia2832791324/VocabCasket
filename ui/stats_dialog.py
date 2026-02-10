"""
统计对话框模块
独立窗口显示学习统计数据
"""

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QFrame, 
    QGridLayout, QPushButton, QScrollArea, QWidget
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPainter, QColor, QFont


class StatCard(QFrame):
    """统计卡片组件"""
    
    def __init__(self, title: str, value: str, color: str = '#4a90d9', parent=None):
        super().__init__(parent)
        self.setObjectName("statsCard")
        self._init_ui(title, value, color)
    
    def _init_ui(self, title: str, value: str, color: str):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(5)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # 数值
        self.value_label = QLabel(value)
        self.value_label.setAlignment(Qt.AlignCenter)
        self.value_label.setStyleSheet(f"color: {color}; font-size: 28px; font-weight: bold;")
        layout.addWidget(self.value_label)
        
        # 标题
        self.title_label = QLabel(title)
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setStyleSheet("font-size: 12px; color: #666;")
        layout.addWidget(self.title_label)
    
    def update_value(self, value: str):
        """更新数值"""
        self.value_label.setText(value)


class SimpleBarChart(QWidget):
    """简单条形图组件"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.data = []
        self.bar_color = QColor('#4a90d9')
        self.setMinimumHeight(100)
    
    def set_data(self, data, color: str = '#4a90d9'):
        self.data = data
        self.bar_color = QColor(color)
        self.update()
    
    def paintEvent(self, event):
        if not self.data:
            return
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        width = self.width()
        height = self.height()
        padding = 25
        chart_height = height - padding * 2
        
        max_val = max(d[1] for d in self.data) if self.data else 1
        if max_val == 0:
            max_val = 1
        
        bar_count = len(self.data)
        if bar_count == 0:
            return
        
        total_bar_width = (width - padding * 2) / bar_count
        bar_width = min(total_bar_width * 0.6, 35)
        gap = (total_bar_width - bar_width) / 2
        
        for i, (label, value) in enumerate(self.data):
            x = padding + i * total_bar_width + gap
            bar_height = (value / max_val) * (chart_height - 20)
            y = height - padding - bar_height
            
            painter.setBrush(self.bar_color)
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(int(x), int(y), int(bar_width), int(bar_height), 3, 3)
            
            painter.setPen(QColor('#666666'))
            painter.setFont(QFont('Microsoft YaHei', 8))
            painter.drawText(int(x), int(y - 3), int(bar_width), 15, Qt.AlignCenter, str(value))
            
            # 日期标签
            date_label = label[-5:] if len(label) > 5 else label
            painter.drawText(int(x - gap/2), height - 18, int(total_bar_width), 18, Qt.AlignCenter, date_label)


class StatsDialog(QDialog):
    """统计对话框"""
    
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("学习统计")
        self.setMinimumSize(500, 450)
        self.resize(550, 500)
        self._init_ui()
        self.refresh()
    
    def _init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title = QLabel("学习统计")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        layout.addWidget(title)
        
        # 滚动区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        
        scroll_content = QWidget()
        scroll_content.setObjectName("scrollContent")
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(15)
        
        # 统计卡片区域
        cards_layout = QGridLayout()
        cards_layout.setSpacing(10)
        
        self.total_card = StatCard("累计单词", "0", "#4a90d9")
        cards_layout.addWidget(self.total_card, 0, 0)
        
        self.today_card = StatCard("今日新增", "0", "#27ae60")
        cards_layout.addWidget(self.today_card, 0, 1)
        
        self.week_card = StatCard("本周新增", "0", "#e67e22")
        cards_layout.addWidget(self.week_card, 1, 0)
        
        self.month_card = StatCard("本月新增", "0", "#9b59b6")
        cards_layout.addWidget(self.month_card, 1, 1)
        
        scroll_layout.addLayout(cards_layout)
        
        # 趋势图
        trend_frame = QFrame()
        trend_frame.setObjectName("statsCard")
        # trend_frame.setStyleSheet("QFrame#statsCard { background: white; border-radius: 8px; padding: 10px; }")
        trend_layout = QVBoxLayout(trend_frame)
        
        trend_title = QLabel("最近7天学习趋势")
        trend_title.setStyleSheet("font-weight: bold; font-size: 14px;")
        trend_layout.addWidget(trend_title)
        
        self.trend_chart = SimpleBarChart()
        trend_layout.addWidget(self.trend_chart)
        
        scroll_layout.addWidget(trend_frame)
        
        # 分组统计
        group_frame = QFrame()
        group_frame.setObjectName("statsCard")
        # group_frame.setStyleSheet("QFrame#statsCard { background: white; border-radius: 8px; padding: 10px; }")
        group_layout = QVBoxLayout(group_frame)
        
        group_title = QLabel("分组统计")
        group_title.setStyleSheet("font-weight: bold; font-size: 14px;")
        group_layout.addWidget(group_title)
        
        self.group_stats_layout = QVBoxLayout()
        group_layout.addLayout(self.group_stats_layout)
        
        scroll_layout.addWidget(group_frame)
        
        # 最近添加
        recent_frame = QFrame()
        recent_frame.setObjectName("statsCard")
        # recent_frame.setStyleSheet("QFrame#statsCard { background: white; border-radius: 8px; padding: 10px; }")
        recent_layout = QVBoxLayout(recent_frame)
        
        recent_title = QLabel("最近添加")
        recent_title.setStyleSheet("font-weight: bold; font-size: 14px;")
        recent_layout.addWidget(recent_title)
        
        self.recent_list_layout = QVBoxLayout()
        recent_layout.addLayout(self.recent_list_layout)
        
        scroll_layout.addWidget(recent_frame)
        scroll_layout.addStretch()
        
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
        
        # 关闭按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        refresh_btn = QPushButton("刷新")
        refresh_btn.clicked.connect(self.refresh)
        btn_layout.addWidget(refresh_btn)
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)
        
        layout.addLayout(btn_layout)
    
    def refresh(self):
        """刷新统计数据"""
        stats = self.db.get_statistics()
        
        # 更新统计卡片
        self.total_card.update_value(str(stats.get('total_words', 0)))
        self.today_card.update_value(str(stats.get('today_added', 0)))
        self.week_card.update_value(str(stats.get('week_added', 0)))
        self.month_card.update_value(str(stats.get('month_added', 0)))
        
        # 更新趋势图
        daily_trend = stats.get('daily_trend', [])
        self.trend_chart.set_data(daily_trend)
        
        # 更新分组统计
        self._clear_layout(self.group_stats_layout)
        group_stats = stats.get('group_stats', [])
        for name, color, count in group_stats:
            row = QHBoxLayout()
            
            color_label = QLabel()
            color_label.setFixedSize(12, 12)
            color_label.setStyleSheet(f"background-color: {color}; border-radius: 2px;")
            row.addWidget(color_label)
            
            name_label = QLabel(str(name))
            row.addWidget(name_label)
            row.addStretch()
            
            count_label = QLabel(str(count))
            count_label.setStyleSheet("color: #666;")
            row.addWidget(count_label)
            
            self.group_stats_layout.addLayout(row)
        
        # 更新最近添加
        self._clear_layout(self.recent_list_layout)
        recent_words = stats.get('recent_words', [])
        for word, translation, created_at in recent_words:
            row = QHBoxLayout()
            
            word_label = QLabel(str(word))
            word_label.setStyleSheet("font-weight: bold;")
            row.addWidget(word_label)
            
            trans_label = QLabel(str(translation) if translation else '')
            trans_label.setStyleSheet("color: #666;")
            row.addWidget(trans_label)
            row.addStretch()
            
            if created_at:
                time_str = str(created_at).split(' ')[0] if ' ' in str(created_at) else str(created_at)[:10]
                time_label = QLabel(time_str)
                time_label.setStyleSheet("color: #999; font-size: 11px;")
                row.addWidget(time_label)
            
            self.recent_list_layout.addLayout(row)
    
    def _clear_layout(self, layout):
        """清空布局"""
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                self._clear_layout(item.layout())
