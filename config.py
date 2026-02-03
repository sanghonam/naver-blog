import os

# 앱 설정
APP_NAME = "네이버 블로그 서로이웃 자동화"
APP_VERSION = "1.0.0"
WINDOW_WIDTH = 700
WINDOW_HEIGHT = 700

# 경로 설정
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BROWSER_DATA_DIR = os.path.join(BASE_DIR, "browser_data")

# 브라우저 설정 (모바일 에뮬레이션)
BROWSER_VIEWPORT = {"width": 390, "height": 844}
BROWSER_LOCALE = "ko-KR"
BROWSER_USER_AGENT = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
)

# 네이버 URL (모바일)
NAVER_LOGIN_URL = "https://nid.naver.com/nidlogin.login?svctype=262144&url=https%3A%2F%2Fm.blog.naver.com%2FRecommendation.naver%3F"
NAVER_MAIN_URL = "https://m.naver.com"
NAVER_BLOG_URL = "https://m.blog.naver.com"
