import { test, expect } from "@playwright/test";

test.describe("SkillGraph End-to-End Workflows", () => {
  test("learner signs in, inspects DAG, views gap analysis, and saves learning path", async ({
    page,
  }) => {
    await page.goto("/");
    await expect(page.getByText("SkillGraph")).toBeVisible();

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
  });
});
