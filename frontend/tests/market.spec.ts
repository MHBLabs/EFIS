import { test, expect, Page } from "@playwright/test";
import { readFile } from "node:fs/promises";
import type { Summary } from "../src/market";

async function open(page: Page) {
  await page.goto("/");
  await expect(page.getByRole("slider")).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}

async function shot(page: Page, name: string) {
  if (process.env.EFIS_CAPTURES)
    await page.screenshot({
      fullPage: true,
      path: process.env.EFIS_CAPTURES + "/" + name + ".png",
    });
}

test("live database, range filters, keyboard inspection and export", async ({
  page,
  request,
}) => {
  const summary: Summary = await (await request.get("/api/overview/")).json();
  await open(page);
  await expect(page.locator(".instrument")).toHaveCount(
    summary.instruments.length,
  );
  await shot(page, "EFIS-desktop");
  await page.locator(".card").first().click();
  const item = summary.instruments[0];
  await expect(page.getByRole("combobox")).toHaveValue(item.symbol);
  await page.getByRole("button", { name: "1W", exact: true }).click();
  const count = page.locator(".metrics strong").last();
  await expect(count).toHaveText(/^[1-8]$/);
  const slider = page.getByRole("slider");
  await slider.press("ArrowLeft");
  await expect(page.locator(".tooltip")).toBeVisible();
  await page.getByTitle("Line chart").click();
  await expect(page.getByTitle("Line chart")).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  await page.getByTitle("Custom dates").click();
  const day = item.latest!.source_date;
  await page.getByLabel("From", { exact: true }).fill(day);
  await page.getByText("Apply", { exact: true }).click();
  await expect(count).toHaveText("1");
  const download = page.waitForEvent("download");
  await page.getByTitle("Download CSV").click();
  const csv = await readFile(await (await download).path(), "utf-8");
  expect(csv.split("\n")).toHaveLength(2);
  expect(csv).toContain(item.symbol + "," + day + "," + item.latest!.price);
  await page.getByTitle("Custom dates").click();
  await page.getByLabel("From", { exact: true }).fill("1900-01-01");
  await page.getByLabel("To", { exact: true }).fill("1900-01-02");
  await page.getByText("Apply", { exact: true }).click();
  await expect(page.getByText("No observations in this range.")).toBeVisible();
  await page.getByText("1Y", { exact: true }).click();
  await page.getByTitle("Expand").click();
  await expect(page.locator(".expanded")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(page.locator(".expanded")).toHaveCount(0);
});

test("instruments filter, persisted favorites and source provenance", async ({
  page,
}) => {
  await open(page);
  await page.getByTitle("Search", { exact: true }).click();
  await page.getByPlaceholder("Search pairs…").fill("gbp");
  await expect(page.locator(".instrument")).toHaveCount(1);
  await page.getByLabel("Favorite GBPUSD", { exact: true }).click();
  await page.reload();
  await page.getByTitle("Favorites only").click();
  await expect(page.locator(".instrument")).toHaveCount(1);
  await page.locator(".instrument").click();
  await expect(page.getByRole("combobox")).toHaveValue("GBPUSD");
  await page.locator("nav").getByText("Instruments").click();
  await page.locator(".instrument").first().click();
  await expect(page.getByRole("slider")).toBeVisible();
  await page.locator("nav").getByText("Data sources").click();
  await expect(page.locator("dl")).toContainText(/[0-9a-f]{64}/);
});

test("RTL, dark and light, responsive widths and persistence", async ({
  page,
}) => {
  await open(page);
  await page.getByLabel("فارسی").click();
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
  await shot(page, "EFIS-fa");
  await page.getByTitle("حالت روشن").click();
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await expect(page.locator("h1")).toHaveText("نمای کلی بازار");
  for (const width of [320, 390, 768, 920, 1280]) {
    await page.setViewportSize({ width, height: 860 });
    await expect(page.getByRole("slider")).toBeVisible();
    await expect
      .poll(() => page.evaluate(() => document.documentElement.scrollWidth))
      .toBe(width);
    if (width === 390) await shot(page, "EFIS-mobile");
  }
});

test("network error, retry, empty state and failed refresh", async ({
  page,
}) => {
  await page.route("**/api/overview/", (route) => route.abort(), { times: 1 });
  await page.goto("/");
  await expect(page.getByRole("status")).toContainText("Cannot load");
  await page.route("**/history/", (route) => route.fulfill({ status: 503 }), {
    times: 1,
  });
  await page.getByText("Refresh", { exact: true }).click();
  await expect(page.getByRole("alert")).toContainText("History unavailable");
  await page.getByText("Retry").click();
  await expect(page.getByRole("slider")).toBeVisible();
  await page.route("**/api/refresh/", (route) =>
    route.fulfill({ status: 502 }),
  );
  await page.getByText("Refresh", { exact: true }).click();
  await expect(page.getByRole("status")).toContainText("Refresh failed");
  await expect(page.getByRole("slider")).toBeVisible();
  await page.route("**/api/overview/", (route) =>
    route.fulfill({ json: { instruments: [] } }),
  );
  await page.reload();
  await expect(page.getByText(/No active instruments/)).toBeVisible();
});

test("live provider refresh with CSRF", async ({ page }) => {
  test.setTimeout(90000);
  test.skip(
    process.env.EFIS_LIVE_TEST !== "1",
    "Opt in to a real network write to the local database.",
  );
  await open(page);
  const pending = page.waitForResponse("**/api/refresh/");
  await page.getByText("Refresh", { exact: true }).click();
  const response = await pending;
  expect(response.status()).toBe(200);
  await expect(page.getByRole("status")).toContainText(/observations/);
});
test("provider separation, comparison and crypto history", async ({ page }) => {
  test.skip(
    process.env.EFIS_MULTI_TEST !== "1",
    "Requires seeded ECB and CoinPaprika history.",
  );
  await open(page);
  await page.getByText("Forex · ECB", { exact: true }).click();
  await expect(page.locator(".instrument")).toHaveCount(1);
  await expect(page.getByText(/EUR\/USD reference comparison/)).toBeVisible();
  await expect(page.getByRole("slider")).toBeVisible();
  await shot(page, "ECB");
  await page.getByText("Crypto · CoinPaprika", { exact: true }).click();
  await expect(page.locator(".instrument")).toHaveCount(2);
  await page.locator(".instrument").filter({ hasText: "ETHUSD" }).click();
  await expect(page.getByRole("combobox")).toHaveValue("ETHUSD");
  await expect(page.getByRole("slider")).toBeVisible();
  await page.setViewportSize({ width: 390, height: 860 });
  await page.getByLabel("فارسی").click();
  await expect(page.locator(".monitor")).toContainText("پردازش پس‌زمینه");
  await expect
    .poll(() => page.evaluate(() => document.documentElement.scrollWidth))
    .toBe(390);
  await shot(page, "crypto-fa");
  await page.locator("nav").getByText("منابع داده").click();
  await expect(page.getByText("تلاش‌های اخیر")).toBeVisible();
});
