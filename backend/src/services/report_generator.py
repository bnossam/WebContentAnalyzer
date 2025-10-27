# backend/services/report_generator.py
from fpdf import FPDF

class ReportGenerator:
    def generate_report(self, analysis_results):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        
        for url, result in analysis_results.items():
            pdf.cell(200, 10, txt=f"Analysis for {url}", ln=True, align='C')
            # Add more details to the report
            
        report_path = "analysis_report.pdf"
        pdf.output(report_path)
        return report_path
