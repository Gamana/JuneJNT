
from html.parser import HTMLParser
from pathlib import Path
import pytest

# Project template directory
PROJECT_ROOT = Path(__file__).parent

TEMPLATES_DIR = (
    PROJECT_ROOT
    / "jobify"
    / "delivery"
    / "templates"
    / "delivery"
)


# HTML Parser
class PageParser(HTMLParser):

    def __init__(self):
        super().__init__()
        self.tags = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def handle_data(self, data):
        self.text.append(data.strip())


# Parse HTML page
def parse_page(filename):
    parser = PageParser()

    file_path = TEMPLATES_DIR / filename

    parser.feed(file_path.read_text(encoding="utf-8"))

    return parser


# Fixture
@pytest.fixture
def index_page():
    return parse_page("index.html")


# Test 1: Page loads
def test_index_page_loads(index_page):
    assert index_page is not None


# Test 2: Heading verification
def test_index_page_has_expected_heading(index_page):
    visible_text = " ".join(filter(None, index_page.text))

    assert "Welcome to JOBIfy" in visible_text


# Test 3: Welcome message
def test_index_page_has_welcome_message(index_page):
    visible_text = " ".join(filter(None, index_page.text))

    assert "Where you meet your first job" in visible_text


# Test 4: New user message
def test_index_page_has_new_user_message(index_page):
    visible_text = " ".join(filter(None, index_page.text))

    assert "If new user :" in visible_text


# Test 5: Existing user message
def test_index_page_has_existing_user_message(index_page):
    visible_text = " ".join(filter(None, index_page.text))

    assert "If existing user :" in visible_text


# Test 6: Signup link
def test_index_page_has_signup_link(index_page):
    links = {
        attrs.get("href")
        for tag, attrs in index_page.tags
        if tag == "a"
    }

    assert "open_signup" in links


# Test 7: Signin link
def test_index_page_has_signin_link(index_page):
    links = {
        attrs.get("href")
        for tag, attrs in index_page.tags
        if tag == "a"
    }

    assert "open_signin" in links
