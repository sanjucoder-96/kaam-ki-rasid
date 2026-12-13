"""Telugu and Kannada, each in one file (te.py, kn.py), so a native speaker can review every line in one place.

Hindi and Odia stay where they were (prompts.py, pdfgen.py, letters.py, verify_page.py, phone.py); those modules
merge these two files in when they load.
"""
from . import kn, te

BY_CODE = {"te": te, "kn": kn}
