from playwright.sync_api import sync_playwright, expect
import time

def verify_ui(page):
    print("Navigating to app...")
    page.goto("http://localhost:5173")

    print("Waiting for Import button...")
    # Wait for toolbar
    expect(page.get_by_role("button", name="Import")).to_be_visible(timeout=10000)

    print("Checking Sidebar...")
    # Check Sidebar
    expect(page.get_by_text("Project Manager")).to_be_visible()

    print("Checking Viewports...")
    # Check Viewports
    expect(page.get_by_text("AXIAL")).to_be_visible()
    expect(page.get_by_text("SAGITTAL")).to_be_visible()
    expect(page.get_by_text("CORONAL")).to_be_visible()
    expect(page.get_by_text("3D")).to_be_visible()

    print("Taking screenshot...")
    # Take screenshot
    page.screenshot(path="/home/jules/verification/ui_screenshot.png")
    print("Screenshot saved.")

if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_viewport_size({"width": 1280, "height": 800})
        try:
            verify_ui(page)
        except Exception as e:
            print(f"Verification failed: {e}")
            page.screenshot(path="/home/jules/verification/error.png")
        finally:
            browser.close()
