import customtkinter as ctk
from datetime import datetime
import os


class FileLogger:
    """파일 전용 로거"""

    def __init__(self, log_file="log.md"):
        self.log_file = log_file
        self._start_session()

    def _start_session(self):
        """새 세션 시작 (기존 로그 유지)"""
        try:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"\n\n{'='*60}\n")
                f.write(f"## 세션 시작: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"{'='*60}\n\n")
        except Exception as e:
            print(f"로그 파일 세션 시작 실패: {e}")

    def log(self, message: str):
        """로그 메시지 파일에 기록"""
        try:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"[{timestamp}] {message}\n")
            print(f"[{timestamp}] {message}")  # 콘솔에도 출력
        except Exception as e:
            print(f"로그 파일 쓰기 실패: {e}")


class StatusBar(ctk.CTkFrame):
    """로그인 상태 표시 바 (뱃지 스타일)"""

    # 색상 → 뱃지 배경/텍스트 매핑
    COLOR_MAP = {
        "gray":   {"bg": "#4a4a4a", "text": "#d0d0d0", "label": "대기"},
        "blue":   {"bg": "#4a1a2a", "text": "#ff7086", "label": "진행"},
        "green":  {"bg": "#1a4a2a", "text": "#5ce08a", "label": "완료"},
        "orange": {"bg": "#4a3a1a", "text": "#ffb84d", "label": "처리"},
        "red":    {"bg": "#4a1a1a", "text": "#ff6b6b", "label": "오류"},
    }

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        self.badge = ctk.CTkLabel(
            self,
            text=" 대기 ",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#d0d0d0",
            fg_color="#4a4a4a",
            corner_radius=6,
            height=24,
            width=50
        )
        self.badge.pack(side="left", padx=(0, 8), pady=0)

        self.status = ctk.CTkLabel(
            self,
            text="",
            font=ctk.CTkFont(size=12),
            anchor="w"
        )
        self.status.pack(side="left", anchor="w", padx=0, pady=0)

    def set_status(self, text: str, color: str = "gray"):
        """상태 텍스트/색상 업데이트 (뱃지 스타일)"""
        colors = self.COLOR_MAP.get(color, self.COLOR_MAP["gray"])
        self.badge.configure(
            text=f" {colors['label']} ",
            fg_color=colors["bg"],
            text_color=colors["text"]
        )
        self.status.configure(text=text)

    def set_logged_in(self):
        """로그인 상태로 변경"""
        self.set_status("로그인됨", "green")


