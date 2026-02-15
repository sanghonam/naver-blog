import time
import os
import re
import random
from .browser import BrowserManager
from config import NAVER_LOGIN_URL, NAVER_MAIN_URL, NAVER_BLOG_URL


class NaverService:
    """네이버 관련 기능 서비스 (모바일)"""

    def __init__(self, browser: BrowserManager, logger=None):
        self.browser = browser
        self._logged_in = False
        self._logger = logger

    def set_logger(self, logger):
        """로거 설정"""
        self._logger = logger

    def _log(self, message: str):
        """로그 기록"""
        if self._logger:
            self._logger.log(message)
        else:
            print(message)

    @property
    def is_logged_in(self) -> bool:
        return self._logged_in

    def _log_url(self, step: str):
        """현재 URL을 로그에 기록"""
        if self.browser.page:
            url = self.browser.page.url
            self._log(f"[URL] {step}: {url}")

    def login(self, user_id: str, password: str) -> tuple[bool, str]:
        """네이버 로그인 수행"""
        page = self.browser.page
        if not page:
            return False, "브라우저가 실행되지 않았습니다."

        try:
            # 로그인 페이지로 이동
            page.goto(NAVER_LOGIN_URL)
            page.wait_for_load_state("networkidle")
            time.sleep(1)
            self._log_url("1. 로그인 페이지")

            # 아이디 입력
            id_input = page.wait_for_selector("#id", timeout=10000)
            id_input.click()
            time.sleep(0.3)
            id_input.fill(user_id)
            time.sleep(0.5)

            # 비밀번호 입력
            pw_input = page.wait_for_selector("#pw", timeout=5000)
            pw_input.click()
            time.sleep(0.3)
            pw_input.fill(password)
            time.sleep(0.5)

            # 로그인 버튼 클릭
            login_btn = page.wait_for_selector(".btn_login, #log\\.login, button[type='submit']", timeout=5000)
            login_btn.click()

            # 로그인 결과 대기
            time.sleep(3)
            page.wait_for_load_state("networkidle")

            # 에러 메시지 확인
            error = page.query_selector(".error_message, #err_common, .err_message")
            if error and error.is_visible():
                return False, "아이디 또는 비밀번호가 올바르지 않습니다."

            # 캡챠/2단계 인증 확인
            captcha = page.query_selector("#captcha, .captcha, [class*='captcha']")
            if captcha and captcha.is_visible():
                return False, "캡챠 인증이 필요합니다. 브라우저에서 직접 완료해주세요."

            # 로그인 성공 시 m.blog.naver.com으로 리다이렉트됨
            current_url = page.url
            self._log_url("2. 로그인 성공 후")
            if "m.blog.naver.com" in current_url:
                self._logged_in = True
                return True, "로그인 성공"

            # 그 외 경우 추가 확인
            if self.check_login_status():
                return True, "로그인 성공"
            else:
                return False, "로그인에 실패했습니다."

        except Exception as e:
            return False, str(e)

    def go_to_search_page(self) -> bool:
        """검색 페이지로 이동"""
        page = self.browser.page
        if not page:
            return False

        try:
            # 검색 버튼 클릭
            search_btn = page.wait_for_selector('a[data-click-area="gnb.search"], a[href="/SectionSearch.naver"]', timeout=5000)
            search_btn.click()

            time.sleep(1)
            page.wait_for_load_state("networkidle")
            self._log_url("3. 검색 페이지")
            return True

        except Exception:
            return False

    def search(self, keyword: str) -> tuple[bool, str]:
        """키워드로 검색 수행"""
        page = self.browser.page
        if not page:
            return False, "브라우저가 실행되지 않았습니다."

        try:
            # 검색 입력란 찾기 (placeholder로 찾기)
            search_input = page.wait_for_selector('input[placeholder="검색어를 입력하세요."], form[name="search"] input[type="text"]', timeout=5000)
            search_input.click()
            time.sleep(0.3)
            search_input.fill(keyword)
            time.sleep(0.5)

            # 엔터키로 검색
            search_input.press("Enter")

            time.sleep(2)
            page.wait_for_load_state("networkidle")
            self._log_url(f"4. 검색 결과 (키워드: {keyword})")
            return True, f"'{keyword}' 검색 완료"

        except Exception as e:
            return False, f"검색 실패: {str(e)}"

    def go_to_blog_tab(self) -> tuple[bool, str]:
        """블로그 글 탭으로 이동"""
        page = self.browser.page
        if not page:
            return False, "브라우저가 실행되지 않았습니다."

        try:
            # 글 탭 클릭 (블로그 포스트 목록)
            blog_tab = page.wait_for_selector('a[data-click-area="sch*l.post"], a[href*="SectionPostSearch"]', timeout=5000)
            blog_tab.click()

            time.sleep(2)
            page.wait_for_load_state("networkidle")
            self._log_url("5. 글 탭 (스크롤 전)")

            # 5초간 스크롤 (무한스크롤 로딩)
            self._scroll_for_seconds(5)
            self._log_url("6. 글 탭 (스크롤 후)")

            return True, "글 탭 이동 및 스크롤 완료"

        except Exception as e:
            return False, f"글 탭 이동 실패: {str(e)}"

    def _scroll_for_seconds(self, seconds: int):
        """지정된 시간 동안 스크롤"""
        page = self.browser.page
        if not page:
            return

        end_time = time.time() + seconds
        while time.time() < end_time:
            page.evaluate("window.scrollBy(0, 300)")
            time.sleep(0.3)

    def check_login_status(self) -> bool:
        """로그인 상태 확인 (모바일)"""
        page = self.browser.page
        if not page:
            return False

        try:
            page.goto(NAVER_MAIN_URL)
            page.wait_for_load_state("networkidle")
            time.sleep(1)

            # 모바일 메인에서 로그인 여부 확인
            # 로그인 안됨 -> "로그인" 링크 존재
            login_link = page.query_selector("a[href*='nid.naver.com']")

            # 로그인됨 -> 프로필 영역 또는 "내정보" 등 존재
            profile = page.query_selector(".MyView-module__my_view, [class*='profile'], .my_area")

            self._logged_in = profile is not None
            return self._logged_in

        except Exception:
            return False

    def get_my_blog_id(self) -> str | None:
        """내 블로그 ID 가져오기"""
        if not self._logged_in:
            return None

        page = self.browser.page
        try:
            page.goto(NAVER_BLOG_URL)
            page.wait_for_load_state("networkidle")

            # 모바일 블로그에서 ID 추출
            my_blog_link = page.query_selector("a[href*='blog.naver.com/']")
            if my_blog_link:
                href = my_blog_link.get_attribute("href")
                if href:
                    return href.split("/")[-1]
            return None

        except Exception:
            return None

    def collect_blog_ids(self, target_count: int) -> tuple[bool, str, list[str]]:
        """블로그 ID 수집 (스크롤하면서 중복 제거)"""
        page = self.browser.page
        if not page:
            return False, "브라우저가 실행되지 않았습니다.", []

        collected_ids = set()  # 중복 제거용
        max_scroll_attempts = 100  # 최대 스크롤 시도 횟수
        scroll_count = 0
        no_new_data_count = 0  # 새 데이터가 없는 횟수

        try:
            while len(collected_ids) < target_count and scroll_count < max_scroll_attempts:
                # 현재 페이지의 모든 블로그 링크 찾기
                blog_links = page.query_selector_all('a[href*="blogId="]')

                prev_count = len(collected_ids)

                # 각 링크에서 blogId 추출
                for link in blog_links:
                    href = link.get_attribute("href")
                    if href:
                        # blogId 파라미터 추출 (정규표현식)
                        match = re.search(r'blogId=([^&]+)', href)
                        if match:
                            blog_id = match.group(1)
                            collected_ids.add(blog_id)

                            # 목표 개수 도달 시 중단
                            if len(collected_ids) >= target_count:
                                break

                # 새로운 데이터가 추가되었는지 확인
                if len(collected_ids) == prev_count:
                    no_new_data_count += 1
                    # 5번 연속 새 데이터가 없으면 중단
                    if no_new_data_count >= 5:
                        break
                else:
                    no_new_data_count = 0

                # 목표 개수 도달 시 중단
                if len(collected_ids) >= target_count:
                    break

                # 스크롤 (거리 늘리고 대기 시간 증가)
                page.evaluate("window.scrollBy(0, 1000)")
                time.sleep(1.2)
                scroll_count += 1

            result_list = list(collected_ids)[:target_count]

            if len(result_list) > 0:
                return True, f"{len(result_list)}개의 블로그 ID 수집 완료", result_list
            else:
                return False, "블로그 ID를 찾을 수 없습니다.", []

        except Exception as e:
            return False, f"블로그 ID 수집 실패: {str(e)}", list(collected_ids)

    def apply_neighbor_requests(
        self,
        blog_ids: list[str],
        target_count: int,
        message: str,
        progress_callback: callable = None
    ) -> tuple[bool, str, dict[str, int]]:
        """서로이웃 신청을 순회하며 수행"""
        if progress_callback:
            progress_callback("🔍 로그인 상태 확인 중...")

        if not self._logged_in:
            if progress_callback:
                progress_callback("❌ 로그인이 필요합니다.")
            return False, "로그인이 필요합니다.", {"success": 0, "skip": 0, "fail": 0, "total": 0}

        if progress_callback:
            progress_callback("✅ 로그인 상태 확인 완료")

        stats = {
            "success": 0,
            "skip": 0,
            "fail": 0,
            "total": 0
        }

        try:
            if progress_callback:
                progress_callback(f"🔄 {len(blog_ids)}개 블로그 순회 시작...")

            for idx, blog_id in enumerate(blog_ids, 1):
                # 목표 개수 달성 시 종료
                if stats["success"] >= target_count:
                    if progress_callback:
                        progress_callback(f"🎯 목표 {target_count}개 달성! 중단합니다.")
                    break

                stats["total"] += 1

                if progress_callback:
                    progress_callback(f"[{idx}/{len(blog_ids)}] {blog_id} 처리 중...")

                # 단일 블로그 처리
                try:
                    success, reason = self._apply_single_neighbor(blog_id, message)

                    if success == "DAILY_LIMIT":
                        if progress_callback:
                            progress_callback(f"🚫 {reason} - 작업을 종료합니다.")
                        result_msg = f"🚫 하루 신청 한도 초과! (성공: {stats['success']}개)"
                        return False, result_msg, stats
                    elif success is True:
                        stats["success"] += 1
                        if progress_callback:
                            progress_callback(f"✓ {blog_id}: {reason}")
                    elif success is None:
                        stats["skip"] += 1
                        if progress_callback:
                            progress_callback(f"- {blog_id}: {reason}")
                    else:
                        stats["fail"] += 1
                        if progress_callback:
                            progress_callback(f"✗ {blog_id}: {reason}")

                except Exception as e:
                    stats["fail"] += 1
                    if progress_callback:
                        progress_callback(f"✗ {blog_id}: 예외 발생 - {str(e)}")

                # 목표 달성 확인
                if stats["success"] >= target_count:
                    if progress_callback:
                        progress_callback(f"🎉 목표 {target_count}개 달성!")
                    break

                # 봇 감지 방지: 랜덤 대기 (마지막 반복이 아닐 때만)
                if idx < len(blog_ids) and stats["success"] < target_count:
                    wait_time = random.uniform(2.0, 4.0)
                    if progress_callback:
                        progress_callback(f"⏳ {wait_time:.1f}초 대기...")
                    time.sleep(wait_time)

            # 결과 메시지 생성
            if stats["success"] >= target_count:
                result_msg = f"🎉 목표 달성! {stats['success']}개 신청 완료"
                return True, result_msg, stats
            else:
                result_msg = f"⚠️ 처리 완료 (목표 미달성: {stats['success']}/{target_count})"
                return False, result_msg, stats

        except Exception as e:
            import traceback
            error_detail = traceback.format_exc()
            if progress_callback:
                progress_callback(f"❌ 치명적 오류: {str(e)}")
                progress_callback(f"상세:\n{error_detail}")
            return False, f"이웃 신청 중 오류: {str(e)}", stats

    def _apply_single_neighbor(
        self,
        blog_id: str,
        message: str
    ) -> tuple[bool | None, str]:
        """단일 블로그에 서로이웃 신청"""
        page = self.browser.page
        if not page:
            return False, "브라우저가 실행되지 않았습니다."

        try:
            # Step 1: 블로그 방문
            blog_url = f"https://m.blog.naver.com/PostList.naver?blogId={blog_id}"
            self._log(f"[{blog_id}] 블로그 방문")
            page.goto(blog_url, timeout=8000)
            page.wait_for_load_state("domcontentloaded", timeout=5000)
            time.sleep(0.5)

            # Step 2: 이웃추가 버튼 확인
            add_btn = None
            try:
                # 우선순위 1: data-click-area 속성
                add_btn = page.wait_for_selector(
                    'button.add_buddy_btn__cHOUb[data-click-area="ebc.add"]',
                    timeout=1500
                )
            except:
                try:
                    # 우선순위 2: 텍스트 기반
                    add_btn = page.wait_for_selector(
                        'button:has-text("이웃추가")',
                        timeout=1500
                    )
                except:
                    self._log(f"[{blog_id}] 스킵 - 이웃추가 버튼 없음")
                    return None, "이웃추가 버튼 없음 (이미 이웃이거나 신청 불가)"

            if not add_btn or not add_btn.is_visible():
                self._log(f"[{blog_id}] 스킵 - 이웃추가 버튼 없음")
                return None, "이웃추가 버튼 없음 (이미 이웃이거나 신청 불가)"

            # Step 3: 이웃추가 버튼 클릭
            add_btn.click()
            time.sleep(1)
            page.wait_for_load_state("domcontentloaded", timeout=5000)

            # 이미 서로이웃 신청 진행중인 경우 체크 (한도 초과보다 먼저 확인)
            pending_popup = page.query_selector('p.desc__QgoUl:has-text("신청 진행중"), p:has-text("신청을 취소하시겠습니까")')
            if pending_popup and pending_popup.is_visible():
                # 취소 버튼 클릭하고 스킵
                cancel_btn = page.query_selector('.btn_area__GR3y9 button.btn__mjgk7:not(.green__JXoKx)')
                if cancel_btn:
                    cancel_btn.click()
                    time.sleep(0.3)
                self._log(f"[{blog_id}] 스킵 - 이미 서이추 신청중")
                return None, "이미 서로이웃 신청 진행중 (스킵)"

            # 하루 한도 초과 / 그룹 이웃수 초과 팝업 확인 (이웃추가 버튼 클릭 직후)
            limit_popup = page.query_selector('p:has-text("하루에 신청 가능한 이웃수가 초과"), p:has-text("더이상 이웃을 추가할 수 없습니다"), p:has-text("그룹의 이웃수가 초과")')
            if limit_popup and limit_popup.is_visible():
                limit_text = limit_popup.inner_text()
                if "그룹" in limit_text:
                    self._log(f"[{blog_id}] 🚫 그룹 이웃수 초과")
                    return "DAILY_LIMIT", "그룹 이웃수 초과"
                self._log(f"[{blog_id}] 🚫 하루 한도 초과")
                return "DAILY_LIMIT", "하루 신청 한도 초과"

            # Step 4: 서로이웃 라디오 선택
            try:
                radio = page.wait_for_selector(
                    '#bothBuddyRadio, input[value="1"]',
                    timeout=2000
                )
            except:
                self._log(f"[{blog_id}] 스킵 - 서로이웃 옵션 없음")
                return None, "서로이웃 선택 옵션을 찾을 수 없습니다."

            # 서로이웃 신청이 disabled인지 확인
            is_disabled = radio.is_disabled()
            if is_disabled:
                self._log(f"[{blog_id}] 스킵 - 서로이웃 비활성화")
                return None, "서로이웃 신청 비활성화 (스킵)"

            if not radio.is_checked():
                radio.click()
                time.sleep(0.3)

            # Step 5: 메시지 입력
            try:
                textarea = page.wait_for_selector(
                    'textarea.textarea_t1, textarea',
                    timeout=2000
                )
            except:
                self._log(f"[{blog_id}] 실패 - 메시지 입력란 없음")
                return False, "메시지 입력란을 찾을 수 없습니다."

            textarea.click()
            time.sleep(0.2)
            textarea.fill(message)
            time.sleep(0.3)

            # Step 6: 그룹 옵션 목록 수집
            group_select = page.query_selector('#buddyGroupSelect')
            group_options = page.query_selector_all('#buddyGroupSelect option') if group_select else []
            current_group_idx = 0
            if group_select and group_options:
                current_value = group_select.input_value()
                for i, opt in enumerate(group_options):
                    if opt.get_attribute('value') == current_value:
                        current_group_idx = i
                        break

            # Step 7: 확인 버튼 클릭 및 결과 확인 (그룹 재시도 루프)
            while True:
                try:
                    confirm_btn = page.wait_for_selector(
                        '.btn_ok, button:has-text("확인")',
                        timeout=2000
                    )
                except:
                    self._log(f"[{blog_id}] 실패 - 확인 버튼 없음")
                    return False, "확인 버튼을 찾을 수 없습니다."

                confirm_btn.click()
                time.sleep(0.3)

                # 결과 확인 (완료/에러)
                group_exceeded = False
                for _ in range(5):
                    # 완료 메시지 확인
                    success_msg = page.query_selector('.set_txt_t1 .desc, span:has-text("신청하였습니다")')
                    if success_msg and success_msg.is_visible():
                        self._log(f"[{blog_id}] ✅ 신청 완료")
                        return True, "서로이웃 신청 완료"

                    # 하루 한도 초과 / 그룹 이웃수 초과 팝업 확인
                    limit_popup = page.query_selector('p:has-text("하루에 신청 가능한 이웃수가 초과"), p:has-text("그룹의 이웃수가 초과")')
                    if limit_popup and limit_popup.is_visible():
                        limit_text = limit_popup.inner_text()
                        if "그룹" in limit_text:
                            group_exceeded = True
                            break
                        self._log(f"[{blog_id}] 🚫 하루 한도 초과")
                        return "DAILY_LIMIT", "하루 신청 한도 초과"

                    # 에러 메시지 확인
                    error_msg = page.query_selector('.error, .alert, .error_message')
                    if error_msg and error_msg.is_visible():
                        error_text = error_msg.inner_text()
                        self._log(f"[{blog_id}] ❌ 에러: {error_text}")
                        if "초과" in error_text or "한도" in error_text or "그룹" in error_text:
                            return "DAILY_LIMIT", "한도 초과"
                        return False, f"신청 실패: {error_text}"

                    time.sleep(0.2)

                if group_exceeded:
                    # 팝업 확인 버튼 클릭하여 닫기 (팝업 버튼은 <a> 태그)
                    popup_btn = page.query_selector('#_alertLayerClose') or page.query_selector('.lyr_popup a.btn_100')
                    if popup_btn:
                        popup_btn.click()
                        time.sleep(0.3)

                    # 다음 그룹 선택
                    current_group_idx += 1
                    if current_group_idx >= len(group_options):
                        self._log(f"[{blog_id}] 🚫 모든 그룹 이웃수 초과")
                        return "DAILY_LIMIT", "모든 그룹 이웃수 초과"

                    next_value = group_options[current_group_idx].get_attribute('value')
                    next_name = group_options[current_group_idx].inner_text().strip()
                    page.select_option('#buddyGroupSelect', value=next_value)
                    self._log(f"[{blog_id}] 그룹 변경 → {next_name}")
                    time.sleep(0.3)
                    continue

                # 5번 체크해도 에러 없으면 완료
                self._log(f"[{blog_id}] ✅ 신청 완료")
                return True, "서로이웃 신청 완료"

        except Exception as e:
            # 타임아웃이나 기타 예외는 스킵으로 처리
            error_str = str(e)
            print(f"[DEBUG] 예외 발생: {error_str}")
            if "Timeout" in error_str or "timeout" in error_str:
                return None, f"타임아웃 (스킵)"
            return False, f"오류: {error_str}"
