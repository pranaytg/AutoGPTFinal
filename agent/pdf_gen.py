from fpdf import FPDF
import os

def generate_pdf(results: list[dict], summary: str) -> str:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_font("Helvetica", size=12)

    # Title
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "AutoGPT-for-You - Travel Plan Report", ln=True, align="C")
    pdf.ln(10)

    # Task results
    pdf.set_font("Helvetica", size=12)
    for item in results:
        task = item["task"]
        result = item["result"]
        pdf.multi_cell(0, 10, f"🛠️ Task: {task['tool']} → {task['input']}\n📋 Result: {result}")
        pdf.ln(2)

    # Summary
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "🧠 GPT-Curated Final Summary", ln=True)
    pdf.set_font("Helvetica", size=12)
    pdf.multi_cell(0, 10, summary)

    output_path = "travel_plan.pdf"
    pdf.output(output_path)
    return output_path
