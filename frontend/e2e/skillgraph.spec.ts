import { test, expect } from "@playwright/test";

test.describe("SkillGraph End-to-End Workflows", () => {
  test("learner signs in, inspects DAG, views gap analysis, saves learning path, and verifies responsive viewports", async ({
    page,
  }) => {
    const consoleErrors: string[] = [];
    const pageErrors: string[] = [];
    page.on("console", (m) => {
      if (m.type() === "error") consoleErrors.push(m.text());
    });
    page.on("pageerror", (e) => pageErrors.push(e.message));

    await page.setViewportSize({ width: 1280, height: 800 });
    await page.goto("/");
    await expect(page.getByText("SkillGraph").locator("visible=true").first()).toBeVisible();

    await page.goto("/login");
    await page.getByRole("button", { name: /Learner \(Maya Lin\)/i }).click();
    await expect(page).toHaveURL("/");
    await expect(page.getByText(/Welcome back, Maya Lin/i)).toBeVisible();

    await page.goto("/taxonomy");
    await expect(page.getByText("Python Engineering")).toBeVisible();

    await page.goto("/graph");
    await expect(
      page.getByRole("img", { name: /Interactive skill prerequisite/i })
    ).toBeVisible();

    await page.goto("/gap-analysis");
    await expect(page.getByText(/Overall Readiness/i)).toBeVisible();
    await expect(page.getByText(/Assessor Verified/i)).toBeVisible();

    await page.goto("/learning-paths");
    await page.getByRole("button", { name: /Save Roadmap/i }).click();
    await expect(page.getByText(/Saved Roadmaps/i)).toBeVisible();

    await page.screenshot({ path: "../test-results/desktop-verified.png", animations: "disabled" });

    for (const vp of [
      { name: "tablet", width: 768, height: 1024 },
      { name: "mobile", width: 390, height: 844 },
    ]) {
      await page.setViewportSize({ width: vp.width, height: vp.height });
      const overflow = await page.evaluate(
        () => document.documentElement.scrollWidth > document.documentElement.clientWidth
      );
      expect(overflow).toBe(false);
      await page.screenshot({ path: `../test-results/${vp.name}-verified.png`, animations: "disabled" });
    }

    expect(consoleErrors).toEqual([]);
    expect(pageErrors).toEqual([]);
  });
});
