import subprocess
import sys
from pathlib import Path
from config import OUTPUT_DIR, PDF_PASSES

def compile_pdf(tex_path: Path) -> Path:
    tex_path = Path(tex_path)
    pdf_path = tex_path.with_suffix(".pdf")

    cmd = [
        "lualatex",
        "--interaction=nonstopmode",
        f"--output-directory={OUTPUT_DIR}",
        str(tex_path.name),
    ]

    for pass_num in range(1, PDF_PASSES + 1):
        print(f"[LaTeX] Compilation pass {pass_num}/{PDF_PASSES}...")
        result = subprocess.run(
            cmd,
            cwd=OUTPUT_DIR,
            capture_output=True,
            text=True,
        )
        if not pdf_path.exists():
            lines = result.stdout.splitlines()
            print("\n".join(lines[-40:]), file=sys.stderr)
            raise RuntimeError(f"lualatex failed on pass {pass_num}: PDF not produced")
        print(f"[LaTeX] Pass {pass_num} complete.")

    for suffix in [".aux", ".log", ".toc", ".out"]:
        aux = OUTPUT_DIR / tex_path.with_suffix(suffix).name
        if aux.exists():
            aux.unlink()

    print(f"[LaTeX] PDF ready: {pdf_path}")
    return pdf_path
