"""
Playwright smoketest for the Global Equity Dashboard Streamlit app.
Expects the app to already be running on localhost:8501.
"""
import re
import pytest
from playwright.sync_api import Page, expect


BASE_URL = "http://localhost:8501"

# Streamlit apps can take a while to load data from yfinance
LOAD_TIMEOUT = 120_000  # 2 minutes


@pytest.fixture(scope="module")
def app_page(browser):
    """Open a single browser page for all tests in this module."""
    page = browser.new_page()
    page.goto(BASE_URL, timeout=LOAD_TIMEOUT)

    # Wait for Streamlit to finish loading — the spinner disappears and
    # the main title becomes visible
    page.wait_for_selector("h1", timeout=LOAD_TIMEOUT)

    # Wait for the app to finish running (no more spinners / "Running...")
    # Streamlit shows a status widget while executing; wait for it to vanish.
    page.wait_for_timeout(3000)
    _wait_for_app_idle(page)

    yield page
    page.close()


def _wait_for_app_idle(page: Page, timeout: int = LOAD_TIMEOUT):
    """Wait until Streamlit's 'Running...' indicator disappears."""
    try:
        page.wait_for_selector(
            "[data-testid='stStatusWidget']",
            state="detached",
            timeout=timeout,
        )
    except Exception:
        pass  # widget may never appear if the app loaded instantly


# ── Tests ──────────────────────────────────────────────────────────────


def test_page_title(app_page: Page):
    """Page title contains the expected heading."""
    heading = app_page.locator("h1").first
    expect(heading).to_contain_text("Global Equity Dashboard")


def test_metrics_bar_visible(app_page: Page):
    """All 4 metric cards are rendered."""
    metrics = app_page.locator("[data-testid='stMetric']")
    expect(metrics).to_have_count(4)


def test_metric_labels(app_page: Page):
    """Check that the expected metric labels exist."""
    page_text = app_page.locator("[data-testid='stMetric']").all_inner_texts()
    combined = " ".join(page_text)
    assert "Current XS Vol" in combined
    assert "XS Vol Percentile" in combined
    assert "Avg Pairwise Corr" in combined
    assert "Universe Size" in combined


def test_plotly_charts_rendered(app_page: Page):
    """At least 3 Plotly charts are present (XS vol, heatmap, regime overlay)."""
    charts = app_page.locator(".js-plotly-plot")
    count = charts.count()
    assert count >= 3, f"Expected at least 3 Plotly charts, found {count}"


def test_sidebar_controls(app_page: Page):
    """Sidebar has the rolling-window selector and index multiselect."""
    sidebar = app_page.locator("[data-testid='stSidebar']")
    expect(sidebar).to_be_visible()

    # Rolling Window selectbox
    sidebar_text = sidebar.inner_text()
    assert "Rolling Window" in sidebar_text
    assert "Index Universe" in sidebar_text


def test_no_streamlit_error(app_page: Page):
    """No Streamlit error or exception banners on the page."""
    errors = app_page.locator("[data-testid='stException']")
    assert errors.count() == 0, "Streamlit exception found on page"

    alert_errors = app_page.locator(".stAlert .st-error, [data-testid='stError']")
    assert alert_errors.count() == 0, "Error alert found on page"


def test_footer_github_link(app_page: Page):
    """Footer contains a link to the GitHub repo."""
    link = app_page.locator("a[href*='github.com/gabzotronic/navin_is_rich']")
    expect(link).to_have_count(1)
