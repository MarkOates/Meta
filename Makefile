
.PHONY: all audit report clean rebuild

all: audit report

audit:
	@echo "Starting workspace audit..."
	@python3 audit_workspace.py

report:
	@echo "Generating HTML reports..."
	@python3 generate_reports.py

rebuild: clean all

clean:
	@echo "Cleaning build artifacts..."
	@rm -rf build/projects build/index.html build/components_db.json build/duplicates.html
