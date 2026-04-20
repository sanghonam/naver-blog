from playwright.sync_api import sync_playwright, BrowserContext, Page
from config import BROWSER_DATA_DIR, BROWSER_VIEWPORT, BROWSER_LOCALE, BROWSER_USER_AGENT
import threading


class BrowserManager:
    """Playwright 브라우저 관리 클래스 (스레드 안전)"""

    def __init__(self):
        self._thread_local = threading.local()
        self._main_playwright = None
        self._main_context: BrowserContext = None
        self._main_page: Page = None

    @property
    def page(self) -> Page:
        """현재 스레드의 페이지 반환"""
        # 스레드 로컬 페이지가 있으면 그걸 사용
        if hasattr(self._thread_local, 'page') and self._thread_local.page:
            return self._thread_local.page
        # 없으면 메인 페이지 사용
        return self._main_page

    @property
    def is_open(self) -> bool:
        return self._main_context is not None

    def launch(self) -> Page:
        """브라우저 실행 (모바일 에뮬레이션) - 메인 스레드용"""
        if self._main_playwright is None:
            self._main_playwright = sync_playwright().start()

        # Windows 기본 Edge 사용 → 별도 브라우저 설치 불필요
        self._main_context = self._main_playwright.chromium.launch_persistent_context(
            user_data_dir=BROWSER_DATA_DIR,
            headless=False,
            channel="msedge",
            viewport=BROWSER_VIEWPORT,
            locale=BROWSER_LOCALE,
            user_agent=BROWSER_USER_AGENT,
            is_mobile=True,
            has_touch=True
        )

        # 기존 페이지 사용 또는 새 페이지 생성
        self._main_page = self._main_context.pages[0] if self._main_context.pages else self._main_context.new_page()
        return self._main_page

    def get_thread_page(self) -> Page:
        """현재 스레드에서 사용할 페이지 획득"""
        # 이미 스레드 로컬 컨텍스트가 있으면 재사용
        if hasattr(self._thread_local, 'page') and self._thread_local.page:
            return self._thread_local.page

        # 새로운 playwright 인스턴스 생성 (persistent context 공유)
        thread_playwright = sync_playwright().start()
        thread_context = thread_playwright.chromium.launch_persistent_context(
            user_data_dir=BROWSER_DATA_DIR,
            headless=False,
            viewport=BROWSER_VIEWPORT,
            locale=BROWSER_LOCALE,
            user_agent=BROWSER_USER_AGENT,
            is_mobile=True,
            has_touch=True
        )

        # 페이지 생성
        thread_page = thread_context.pages[0] if thread_context.pages else thread_context.new_page()

        # 스레드 로컬에 저장
        self._thread_local.playwright = thread_playwright
        self._thread_local.context = thread_context
        self._thread_local.page = thread_page

        return thread_page

    def goto(self, url: str):
        """페이지 이동"""
        if self._main_page:
            self._main_page.goto(url)
            self._main_page.wait_for_load_state("networkidle")

    def close(self):
        """브라우저 종료"""
        # 스레드 로컬 리소스 정리
        if hasattr(self._thread_local, 'context'):
            try:
                self._thread_local.context.close()
            except:
                pass
        if hasattr(self._thread_local, 'playwright'):
            try:
                self._thread_local.playwright.stop()
            except:
                pass

        # 메인 리소스 정리
        if self._main_context:
            try:
                self._main_context.close()
            except:
                pass
            self._main_context = None
            self._main_page = None

        if self._main_playwright:
            try:
                self._main_playwright.stop()
            except:
                pass
            self._main_playwright = None
