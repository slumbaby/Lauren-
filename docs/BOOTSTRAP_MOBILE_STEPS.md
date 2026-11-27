# Mobile GitHub bootstrap — one archive upload, one workflow file

This repository package is too large to upload directory-by-directory on a phone. Use the single archive and the small GitHub Actions importer.

## Step A — upload one file

1. Open `https://github.com/slumbaby/Lauren-`.
2. Choose **Add file → Upload files** (or return to the upload page if it is already open).
3. Choose the downloaded file named `LAUREN_REPOSITORY_BOOTSTRAP.zip`.
4. Commit message: `Upload Lauren recovery bootstrap`.
5. Commit to `main`.

The archive is under GitHub's 25 MiB browser-upload limit. It is a ZIP containing the project tree; GitHub will store it as one ZIP until the importer workflow extracts it.

## Step B — create the importer file

After Step A has committed, choose **Add file → Create new file**.

In the filename field, enter exactly:

`.github/workflows/import-recovery.yml`

Paste the complete contents of the separate `LAUREN_IMPORT_RECOVERY_WORKFLOW.yml` file supplied with this package, then commit it to `main`.

The workflow runs automatically. It safely extracts the ZIP, verifies the package hashes, runs the Python/Node tests, removes the uploaded ZIP from the repository, and commits the extracted project source. It does **not** deploy anything to Cloudflare.

## What success looks like

Open **Actions**. A run named **Import and verify Lauren recovery source** should complete successfully. Its final commit should add `src/`, `docs/`, `memory/`, `recovery/`, `tests/`, and the project README.

If it fails, send the workflow run screenshot/log. Do not paste any tokens or secrets.
