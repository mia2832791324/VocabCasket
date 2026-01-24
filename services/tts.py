"""
语音合成服务模块
使用 gTTS 实现英语单词发音
"""

import os
import tempfile
import threading
from typing import Optional
from gtts import gTTS


class TTSService:
    """文字转语音服务类"""
    
    def __init__(self):
        """初始化 TTS 服务"""
        self.temp_dir = tempfile.gettempdir()
        self._is_playing = False
        self._current_file: Optional[str] = None
    
    def speak(self, text: str, lang: str = 'en') -> bool:
        """
        朗读文本
        
        Args:
            text: 要朗读的文本
            lang: 语言代码，默认英语
            
        Returns:
            是否成功开始播放
        """
        if not text or not text.strip():
            return False
        
        if self._is_playing:
            return False
        
        # 在新线程中播放，避免阻塞 UI
        thread = threading.Thread(target=self._play_audio, args=(text, lang))
        thread.daemon = True
        thread.start()
        
        return True
    
    def _play_audio(self, text: str, lang: str):
        """
        生成并播放音频（在后台线程中执行）
        
        Args:
            text: 要朗读的文本
            lang: 语言代码
        """
        self._is_playing = True
        temp_file = None
        
        try:
            # 生成音频文件
            tts = gTTS(text=text, lang=lang, slow=False)
            
            # 创建临时文件
            temp_file = os.path.join(self.temp_dir, f"word_tts_{hash(text)}.mp3")
            tts.save(temp_file)
            self._current_file = temp_file
            
            # 播放音频
            self._play_file(temp_file)
            
        except Exception as e:
            print(f"TTS 播放失败: {e}")
        finally:
            self._is_playing = False
            # 清理临时文件
            if temp_file and os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except:
                    pass
    
    def _play_file(self, file_path: str):
        """
        播放音频文件
        
        Args:
            file_path: 音频文件路径
        """
        try:
            # 尝试使用 playsound
            from playsound import playsound
            playsound(file_path)
        except ImportError:
            # 如果 playsound 不可用，尝试使用系统命令
            self._play_with_system(file_path)
        except Exception as e:
            print(f"playsound 播放失败: {e}")
            self._play_with_system(file_path)
    
    def _play_with_system(self, file_path: str):
        """
        使用系统命令播放音频
        
        Args:
            file_path: 音频文件路径
        """
        import subprocess
        import platform
        
        system = platform.system()
        
        try:
            if system == 'Windows':
                # Windows: 使用 Windows Media Player
                import winsound
                # winsound 不支持 mp3，使用 PowerShell
                subprocess.run(
                    ['powershell', '-c', f'(New-Object Media.SoundPlayer "{file_path}").PlaySync()'],
                    capture_output=True,
                    timeout=30
                )
            elif system == 'Darwin':
                # macOS: 使用 afplay
                subprocess.run(['afplay', file_path], capture_output=True, timeout=30)
            else:
                # Linux: 尝试 mpg123 或 ffplay
                try:
                    subprocess.run(['mpg123', '-q', file_path], capture_output=True, timeout=30)
                except FileNotFoundError:
                    subprocess.run(['ffplay', '-nodisp', '-autoexit', file_path], 
                                   capture_output=True, timeout=30)
        except Exception as e:
            print(f"系统播放失败: {e}")
    
    def is_playing(self) -> bool:
        """
        检查是否正在播放
        
        Returns:
            是否正在播放
        """
        return self._is_playing
    
    def stop(self):
        """停止播放"""
        self._is_playing = False


# 单例实例
_tts_instance: Optional[TTSService] = None


def get_tts() -> TTSService:
    """获取 TTS 服务单例实例"""
    global _tts_instance
    if _tts_instance is None:
        _tts_instance = TTSService()
    return _tts_instance
