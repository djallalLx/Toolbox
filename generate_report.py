from collections import Counter

from fpdf import FPDF

from pathlib import Path
import tempfile
import os
import logger


def printable(value):
    # Helvetica covers Latin-1. Keep other characters readable as escapes.
    return str(value).encode("latin-1", "backslashreplace").decode("latin-1")


class PDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 15)
        self.set_text_color(22, 65, 98)
        self.cell(0, 12, "Toolbox / Journal d'audit", new_x="LMARGIN", new_y="NEXT")
        self.ln(3)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "", 9)
        self.cell(0, 8, f"Page {self.page_no()}", align="C")

    def line_text(self, text, heading=False):
        self.set_font("Helvetica", "B" if heading else "", 11)
        self.set_text_color(*(22, 65, 98) if heading else (37, 45, 54))
        self.multi_cell(0, 6, printable(text), new_x="LMARGIN", new_y="NEXT")


def generate_report():
    output = Path(logger.log_file).with_name("intrusion_test_toolbox_detailed_report.pdf")
    try:
        logs = logger.read_logs(logger.log_file)
        if not logs:
            print("Aucune action enregistrée. Aucun rapport généré.")
            return None
        pdf = PDF()
        pdf.set_title("Toolbox - Journal d'audit")
        pdf.set_auto_page_break(True, 22)
        pdf.add_page()
        counts = Counter(str(row["module"]) for row in logs)
        pdf.line_text(f"Actions enregistrées : {len(logs)}", heading=True)
        for module, count in counts.most_common():
            pdf.line_text(f"{module} : {count}")
        pdf.ln(6)
        for row in logs:
            if pdf.get_y() + 18 > pdf.page_break_trigger:
                pdf.add_page()
            pdf.line_text(f"{row['timestamp']} | {row['module']}", heading=True)
            pdf.line_text(row["action"])
            pdf.ln(4)
        with tempfile.NamedTemporaryFile(dir=output.parent, delete=False) as temp:
            temporary = Path(temp.name)
        try:
            pdf.output(str(temporary))
            os.replace(temporary, output)
        finally:
            temporary.unlink(missing_ok=True)
    except (OSError, ValueError) as error:
        print(f"Rapport non généré : {error}")
        return None
    print(f"Rapport enregistré dans {output}")
    return str(output)


if __name__ == "__main__":
    generate_report()
