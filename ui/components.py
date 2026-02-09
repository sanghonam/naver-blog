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
    """로그인 상태 표시 바"""

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        self.label = ctk.CTkLabel(
            self,
            text="로그인 상태: ",
            font=ctk.CTkFont(size=14)
        )
        self.label.pack(side="left", padx=10, pady=10)

        self.status = ctk.CTkLabel(
            self,
            text="로그아웃",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="red"
        )
        self.status.pack(side="left", pady=10)

    def set_logged_in(self):
        """로그인 상태로 변경"""
        self.status.configure(text="로그인됨", text_color="green")

    def set_logged_out(self):
        """로그아웃 상태로 변경"""
        self.status.configure(text="로그아웃", text_color="red")


class LoginForm(ctk.CTkFrame):
    """로그인 폼"""

    def __init__(self, master, on_change=None, **kwargs):
        super().__init__(master, **kwargs)
        self.on_change = on_change

        # 아이디 입력
        self.id_label = ctk.CTkLabel(self, text="아이디", font=ctk.CTkFont(size=12), width=80)
        self.id_label.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="w")

        self.id_entry = ctk.CTkEntry(self, width=450, placeholder_text="네이버 아이디")
        self.id_entry.grid(row=0, column=1, padx=10, pady=(10, 5))
        if on_change:
            self.id_entry.bind("<KeyRelease>", lambda e: on_change())

        # 비밀번호 입력
        self.pw_label = ctk.CTkLabel(self, text="비밀번호", font=ctk.CTkFont(size=12), width=80)
        self.pw_label.grid(row=1, column=0, padx=10, pady=5, sticky="w")

        self.pw_entry = ctk.CTkEntry(self, width=450, placeholder_text="비밀번호", show="*")
        self.pw_entry.grid(row=1, column=1, padx=10, pady=5)
        if on_change:
            self.pw_entry.bind("<KeyRelease>", lambda e: on_change())

    def get_credentials(self) -> tuple[str, str]:
        """아이디, 비밀번호 반환"""
        return self.id_entry.get(), self.pw_entry.get()

    def clear(self):
        """입력 필드 초기화"""
        self.id_entry.delete(0, "end")
        self.pw_entry.delete(0, "end")

    def set_state(self, state: str):
        """입력 필드 상태 변경 (normal/disabled)"""
        self.id_entry.configure(state=state)
        self.pw_entry.configure(state=state)


