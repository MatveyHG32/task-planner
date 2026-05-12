"""Take screenshots of all main pages — used as Figma source material and report assets."""

import asyncio
import sys
from pathlib import Path

from playwright.async_api import async_playwright

BASE_URL = "http://127.0.0.1:8765"
OUT_DIR = Path(__file__).resolve().parent.parent / "design" / "screens"
VIEWPORT = {"width": 1366, "height": 900}


async def login(page, username_or_email: str, password: str) -> None:
    await page.goto(f"{BASE_URL}/login", wait_until="networkidle")
    await page.fill('input[name="username_or_email"]', username_or_email)
    await page.fill('input[name="password"]', password)
    await page.click('button[type="submit"]')
    await page.wait_for_url(f"{BASE_URL}/dashboard", timeout=10_000)


async def capture(page, path: str, filename: str) -> None:
    url = f"{BASE_URL}{path}"
    await page.goto(url, wait_until="networkidle")
    await page.wait_for_timeout(400)
    target = OUT_DIR / filename
    await page.screenshot(path=str(target), full_page=True)
    print(f"[screenshot] {filename}  <-  {path}")


async def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        context = await browser.new_context(
            viewport=VIEWPORT, device_scale_factor=2, locale="ru-RU"
        )
        page = await context.new_page()

        # Public pages
        await capture(page, "/", "01-welcome.png")
        await capture(page, "/register", "02-register.png")
        await capture(page, "/login", "03-login.png")

        # Authenticated as matvey
        await login(page, "matvey", "password123")
        await capture(page, "/dashboard", "04-dashboard.png")
        await capture(page, "/dashboard?status=todo", "05-dashboard-filter-todo.png")
        await capture(page, "/tasks/new", "06-task-new.png")
        await capture(page, "/tasks/1", "07-task-detail.png")
        await capture(page, "/tasks/1/edit", "08-task-edit.png")
        await capture(page, "/profile", "09-profile.png")

        # Error pages
        await capture(page, "/tasks/9999", "10-task-not-found.png")

        # Empty state — log in as a freshly created user with no tasks
        # (simulate by logging out and registering)
        await page.goto(f"{BASE_URL}/logout")  # GET will fail, but cookie cleared via POST
        await context.clear_cookies()
        await page.goto(f"{BASE_URL}/register", wait_until="networkidle")
        await page.fill('input[name="email"]', "empty@example.com")
        await page.fill('input[name="username"]', "empty_user")
        await page.fill('input[name="full_name"]', "Пустой Демо")
        await page.fill('input[name="password"]', "password123")
        await page.fill('input[name="password_confirm"]', "password123")
        await page.click('button[type="submit"]')
        await page.wait_for_url(f"{BASE_URL}/dashboard", timeout=10_000)
        await capture(page, "/dashboard", "11-dashboard-empty.png")

        await browser.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
