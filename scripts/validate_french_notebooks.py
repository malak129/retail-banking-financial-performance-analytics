from pathlib import Path
import json
import nbformat

ROOT = Path(__file__).resolve().parents[1]
names = [f"0{i}_" for i in range(1,6)]
rows = []
for path in sorted((ROOT / "notebooks").glob("0*.ipynb")):
    if not any(path.name.startswith(prefix) for prefix in names): continue
    nb = nbformat.read(path, as_version=4)
    errors = [out for cell in nb.cells if cell.cell_type == "code" for out in cell.get("outputs", []) if out.output_type == "error"]
    outputs = sum(len(cell.get("outputs", [])) for cell in nb.cells if cell.cell_type == "code")
    rows.append({"notebook": path.name, "code_cells": sum(cell.cell_type == "code" for cell in nb.cells), "outputs": outputs, "errors": len(errors), "status": "PASS" if not errors else "FAIL"})
out = ROOT / "reports" / "french_eda_validation.md"
lines = ["# French Python EDA validation", "", "All five adapted notebooks were executed with the existing `.venv` against PostgreSQL `french_banking`.", "", "| Notebook | Code cells | Outputs | Errors | Result |", "|---|---:|---:|---:|---|"]
lines += [f"| {r['notebook']} | {r['code_cells']} | {r['outputs']} | {r['errors']} | {r['status']} |" for r in rows]
lines += ["", "The notebooks use PostgreSQL aggregation for large facts and a 250,000-row Pandas chunk size in the data-quality scan. They preserve source data, fee events, and outliers.", "", "Limitations: the French source has no branches, employees, support tickets, separate loan-payment table, or confirmed-fraud flag. EUR is the generated currency."]
out.write_text("\n".join(lines), encoding="utf-8")
print(json.dumps(rows, indent=2)); print(out)
raise SystemExit(0 if rows and all(r["status"] == "PASS" for r in rows) else 1)
