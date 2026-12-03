from pathlib import Path
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = "http://127.0.0.1:8000/index.html"
SCREENSHOT_DIR = ROOT / "evidencias"
SCREENSHOT_DIR.mkdir(exist_ok=True)

@pytest.fixture
def driver():
    options = Options()
    # Para ver el navegador, comenta la siguiente línea.
   ## options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,1000")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    browser = webdriver.Chrome(options=options)
    browser.get("http://127.0.0.1:8000/")
    browser.execute_script("window.localStorage.clear(); window.sessionStorage.clear();")
    browser.get(BASE_URL)
    yield browser
    browser.quit()

@pytest.fixture
def wait(driver):
    return WebDriverWait(driver, 8)

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and "driver" in item.funcargs:
        browser = item.funcargs["driver"]
        safe_name = item.name.replace("/", "_").replace("\\", "_")
        image_path = SCREENSHOT_DIR / f"{safe_name}.png"
        browser.save_screenshot(str(image_path))
        try:
            import pytest_html
            extras = getattr(report, "extras", [])
            extras.append(pytest_html.extras.image(str(image_path), name="Captura de pantalla"))
            report.extras = extras
        except (ImportError, AttributeError):
            pass
