import os
import customtkinter as ctk
from .components import StatusBar, FileLogger
from core import BrowserManager, NaverService
from config import APP_NAME, WINDOW_WIDTH, WINDOW_HEIGHT, BASE_DIR, save_settings, load_settings


class NaverBlogApp(ctk.CTk):
    """메인 애플리케이션 클래스"""

    def __init__(self):
        super().__init__()

        # 윈도우 설정
        self.title(APP_NAME)
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.resizable(False, False)

        # 서비스 초기화
        self.browser = BrowserManager()
        self.naver = NaverService(self.browser)

        # UI 구성
        self._create_widgets()

        # 저장된 설정 불러오기
        self._load_saved_settings()

        # 종료 핸들러
        self.protocol("WM_DELETE_WINDOW", self._on_closing)

    def _create_widgets(self):
        """UI 위젯 생성"""
        # 메인 프레임
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(pady=20, padx=20, fill="both", expand=True)

        # 타이틀
        self.title_label = ctk.CTkLabel(
            self.main_frame,
            text=APP_NAME,
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.title_label.pack(pady=(20, 20))

        # 상태바
        self.status_frame = ctk.CTkFrame(self.main_frame)
        self.status_frame.pack(pady=(8, 12), padx=20)
        self.status_frame.grid_columnconfigure(0, minsize=100)
        self.status_frame.grid_columnconfigure(1, minsize=460)

        self.status_title_label = ctk.CTkLabel(
            self.status_frame,
            text="상태",
            font=ctk.CTkFont(size=12),
            width=80,
            anchor="w"
        )
        self.status_title_label.grid(row=0, column=0, padx=(10, 5), pady=(10, 6), sticky="w")

        self.status_bar = StatusBar(self.status_frame)
        self.status_bar.grid(row=0, column=1, padx=(5, 10), pady=(10, 0), sticky="w")

        self.status_desc_frame = ctk.CTkFrame(self.status_frame, fg_color="transparent")
        self.status_desc_frame.grid(row=1, column=1, padx=(5, 10), pady=(4, 10), sticky="w")

        status_items = [
            ("대기", "#4a4a4a", "#d0d0d0", "준비"),
            ("진행", "#4a1a2a", "#ff7086", "로그인/검색"),
            ("처리", "#4a3a1a", "#ffb84d", "신청 중"),
            ("완료", "#1a4a2a", "#5ce08a", "정상 종료"),
            ("오류", "#4a1a1a", "#ff6b6b", "실패"),
        ]
        for i, (label, bg, fg, desc) in enumerate(status_items):
            mini_badge = ctk.CTkLabel(
                self.status_desc_frame,
                text=f" {label} ",
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color=fg,
                fg_color=bg,
                corner_radius=4,
                height=20
            )
            mini_badge.pack(side="left", padx=(0 if i == 0 else 6, 0))
            desc_label = ctk.CTkLabel(
                self.status_desc_frame,
                text=desc,
                font=ctk.CTkFont(size=10),
                text_color="#909090"
            )
            desc_label.pack(side="left", padx=(2, 0))

        # 검색어 입력
        self.search_frame = ctk.CTkFrame(self.main_frame)
        self.search_frame.pack(pady=(0, 10), padx=20)
        self.search_frame.grid_columnconfigure(0, minsize=100)
        self.search_frame.grid_columnconfigure(1, minsize=460)

        self.search_label = ctk.CTkLabel(self.search_frame, text="검색어", font=ctk.CTkFont(size=12), width=80, anchor="w")
        self.search_label.grid(row=0, column=0, padx=(10, 5), pady=(10, 4), sticky="w")

        self.search_entry = ctk.CTkEntry(self.search_frame, width=440, placeholder_text="검색 키워드 (쉼표로 여러개: 피자, 치킨)")
        self.search_entry.grid(row=0, column=1, padx=(5, 10), pady=(10, 4))
        self.search_entry.bind("<KeyRelease>", lambda e: self._check_login_fields())

        self.search_desc_label = ctk.CTkLabel(
            self.search_frame,
            text="관련 키워드의 이웃 목록을 수집해 서로이웃을 신청합니다.",
            font=ctk.CTkFont(size=11),
            text_color="gray",
            width=440,
            anchor="w"
        )
        self.search_desc_label.grid(row=1, column=1, padx=(5, 10), pady=(0, 10), sticky="w")

        # 이웃 신청할 개수 입력
        self.count_label = ctk.CTkLabel(self.search_frame, text="신청 목표", font=ctk.CTkFont(size=12), width=80, anchor="w")
        self.count_label.grid(row=2, column=0, padx=(10, 5), pady=(10, 4), sticky="w")

        self.count_entry = ctk.CTkEntry(self.search_frame, width=440, placeholder_text="이웃 신청할 개수 (예: 100)")
        self.count_entry.insert(0, "100")  # 기본값 100
        self.count_entry.grid(row=2, column=1, padx=(5, 10), pady=(10, 4))
        self.count_entry.bind("<KeyRelease>", lambda e: self._check_login_fields())

        self.count_desc_label = ctk.CTkLabel(
            self.search_frame,
            text="최대 이웃신청은 100명까지 가능",
            font=ctk.CTkFont(size=11),
            text_color="gray",
            width=440,
            anchor="w"
        )
        self.count_desc_label.grid(row=3, column=1, padx=(5, 10), pady=(0, 10), sticky="w")

        # 이웃 신청 메시지 입력
        self.message_label = ctk.CTkLabel(self.search_frame, text="신청 메시지", font=ctk.CTkFont(size=12), width=80, anchor="w")
        self.message_label.grid(row=4, column=0, padx=(10, 5), pady=(10, 4), sticky="nw")

        self.message_entry = ctk.CTkTextbox(self.search_frame, width=440, height=80)
        self.message_entry.insert("1.0", "안녕하세요.\n맛집 위주로 포스팅하는 블로거입니다.\n소통하고 싶어서 서이추 신청합니다!\n감사합니다~")  # 기본 메시지
        self.message_entry.grid(row=4, column=1, padx=(5, 10), pady=(10, 4))
        self.message_entry.bind("<KeyRelease>", lambda e: self._check_login_fields())

        self.message_desc_label = ctk.CTkLabel(
            self.search_frame,
            text="서로이웃 신청 시 사용할 메시지",
            font=ctk.CTkFont(size=11),
            text_color="gray",
            width=440,
            anchor="w"
        )
        self.message_desc_label.grid(row=5, column=1, padx=(5, 10), pady=(0, 10), sticky="w")

        # 시작 안내 레이블
        self.start_guide_label = ctk.CTkLabel(
            self.main_frame,
            text="시작을 누르면 로그인 페이지로 이동합니다.",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        self.start_guide_label.pack(pady=(6, 0))

        self.start_guide_emphasis_label = ctk.CTkLabel(
            self.main_frame,
            text="로그인 완료 후 자동 진행됩니다.",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#7aa2ff"
        )
        self.start_guide_emphasis_label.pack(pady=(0, 6))

        # 로그 안내
        self.log_info = ctk.CTkLabel(
            self.main_frame,
            text=f"💡 로그/설정 저장 위치: {BASE_DIR}",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        self.log_info.pack(pady=5)

        # 시작 버튼 (초기 비활성화, 맨 아래)
        self.login_btn = ctk.CTkButton(
            self.main_frame,
            text="시작",
            command=self._on_login_click,
            width=200,
            height=40,
            font=ctk.CTkFont(size=14),
            state="normal"
        )
        self.login_btn.pack(pady=15)

        # 파일 전용 로거
        self.logger = FileLogger(os.path.join(BASE_DIR, "log.md"))
        self.naver.set_logger(self.logger)

        # 수집된 블로그 ID 및 메시지 저장용
        self.collected_blog_ids = []
        self.neighbor_message = ""

    def _update_status(self, message: str, color: str = "gray"):
        """상단 상태바 텍스트 업데이트"""
        self.status_bar.set_status(message, color)

    def _check_login_fields(self):
        """필수 입력 상태 확인하여 시작 버튼 활성화/비활성화"""
        keyword = self.search_entry.get().strip()
        message = self.message_entry.get("1.0", "end-1c").strip()
        if keyword and message:
            self.login_btn.configure(state="normal")
        else:
            self.login_btn.configure(state="disabled")

    def _on_login_click(self):
        """로그인 버튼 클릭 핸들러"""
        if self.naver.is_logged_in:
            self._logout()
        else:
            self._start_login()

    def _start_login(self):
        """전체 프로세스 시작 (로그인 → 검색 → 수집 → 신청)"""
        keyword = self.search_entry.get()
        count_str = self.count_entry.get()
        neighbor_message = self.message_entry.get("1.0", "end-1c").strip()

        # 입력 검증
        if not keyword:
            self.logger.log("❌ 검색어를 입력하세요.")
            self._update_status("❌ 검색어를 입력하세요", "red")
            return

        if not neighbor_message:
            self.logger.log("❌ 이웃 신청 메시지를 입력하세요.")
            self._update_status("❌ 이웃 신청 메시지를 입력하세요", "red")
            return

        try:
            target_count = int(count_str)
            if target_count <= 0:
                self.logger.log("❌ 신청 목표는 1 이상이어야 합니다.")
                self._update_status("❌ 신청 목표는 1 이상이어야 합니다", "red")
                return
        except ValueError:
            self.logger.log("❌ 신청 목표는 숫자로 입력해주세요.")
            self._update_status("❌ 신청 목표는 숫자로 입력해주세요", "red")
            return

        # UI 비활성화
        self.login_btn.configure(state="disabled", text="처리 중...")
        self.search_entry.configure(state="disabled")
        self.count_entry.configure(state="disabled")
        self.message_entry.configure(state="disabled")
        self._update_status("🚀 시작...", "blue")

        self.logger.log("=" * 60)
        self.logger.log("🚀 자동화 프로세스 시작")
        self.logger.log(f"검색어: {keyword}")
        self.logger.log(f"목표: {target_count}개")
        self.logger.log("=" * 60)

        # 현재 설정 저장
        self._save_current_settings()
        self.neighbor_message = neighbor_message

        # 직접 실행 (스레드 불필요)
        self._do_login(keyword, target_count, neighbor_message)

    def _do_login(self, keyword: str, target_count: int, message: str):
        """전체 프로세스 실행 (로그인 → 검색 → 수집 → 신청)"""
        try:
            # 1. 브라우저 시작
            self.logger.log("🌐 브라우저 시작 중...")
            self._update_status("🌐 브라우저 시작 중...", "blue")
            self.update()
            self.browser.launch()
            self.logger.log("✅ 브라우저 시작 완료")

            # 2. 로그인 (브라우저에서 수동)
            self.logger.log("🔐 로그인 페이지로 이동합니다. 브라우저에서 직접 로그인해주세요...")
            self._update_status("🔐 브라우저에서 로그인 대기 중...", "blue")
            self.update()
            login_success, login_msg = self.naver.login("", "")

            if not login_success:
                self.logger.log(f"❌ 로그인 실패: {login_msg}")
                self._update_status(f"❌ 로그인 실패", "red")
                self._reset_ui()
                return

            self.logger.log("✅ 로그인 성공!")
            self.status_bar.set_logged_in()

            # 3. 검색 페이지 이동
            self.logger.log("🔍 검색 페이지로 이동 중...")
            self._update_status("🔍 검색 페이지로 이동 중...", "blue")
            self.update()
            if not self.naver.go_to_search_page():
                self.logger.log("❌ 검색 페이지 이동 실패")
                self._update_status("❌ 검색 페이지 이동 실패", "red")
                self._reset_ui()
                return
            self.logger.log("✅ 검색 페이지 이동 완료")

            # 4~6. 키워드별 검색 및 ID 수집
            keywords = [k.strip() for k in keyword.split(',') if k.strip()]
            all_blog_ids = set()
            total_target = target_count * 2  # 목표의 2배

            for idx, kw in enumerate(keywords, 1):
                # 목표 달성하면 중단
                if len(all_blog_ids) >= total_target:
                    self.logger.log(f"✅ 목표 {total_target}개 달성! 수집 완료")
                    break

                remaining = total_target - len(all_blog_ids)
                self.logger.log(f"🔍 [{idx}/{len(keywords)}] '{kw}' 검색 중... (남은 목표: {remaining}개)")
                self._update_status(f"🔍 [{idx}/{len(keywords)}] '{kw}' 검색 중...", "blue")
                self.update()

                # 검색 수행
                search_success, search_msg = self.naver.search(kw)
                if not search_success:
                    self.logger.log(f"⚠️ '{kw}' 검색 실패: {search_msg}")
                    continue
                self.logger.log(f"✅ {search_msg}")

                # 글 탭 이동
                self.logger.log("📱 글 탭으로 이동 중...")
                self.update()
                blog_success, blog_msg = self.naver.go_to_blog_tab()
                if not blog_success:
                    self.logger.log(f"⚠️ 글 탭 이동 실패: {blog_msg}")
                    continue
                self.logger.log(f"✅ {blog_msg}")

                # ID 수집 (남은 개수만큼만)
                self.logger.log(f"📋 '{kw}' ID 수집 중... (목표: {remaining}개)")
                self._update_status(f"📋 '{kw}' ID 수집 중...", "blue")
                self.update()
                collect_success, collect_msg, blog_ids = self.naver.collect_blog_ids(remaining)

                if collect_success and blog_ids:
                    all_blog_ids.update(blog_ids)
                    self.logger.log(f"✅ '{kw}' 수집: {len(blog_ids)}개 (총 {len(all_blog_ids)}개)")

            if not all_blog_ids:
                self.logger.log("❌ 수집된 ID가 없습니다.")
                self._update_status("❌ 수집 실패", "red")
                self._reset_ui()
                return

            blog_ids = list(all_blog_ids)
            self.collected_blog_ids = blog_ids
            self.logger.log(f"✅ 전체 수집 완료: {len(blog_ids)}개")
            self._save_blog_ids(blog_ids)

            # 7. 이웃 신청
            self.logger.log("=" * 60)
            self.logger.log("✨ 이웃 신청 시작")
            self.logger.log(f"📊 목표: {target_count}개")
            self.logger.log("=" * 60)
            self._update_status(f"✨ 이웃 신청 중... (0/{target_count})", "orange")
            self.update()

            def progress_callback(msg):
                self.logger.log(msg)
                if "처리 중" in msg:
                    parts = msg.split("/")
                    if len(parts) >= 2:
                        current = parts[0].split("[")[-1]
                        self._update_status(f"✨ 신청 중... ({current}/{target_count})", "orange")
                        self.update()

            apply_success, result_msg, stats = self.naver.apply_neighbor_requests(
                blog_ids=blog_ids,
                target_count=target_count,
                message=message,
                progress_callback=progress_callback
            )

            # 8. 결과 표시
            self.logger.log("=" * 60)
            self.logger.log(f"📈 최종 결과: {result_msg}")
            self.logger.log(f"✓ 성공: {stats['success']}개")
            self.logger.log(f"- 스킵: {stats['skip']}개")
            self.logger.log(f"✗ 실패: {stats['fail']}개")
            self.logger.log("=" * 60)

            final_status = f"✅ 완료! 성공: {stats['success']}개"
            self._update_status(final_status, "green")
            self.login_btn.configure(text="종료", state="normal")

        except Exception as e:
            import traceback
            error_msg = f"❌ 오류: {str(e)}"
            self.logger.log(error_msg)
            self.logger.log(traceback.format_exc())
            self._update_status(error_msg, "red")
            self._reset_ui()

    def _reset_ui(self):
        """UI 초기화"""
        self.login_btn.configure(text="시작")
        self.search_entry.configure(state="normal")
        self.count_entry.configure(state="normal")
        self.message_entry.configure(state="normal")
        self._check_login_fields()

    def _save_blog_ids(self, blog_ids: list[str]):
        """수집된 블로그 ID를 MD 파일로 저장"""
        try:
            with open(os.path.join(BASE_DIR, "collected_blog_ids.md"), "w", encoding="utf-8") as f:
                f.write("# 수집된 블로그 ID 목록\n\n")
                f.write(f"**총 개수:** {len(blog_ids)}개\n\n")
                f.write("| 번호 | 블로그 ID | 블로그 URL |\n")
                f.write("|------|-----------|------------|\n")
                for idx, blog_id in enumerate(blog_ids, 1):
                    url = f"https://blog.naver.com/{blog_id}"
                    f.write(f"| {idx} | {blog_id} | {url} |\n")
            self.logger.log(f"블로그 ID 목록이 collected_blog_ids.md에 저장되었습니다.")
        except Exception as e:
            error_msg = f"블로그 ID 저장 실패: {str(e)}"
            print(error_msg)
            self.logger.log(error_msg)

    def _logout(self):
        """종료"""
        self._save_current_settings()
        self.browser.close()
        self.destroy()


    def _on_closing(self):
        """앱 종료 핸들러"""
        self._save_current_settings()
        self.browser.close()
        self.destroy()

    def _load_saved_settings(self):
        """저장된 설정 불러오기"""
        settings = load_settings()

        # 검색어
        if settings.get("keyword"):
            self.search_entry.insert(0, settings["keyword"])

        # 신청 목표
        if settings.get("count"):
            self.count_entry.delete(0, "end")
            self.count_entry.insert(0, settings["count"])

        # 메시지
        if settings.get("message"):
            self.message_entry.delete("1.0", "end")
            self.message_entry.insert("1.0", settings["message"])

        # 로그인 버튼 상태 체크
        self._check_login_fields()

    def _save_current_settings(self):
        """현재 설정 저장"""
        keyword = self.search_entry.get().strip()
        count = self.count_entry.get().strip()
        message = self.message_entry.get("1.0", "end-1c").strip()

        save_settings("", "", keyword, count, message)
