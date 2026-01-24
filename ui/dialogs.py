"""
对话框组件模块
包含分组管理、导入导出等对话框
"""

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLineEdit, QPushButton, QLabel, QListWidget, QListWidgetItem,
    QColorDialog, QFileDialog, QMessageBox, QProgressBar,
    QDialogButtonBox, QFrame, QComboBox
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QColor


class GroupDialog(QDialog):
    """分组管理对话框"""
    
    group_changed = pyqtSignal()  # 分组变更信号
    
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.selected_color = '#4a90d9'
        self._init_ui()
        self._load_groups()
    
    def _init_ui(self):
        """初始化界面"""
        self.setWindowTitle("分组管理")
        self.setMinimumSize(400, 450)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # 分组列表
        self.group_list = QListWidget()
        self.group_list.itemClicked.connect(self._on_item_clicked)
        layout.addWidget(QLabel("现有分组:"))
        layout.addWidget(self.group_list)
        
        # 添加/编辑区域
        form_frame = QFrame()
        form_layout = QFormLayout(form_frame)
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("输入分组名称...")
        form_layout.addRow("名称:", self.name_input)
        
        # 颜色选择
        color_layout = QHBoxLayout()
        self.color_btn = QPushButton()
        self.color_btn.setFixedSize(40, 30)
        self.color_btn.setStyleSheet(f"background-color: {self.selected_color}; border-radius: 4px;")
        self.color_btn.clicked.connect(self._choose_color)
        color_layout.addWidget(self.color_btn)
        color_layout.addWidget(QLabel("点击选择颜色"))
        color_layout.addStretch()
        form_layout.addRow("颜色:", color_layout)
        
        layout.addWidget(form_frame)
        
        # 操作按钮
        btn_layout = QHBoxLayout()
        
        self.add_btn = QPushButton("添加")
        self.add_btn.clicked.connect(self._add_group)
        btn_layout.addWidget(self.add_btn)
        
        self.update_btn = QPushButton("更新")
        self.update_btn.clicked.connect(self._update_group)
        self.update_btn.setEnabled(False)
        btn_layout.addWidget(self.update_btn)
        
        self.delete_btn = QPushButton("删除")
        self.delete_btn.setObjectName("deleteBtn")
        self.delete_btn.clicked.connect(self._delete_group)
        self.delete_btn.setEnabled(False)
        btn_layout.addWidget(self.delete_btn)
        
        layout.addLayout(btn_layout)
        
        # 关闭按钮
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)
    
    def _load_groups(self):
        """加载分组列表"""
        self.group_list.clear()
        groups = self.db.get_all_groups()
        
        for group_id, name, color, word_count in groups:
            item = QListWidgetItem(f"{name} ({word_count} 个单词)")
            item.setData(Qt.UserRole, {'id': group_id, 'name': name, 'color': color})
            # 设置颜色指示
            item.setBackground(QColor(color).lighter(180))
            self.group_list.addItem(item)
    
    def _on_item_clicked(self, item):
        """点击分组项"""
        data = item.data(Qt.UserRole)
        self.name_input.setText(data['name'])
        self.selected_color = data['color']
        self.color_btn.setStyleSheet(f"background-color: {self.selected_color}; border-radius: 4px;")
        self.update_btn.setEnabled(True)
        self.delete_btn.setEnabled(True)
    
    def _choose_color(self):
        """选择颜色"""
        color = QColorDialog.getColor(QColor(self.selected_color), self)
        if color.isValid():
            self.selected_color = color.name()
            self.color_btn.setStyleSheet(f"background-color: {self.selected_color}; border-radius: 4px;")
    
    def _add_group(self):
        """添加分组"""
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "提示", "请输入分组名称")
            return
        
        result = self.db.add_group(name, self.selected_color)
        if result > 0:
            self._load_groups()
            self.name_input.clear()
            self.group_changed.emit()
        else:
            QMessageBox.warning(self, "错误", "分组名称已存在")
    
    def _update_group(self):
        """更新分组"""
        current = self.group_list.currentItem()
        if not current:
            return
        
        data = current.data(Qt.UserRole)
        name = self.name_input.text().strip()
        
        if not name:
            QMessageBox.warning(self, "提示", "请输入分组名称")
            return
        
        if self.db.update_group(data['id'], name, self.selected_color):
            self._load_groups()
            self.group_changed.emit()
        else:
            QMessageBox.warning(self, "错误", "更新失败")
    
    def _delete_group(self):
        """删除分组"""
        current = self.group_list.currentItem()
        if not current:
            return
        
        data = current.data(Qt.UserRole)
        
        reply = QMessageBox.question(
            self, "确认删除",
            f"确定要删除分组 \"{data['name']}\" 吗？\n（单词不会被删除，只是解除分组关联）",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            if self.db.delete_group(data['id']):
                self._load_groups()
                self.name_input.clear()
                self.update_btn.setEnabled(False)
                self.delete_btn.setEnabled(False)
                self.group_changed.emit()


class ImportExportDialog(QDialog):
    """导入导出对话框"""
    
    import_completed = pyqtSignal(int, int)  # 导入完成信号 (成功数, 跳过数)
    
    def __init__(self, db, parent=None, mode='export'):
        """
        Args:
            db: 数据库实例
            parent: 父窗口
            mode: 'import' 或 'export'
        """
        super().__init__(parent)
        self.db = db
        self.mode = mode
        self._init_ui()
    
    def _init_ui(self):
        """初始化界面"""
        if self.mode == 'export':
            self.setWindowTitle("导出单词")
        else:
            self.setWindowTitle("导入单词")
        
        self.setMinimumSize(450, 200)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # 文件路径
        path_layout = QHBoxLayout()
        self.path_input = QLineEdit()
        self.path_input.setPlaceholderText("选择文件路径...")
        self.path_input.setReadOnly(True)
        path_layout.addWidget(self.path_input)
        
        browse_btn = QPushButton("浏览")
        browse_btn.clicked.connect(self._browse_file)
        path_layout.addWidget(browse_btn)
        
        layout.addWidget(QLabel("文件路径:"))
        layout.addLayout(path_layout)
        
        # 格式选择（仅导出时显示）
        if self.mode == 'export':
            format_layout = QHBoxLayout()
            format_layout.addWidget(QLabel("格式:"))
            self.format_combo = QComboBox()
            self.format_combo.addItems(['Excel (.xlsx)', 'CSV (.csv)'])
            format_layout.addWidget(self.format_combo)
            format_layout.addStretch()
            layout.addLayout(format_layout)
        
        # 进度条
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        layout.addWidget(self.progress)
        
        # 状态标签
        self.status_label = QLabel("")
        layout.addWidget(self.status_label)
        
        layout.addStretch()
        
        # 按钮
        btn_layout = QHBoxLayout()
        
        if self.mode == 'export':
            action_btn = QPushButton("导出")
            action_btn.clicked.connect(self._do_export)
        else:
            action_btn = QPushButton("导入")
            action_btn.clicked.connect(self._do_import)
        
        action_btn.setObjectName("addBtn")
        btn_layout.addWidget(action_btn)
        
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        layout.addLayout(btn_layout)
    
    def _browse_file(self):
        """浏览文件"""
        if self.mode == 'export':
            # 导出：选择保存路径
            if hasattr(self, 'format_combo') and self.format_combo.currentIndex() == 0:
                filter_str = "Excel 文件 (*.xlsx)"
                default_ext = ".xlsx"
            else:
                filter_str = "CSV 文件 (*.csv)"
                default_ext = ".csv"
            
            file_path, _ = QFileDialog.getSaveFileName(
                self, "保存文件", f"单词列表{default_ext}", filter_str
            )
        else:
            # 导入：选择已有文件
            file_path, _ = QFileDialog.getOpenFileName(
                self, "选择文件", "",
                "支持的格式 (*.xlsx *.csv);;Excel 文件 (*.xlsx);;CSV 文件 (*.csv)"
            )
        
        if file_path:
            self.path_input.setText(file_path)
    
    def _do_export(self):
        """执行导出"""
        file_path = self.path_input.text()
        if not file_path:
            QMessageBox.warning(self, "提示", "请选择保存路径")
            return
        
        self.progress.setVisible(True)
        self.progress.setRange(0, 0)  # 不确定进度
        self.status_label.setText("正在导出...")
        
        # 获取数据
        words = self.db.get_all_words_for_export()
        
        # 执行导出
        from services.importer import Importer
        
        if file_path.endswith('.xlsx'):
            success = Importer.export_to_excel(words, file_path)
        else:
            success = Importer.export_to_csv(words, file_path)
        
        self.progress.setVisible(False)
        
        if success:
            self.status_label.setText(f"导出成功！共 {len(words)} 个单词")
            QMessageBox.information(self, "成功", f"成功导出 {len(words)} 个单词到:\n{file_path}")
        else:
            self.status_label.setText("导出失败")
            QMessageBox.warning(self, "错误", "导出失败，请重试")
    
    def _do_import(self):
        """执行导入"""
        file_path = self.path_input.text()
        if not file_path:
            QMessageBox.warning(self, "提示", "请选择要导入的文件")
            return
        
        self.progress.setVisible(True)
        self.progress.setRange(0, 0)
        self.status_label.setText("正在读取文件...")
        
        # 读取文件
        from services.importer import Importer
        words, error = Importer.import_file(file_path)
        
        if error:
            self.progress.setVisible(False)
            self.status_label.setText(f"读取失败: {error}")
            QMessageBox.warning(self, "错误", error)
            return
        
        if not words:
            self.progress.setVisible(False)
            self.status_label.setText("文件中没有有效数据")
            QMessageBox.warning(self, "提示", "文件中没有找到有效的单词数据")
            return
        
        self.status_label.setText(f"正在导入 {len(words)} 个单词...")
        
        # 导入到数据库
        success, skipped = self.db.import_words(words)
        
        self.progress.setVisible(False)
        self.status_label.setText(f"导入完成: 成功 {success} 个，跳过 {skipped} 个")
        
        QMessageBox.information(
            self, "导入完成",
            f"成功导入 {success} 个单词\n跳过 {skipped} 个无效条目"
        )
        
        self.import_completed.emit(success, skipped)


class EditWordDialog(QDialog):
    """编辑单词对话框"""
    
    def __init__(self, db, word_data=None, parent=None):
        """
        Args:
            db: 数据库实例
            word_data: 现有单词数据 (id, word, translation, phonetic, example, group_id, ...)
            parent: 父窗口
        """
        super().__init__(parent)
        self.db = db
        self.word_data = word_data
        self._init_ui()
        
        if word_data:
            self._load_word_data()
    
    def _init_ui(self):
        """初始化界面"""
        self.setWindowTitle("编辑单词" if self.word_data else "添加单词")
        self.setMinimumSize(400, 300)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        form_layout = QFormLayout()
        
        # 单词
        self.word_input = QLineEdit()
        self.word_input.setPlaceholderText("英文单词")
        form_layout.addRow("单词:", self.word_input)
        
        # 翻译
        self.translation_input = QLineEdit()
        self.translation_input.setPlaceholderText("中文翻译")
        form_layout.addRow("翻译:", self.translation_input)
        
        # 音标
        self.phonetic_input = QLineEdit()
        self.phonetic_input.setPlaceholderText("音标 (可选)")
        form_layout.addRow("音标:", self.phonetic_input)
        
        # 例句
        self.example_input = QLineEdit()
        self.example_input.setPlaceholderText("例句 (可选)")
        form_layout.addRow("例句:", self.example_input)
        
        # 分组
        self.group_combo = QComboBox()
        self.group_combo.addItem("无分组", None)
        groups = self.db.get_all_groups()
        for group_id, name, color, _ in groups:
            self.group_combo.addItem(name, group_id)
        form_layout.addRow("分组:", self.group_combo)
        
        layout.addLayout(form_layout)
        layout.addStretch()
        
        # 按钮
        btn_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btn_box.accepted.connect(self._save)
        btn_box.rejected.connect(self.reject)
        layout.addWidget(btn_box)
    
    def _load_word_data(self):
        """加载现有单词数据"""
        if self.word_data:
            self.word_input.setText(self.word_data[1])  # word
            self.word_input.setReadOnly(True)  # 编辑时单词不可改
            self.translation_input.setText(self.word_data[2] or '')  # translation
            self.phonetic_input.setText(self.word_data[3] or '')  # phonetic
            self.example_input.setText(self.word_data[4] or '')  # example
            
            # 设置分组
            group_id = self.word_data[5]
            if group_id:
                for i in range(self.group_combo.count()):
                    if self.group_combo.itemData(i) == group_id:
                        self.group_combo.setCurrentIndex(i)
                        break
    
    def _save(self):
        """保存单词"""
        word = self.word_input.text().strip()
        translation = self.translation_input.text().strip()
        
        if not word:
            QMessageBox.warning(self, "提示", "请输入单词")
            return
        
        phonetic = self.phonetic_input.text().strip()
        example = self.example_input.text().strip()
        group_id = self.group_combo.currentData()
        
        if self.word_data:
            # 更新
            success = self.db.update_word(word, translation, phonetic, group_id, example)
        else:
            # 添加
            success = self.db.add_word(word, translation, phonetic, group_id, example)
        
        if success:
            self.accept()
        else:
            QMessageBox.warning(self, "错误", "保存失败")
    
    def get_word(self) -> str:
        """获取单词"""
        return self.word_input.text().strip()
