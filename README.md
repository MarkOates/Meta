# Meta Project: Workspace Auditor

This project provides tools to audit, catalog, and analyze components across the entire development workspace.

## Features
- **Workspace-wide Audit**: Crawls all repositories to map components and their fragments (YAML, Header, Source, Test, Docs).
- **Duplication Detection**: Identifies components with the same name across different projects to track version drift.
- **Floating Namespace Analysis**: Detects namespaces that lack a "home" project in the root directory.
- **Static Site Generation**: Produces a comprehensive HTML dashboard for exploring the audit results.

## Usage

Use the provided `Makefile` to manage the audit process:

```bash
# Run the full audit and generate reports
make

# Refresh only the JSON database (fast scan)
make audit

# Generate HTML reports from the existing database
make report

# Clean all build artifacts and run a fresh audit
make rebuild
```

## Output
All generated files are placed in the `build/` directory:
- `index.html`: The main dashboard and project index.
- `duplicates.html`: A complete list of all duplicated components.
- `projects/`: Individual HTML reports for every discovered project.
- `components_db.json`: The raw extracted data in JSON format.

## Requirements
- Python 3.x
- Standard library modules: `os`, `json`, `glob`, `datetime`
