"""Build two_vectors.ipynb from two_vectors.py (cells split on '# %%')."""
import sys, nbformat as nbf
from pathlib import Path
here = Path(__file__).parent
nb = nbf.v4.new_notebook()
for chunk in (here / "two_vectors.py").read_text().split("# %%")[1:]:
    md = chunk.startswith(" [markdown]")
    body = chunk.split("\n", 1)[1].rstrip("\n")
    if md:
        body = "\n".join(l[2:] if l.startswith("# ") else l.lstrip("#") for l in body.split("\n"))
        nb.cells.append(nbf.v4.new_markdown_cell(body))
    else:
        body = body.replace("# !pip", "!pip")
        nb.cells.append(nbf.v4.new_code_cell(body))
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, here / "two_vectors.ipynb")
