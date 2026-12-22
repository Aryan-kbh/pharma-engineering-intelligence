# GitHub publication checklist and instructions
Release candidate v0.5C · 22 December 2026. **Not published. No license selected.**

## Owner approval gate
- [ ] Review the final README, screenshots, synthetic-data disclaimer and historical evidence, including the failed cases.
- [ ] Confirm intended GitHub account, repository name, visibility (private or public), content and license choice. Suggested name: `pharma-engineering-intelligence`; suggested visibility initially private. These are suggestions, not settings applied.
- [ ] If making public, confirm permission to share all included material and select a license only if desired. Until then do not add a license. Do not copy company data or claim affiliation.
- [ ] Keep the final ZIP immutable. Extract to a new short path; don't use the Power BI working copy that was configured for Desktop or a directory containing a key.
- [ ] Confirm the release tree has no .env, private credential, cache, configured native model, venv or scratch exports. `.env.example` is an empty-key template.
- [ ] Run the local commands in [reproducibility](REPRODUCIBILITY.md#verify-the-checkpoint); no genuine API request necessary. Full native totals and all slices remain separately unestablished.

## Exact Windows PowerShell publication steps (only after approval)
1. Extract the ZIP, then open PowerShell in the extracted inner folder that contains README.md. For example, if you extracted to C:\PEI-release, use:
   ```powershell
   Set-Location "C:\PEI-release\pharma-engineering-intelligence"
   git --version
   git status
   ```
   The last command should report not a Git repository for a fresh extraction. If it finds a repository, stop and check its root before continuing.
2. On GitHub, sign in to the intended account, select New repository and enter your approved name, description and visibility. Do not initialise README, .gitignore or license; the existing files are supplied. Click Create repository only after approval. Copy its HTTPS URL.
3. Set up the local repository and preview the index. Use your own name and GitHub-provided no-reply address if you prefer not to publish your personal email.
   ```powershell
   git init -b main
   git config user.name "YOUR_GITHUB_DISPLAY_NAME"
   git config user.email "YOUR_GITHUB_NOREPLY_ADDRESS"
   git add --all
   git status --short
   git diff --cached --stat
   git ls-files
   ```
   Inspect all staged files; no ZIP, local credentials, native cache, build or dependency directory should be tracked. If unexpected files appear, stop before committing and remove them from the index. Do not remove historical evaluation JSONs.
4. Commit, set remote (replace the placeholder with your actual copied HTTPS URL), and confirm destination.
   ```powershell
   git commit -m "Release v0.5C: verified portfolio candidate"
   git remote add origin https://github.com/YOUR_USERNAME/pharma-engineering-intelligence.git
   git remote -v
   git push -u origin main
   ```
   Use Git Credential Manager/browser sign-in when prompted; never put a token in the URL or repository. If push fails because the repository is not empty, stop, inspect and resolve rather than force-pushing.
5. On GitHub, open the repository, inspect README, gallery images, links and file tree. Open Actions and inspect both configured Python 3.11 and 3.12 jobs. A local pass does not imply remote CI passes. Resolve any issue before making claims; do not silently remove failing tests.
6. Only after owner approval and successful CI, tag the exact committed candidate:
   ```powershell
   git tag -a v0.5C -m "Pharma Engineering Intelligence v0.5C"
   git push origin v0.5C
   ```
   On GitHub select Releases, Draft a new release, choose the existing v0.5C tag, title it v0.5C, and paste [release notes](RELEASE_NOTES.md). Mark as pre-release if treating outstanding platform checks as a release-candidate boundary. If attaching the verified ZIP, attach the original final archive, not a local configured copy. Publish release only when you approve it. Set public visibility only if you explicitly approve that.
7. Verify the release page, tag and clone/download from a fresh directory. Confirm GitHub Actions status and link the repo in your CV/LinkedIn only once the intended audience can access it.

## Publication status
No repository created, no commit pushed, no release or license created in Phase 5C.4. The project is complete for the planned development scope; GitHub publication and subsequent CI are owner actions, not a new development phase.
