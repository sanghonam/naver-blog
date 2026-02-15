import os
import sys
import json
import base64

def get_app_dir():
    """앱 데이터 저장 경로 반환"""
    if getattr(sys, 'frozen', False):
        # PyInstaller로 빌드된 앱 → OS별 앱 데이터 폴더에 저장
        if sys.platform == 'darwin':
            # macOS: ~/Library/Application Support/서로이웃자동화
            base = os.path.join(os.path.expanduser('~'), 'Library', 'Application Support')
        elif sys.platform == 'win32':
            # Windows: %APPDATA%\서로이웃자동화
            base = os.environ.get('APPDATA', os.path.expanduser('~'))
        else:
            # Linux: ~/.local/share/서로이웃자동화
            base = os.environ.get('XDG_DATA_HOME', os.path.join(os.path.expanduser('~'), '.local', 'share'))
        app_data = os.path.join(base, '서로이웃자동화')
        os.makedirs(app_data, exist_ok=True)
        return app_data
    else:
        # 일반 Python 스크립트
        return os.path.dirname(os.path.abspath(__file__))

# 앱 설정
APP_NAME = "네이버 블로그 서로이웃 자동화"
APP_VERSION = "1.0.0"
WINDOW_WIDTH = 700
WINDOW_HEIGHT = 700

# 경로 설정
BASE_DIR = get_app_dir()
BROWSER_DATA_DIR = os.path.join(BASE_DIR, "browser_data")
SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")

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

# 설정 저장/불러오기
def _encode(text: str) -> str:
    """간단한 인코딩 (평문 노출 방지용)"""
    return base64.b64encode(text.encode('utf-8')).decode('utf-8')

def _decode(text: str) -> str:
    """디코딩"""
    try:
        return base64.b64decode(text.encode('utf-8')).decode('utf-8')
    except:
        return ""

def save_settings(user_id: str, password: str, keyword: str, count: str, message: str):
    """설정을 파일에 저장"""
    settings = {
        "user_id": user_id,
        "password": _encode(password),
        "keyword": keyword,
        "count": count,
        "message": message
    }
    try:
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"설정 저장 실패: {e}")

def load_settings() -> dict:
    """저장된 설정 불러오기"""
    default = {
        "user_id": "",
        "password": "",
        "keyword": "",
        "count": "",
        "message": "안녕하세요.\n맛집 위주로 포스팅하는 블로거입니다.\n소통하고 싶어서 서이추 신청합니다!\n감사합니다~"
    }
    try:
        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
                settings = json.load(f)
                settings["password"] = _decode(settings.get("password", ""))
                return settings
    except Exception as e:
        print(f"설정 불러오기 실패: {e}")
    return default
