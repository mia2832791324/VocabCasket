"""
导入导出模块
支持 CSV 和 Excel 格式的单词导入导出
"""

import csv
import os
from typing import List, Dict, Tuple, Optional
from datetime import datetime


class Importer:
    """导入导出服务类"""
    
    @staticmethod
    def export_to_csv(words: List[Dict], file_path: str) -> bool:
        """
        导出单词到 CSV 文件
        
        Args:
            words: 单词列表
            file_path: 文件路径
            
        Returns:
            是否成功
        """
        try:
            with open(file_path, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                # 写入表头
                writer.writerow(['单词', '翻译', '音标', '例句', '分组', '添加时间'])
                # 写入数据
                for w in words:
                    writer.writerow([
                        w.get('word', ''),
                        w.get('translation', ''),
                        w.get('phonetic', ''),
                        w.get('example', ''),
                        w.get('group', ''),
                        w.get('created_at', '')
                    ])
            return True
        except Exception as e:
            print(f"导出 CSV 失败: {e}")
            return False
    
    @staticmethod
    def import_from_csv(file_path: str) -> Tuple[List[Dict], str]:
        """
        从 CSV 文件导入单词
        
        Args:
            file_path: 文件路径
            
        Returns:
            (单词列表, 错误信息)
        """
        words = []
        error = ""
        
        try:
            # 尝试多种编码
            for encoding in ['utf-8-sig', 'utf-8', 'gbk', 'gb2312']:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        reader = csv.DictReader(f)
                        for row in reader:
                            word_data = {
                                'word': row.get('单词', row.get('word', '')),
                                'translation': row.get('翻译', row.get('translation', '')),
                                'phonetic': row.get('音标', row.get('phonetic', '')),
                                'example': row.get('例句', row.get('example', '')),
                                'group': row.get('分组', row.get('group', ''))
                            }
                            if word_data['word']:
                                words.append(word_data)
                    break  # 成功读取，跳出循环
                except UnicodeDecodeError:
                    continue
        except Exception as e:
            error = f"读取文件失败: {e}"
        
        return words, error
    
    @staticmethod
    def export_to_excel(words: List[Dict], file_path: str) -> bool:
        """
        导出单词到 Excel 文件
        
        Args:
            words: 单词列表
            file_path: 文件路径
            
        Returns:
            是否成功
        """
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment
            
            wb = Workbook()
            ws = wb.active
            ws.title = "单词列表"
            
            # 表头样式
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="4A90D9", end_color="4A90D9", fill_type="solid")
            
            # 写入表头
            headers = ['单词', '翻译', '音标', '例句', '分组', '添加时间']
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal='center')
            
            # 写入数据
            for row_idx, w in enumerate(words, 2):
                ws.cell(row=row_idx, column=1, value=w.get('word', ''))
                ws.cell(row=row_idx, column=2, value=w.get('translation', ''))
                ws.cell(row=row_idx, column=3, value=w.get('phonetic', ''))
                ws.cell(row=row_idx, column=4, value=w.get('example', ''))
                ws.cell(row=row_idx, column=5, value=w.get('group', ''))
                ws.cell(row=row_idx, column=6, value=w.get('created_at', ''))
            
            # 调整列宽
            ws.column_dimensions['A'].width = 15
            ws.column_dimensions['B'].width = 25
            ws.column_dimensions['C'].width = 15
            ws.column_dimensions['D'].width = 40
            ws.column_dimensions['E'].width = 12
            ws.column_dimensions['F'].width = 20
            
            wb.save(file_path)
            return True
        except ImportError:
            print("需要安装 openpyxl: pip install openpyxl")
            return False
        except Exception as e:
            print(f"导出 Excel 失败: {e}")
            return False
    
    @staticmethod
    def import_from_excel(file_path: str) -> Tuple[List[Dict], str]:
        """
        从 Excel 文件导入单词
        
        Args:
            file_path: 文件路径
            
        Returns:
            (单词列表, 错误信息)
        """
        words = []
        error = ""
        
        try:
            from openpyxl import load_workbook
            
            wb = load_workbook(file_path)
            ws = wb.active
            
            # 获取表头
            headers = [cell.value for cell in ws[1]]
            
            # 列索引映射
            col_map = {}
            for idx, h in enumerate(headers):
                if h in ['单词', 'word']:
                    col_map['word'] = idx
                elif h in ['翻译', 'translation']:
                    col_map['translation'] = idx
                elif h in ['音标', 'phonetic']:
                    col_map['phonetic'] = idx
                elif h in ['例句', 'example']:
                    col_map['example'] = idx
                elif h in ['分组', 'group']:
                    col_map['group'] = idx
            
            # 读取数据
            for row in ws.iter_rows(min_row=2, values_only=True):
                word_data = {
                    'word': row[col_map.get('word', 0)] if col_map.get('word') is not None else '',
                    'translation': row[col_map.get('translation', 1)] if col_map.get('translation') is not None else '',
                    'phonetic': row[col_map.get('phonetic', 2)] if col_map.get('phonetic') is not None else '',
                    'example': row[col_map.get('example', 3)] if col_map.get('example') is not None else '',
                    'group': row[col_map.get('group', 4)] if col_map.get('group') is not None else ''
                }
                if word_data['word']:
                    words.append(word_data)
                    
        except ImportError:
            error = "需要安装 openpyxl: pip install openpyxl"
        except Exception as e:
            error = f"读取文件失败: {e}"
        
        return words, error
    
    @staticmethod
    def detect_format(file_path: str) -> str:
        """
        检测文件格式
        
        Returns:
            'csv' / 'excel' / 'unknown'
        """
        ext = os.path.splitext(file_path)[1].lower()
        if ext == '.csv':
            return 'csv'
        elif ext in ['.xlsx', '.xls']:
            return 'excel'
        return 'unknown'
    
    @staticmethod
    def import_file(file_path: str) -> Tuple[List[Dict], str]:
        """
        自动检测格式并导入文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            (单词列表, 错误信息)
        """
        fmt = Importer.detect_format(file_path)
        if fmt == 'csv':
            return Importer.import_from_csv(file_path)
        elif fmt == 'excel':
            return Importer.import_from_excel(file_path)
        else:
            return [], "不支持的文件格式"


# 便捷函数
def get_importer() -> Importer:
    """获取导入器实例"""
    return Importer()
