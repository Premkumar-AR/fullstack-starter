# Archived GitHub automation

This template uses local checks. The nine files in `github-workflows/` preserve the previous Actions definitions, including deployment. The adjacent `dependabot.yml` preserves the version-update schedule. All ten files were moved byte-for-byte from commit `aae59e7`. New repositories created from this revision inherit the archive.

GitHub discovers workflow YAML under `.github/workflows/` and reads the Dependabot version-update schedule from `.github/dependabot.yml` on the default branch. Files in this documentation directory are inert. Previous runs and existing pull requests have their own history. Repository or organization settings for Dependabot security updates are managed separately. [GitHub workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [Dependabot configuration](https://docs.github.com/en/code-security/dependabot/dependabot-version-updates/configuration-options-for-the-dependabot.yml-file)

## Verify a checkout

Run `git ls-files -- .github/workflows .github/dependabot.yml .github/dependabot.yaml` from the root. The expected output is empty. Run the backend, frontend and browser checks in the [setup guide](../../README.md#verification).

## Restore selected automation later

On a review branch in the consuming repository, choose the definitions the maintainers want. Review triggers, branch names, action pins, token permissions and runner requirements. The archived deployment definition targets a self-hosted runner and requires separate credentials and an explicit deployment decision.

1. For Actions, create `.github/workflows/` and move each selected YAML file there using its original filename. Review paths and scripts against that project's current checkout.
2. For scheduled dependency updates, move `dependabot.yml` from this archive to `.github/dependabot.yml`. Review its package directories, grouping and schedule.
3. Review the resulting diff before publishing the branch. A restored workflow can run as soon as an event matches its triggers. Scheduled dependency updates take effect from the default branch.
