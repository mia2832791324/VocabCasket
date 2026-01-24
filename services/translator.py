"""
翻译服务模块
使用免费API获取英文单词的中文翻译
"""

import requests
from typing import Optional, Dict, Any
import json


class TranslatorService:
    """翻译服务类"""
    
    def __init__(self):
        """初始化翻译服务"""
        self.timeout = 10  # 请求超时时间（秒）
    
    def translate(self, word: str) -> Dict[str, Any]:
        """
        翻译英文单词为中文
        
        Args:
            word: 英文单词
            
        Returns:
            包含翻译结果的字典 {
                'success': bool,
                'translation': str,
                'phonetic': str,
                'error': str (如果失败)
            }
        """
        word = word.strip().lower()
        
        if not word:
            return {
                'success': False,
                'translation': '',
                'phonetic': '',
                'error': '单词不能为空'
            }
        
        # 尝试使用 MyMemory API（免费，无需注册）
        result = self._translate_mymemory(word)
        if result['success']:
            return result
        
        # 备用：使用免费词典 API
        result = self._translate_free_dictionary(word)
        if result['success']:
            return result
        
        return {
            'success': False,
            'translation': '',
            'phonetic': '',
            'error': '翻译失败，请检查网络连接'
        }
    
    def _translate_mymemory(self, word: str) -> Dict[str, Any]:
        """
        使用 MyMemory API 翻译
        
        Args:
            word: 英文单词
            
        Returns:
            翻译结果字典
        """
        try:
            url = "https://api.mymemory.translated.net/get"
            params = {
                'q': word,
                'langpair': 'en|zh-CN'
            }
            
            response = requests.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('responseStatus') == 200:
                translation = data.get('responseData', {}).get('translatedText', '')
                if translation:
                    return {
                        'success': True,
                        'translation': translation,
                        'phonetic': '',
                        'error': ''
                    }
            
            return {
                'success': False,
                'translation': '',
                'phonetic': '',
                'error': 'MyMemory API 返回错误'
            }
            
        except requests.exceptions.Timeout:
            return {
                'success': False,
                'translation': '',
                'phonetic': '',
                'error': '请求超时'
            }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'translation': '',
                'phonetic': '',
                'error': f'网络请求失败: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'translation': '',
                'phonetic': '',
                'error': f'翻译出错: {str(e)}'
            }
    
    def _translate_free_dictionary(self, word: str) -> Dict[str, Any]:
        """
        使用 Free Dictionary API 获取单词信息（英文释义+音标）
        
        Args:
            word: 英文单词
            
        Returns:
            翻译结果字典
        """
        try:
            url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
            
            response = requests.get(url, timeout=self.timeout)
            
            if response.status_code == 404:
                return {
                    'success': False,
                    'translation': '',
                    'phonetic': '',
                    'error': '未找到该单词'
                }
            
            response.raise_for_status()
            data = response.json()
            
            if data and len(data) > 0:
                entry = data[0]
                
                # 获取音标
                phonetic = entry.get('phonetic', '')
                if not phonetic:
                    phonetics = entry.get('phonetics', [])
                    for p in phonetics:
                        if p.get('text'):
                            phonetic = p.get('text')
                            break
                
                # 获取释义（英文，作为备用）
                meanings = entry.get('meanings', [])
                definitions = []
                for meaning in meanings[:2]:  # 取前两个词性
                    part_of_speech = meaning.get('partOfSpeech', '')
                    defs = meaning.get('definitions', [])
                    if defs:
                        definitions.append(f"[{part_of_speech}] {defs[0].get('definition', '')}")
                
                if definitions:
                    return {
                        'success': True,
                        'translation': '; '.join(definitions),
                        'phonetic': phonetic,
                        'error': ''
                    }
            
            return {
                'success': False,
                'translation': '',
                'phonetic': '',
                'error': '无法解析响应'
            }
            
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'translation': '',
                'phonetic': '',
                'error': f'网络请求失败: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'translation': '',
                'phonetic': '',
                'error': f'翻译出错: {str(e)}'
            }


# 单例实例
_translator_instance: Optional[TranslatorService] = None


def get_translator() -> TranslatorService:
    """获取翻译服务单例实例"""
    global _translator_instance
    if _translator_instance is None:
        _translator_instance = TranslatorService()
    return _translator_instance
