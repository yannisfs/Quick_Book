from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.colors import black
import re
import time
from gemini_client import GeminiAPIClient

class PDFGenerator:
    def __init__(self, gemini_client: GeminiAPIClient):
        self.client = gemini_client
        if not self.client.is_ready():
            print(f"PDFGenerator: Gemini API client not ready: {self.client.get_error_message()}")

    def _header_and_footer_canvas(self, canvas, doc, main_topic_title):
        canvas.saveState()
        canvas.setFont('Helvetica', 9)

        canvas.drawString(letter[0] - 0.75 * inch, 0.75 * inch, f"Page {doc.page}")

        canvas.setFillColor(black, alpha=0.3)
        canvas.drawString(0.75 * inch, letter[1] - 0.75 * inch, main_topic_title)

        canvas.restoreState()

    def create_single_page_pdf_from_gemini(self, topic, filename="gemini_document.pdf"):
        if not self.client.is_ready():
            return f"Error: Gemini API client not ready. {self.client.get_error_message()}"

        prompt = (
            f"Generate a concise title and a detailed paragraph of text (at least 200 words) about '{topic}'. "
            f"Start with the title on the first line, followed by a newline, then the paragraph. "
            f"Ensure the text is comprehensive and informative. "
            f"Please **bold** important keywords or phrases using double asterisks."
        )

        print(f"Requesting content for '{topic}' from Gemini...")
        try:
            gemini_response = self.client.generate_content(prompt)
            if "API Call Error:" in gemini_response:
                return f"Error from Gemini API: {gemini_response}"
        except Exception as e:
            return f"Failed to get response from Gemini: {e}"

        lines = gemini_response.strip().split('\n', 1)
        title = lines[0].strip() if lines else "Untitled Document"
        body_text = lines[1].strip() if len(lines) > 1 else "No body text generated."

        body_text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', body_text)

        try:
            doc = SimpleDocTemplate(filename, pagesize=letter)
            styles = getSampleStyleSheet()

            title_style = ParagraphStyle(
                'TitleStyle',
                parent=styles['h1'],
                fontSize=24,
                leading=28,
                alignment=TA_CENTER,
                spaceAfter=20
            )

            body_style = ParagraphStyle(
                'BodyStyle',
                parent=styles['Normal'],
                fontSize=12,
                leading=16,
                alignment=TA_LEFT,
                spaceAfter=14
            )

            story = []
            story.append(Paragraph(title, title_style))
            story.append(Paragraph(body_text, body_style))

            doc.build(story)
            return f"Successfully created PDF: {filename}"
        except Exception as e:
            return f"Error creating PDF: {e}"

    def create_multi_page_pdf_from_topics(self, topics, filename="multi_page_gemini_document.pdf"):
        if not self.client.is_ready():
            return f"Error: Gemini API client not ready. {self.client.get_error_message()}"

        main_topic_title = topics[0] if topics else "Document"

        doc = SimpleDocTemplate(
            filename,
            pagesize=letter,
            onFirstPage=lambda canvas, doc: self._header_and_footer_canvas(canvas, doc, main_topic_title),
            onLaterPages=lambda canvas, doc: self._header_and_footer_canvas(canvas, doc, main_topic_title)
        )
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            'TitleStyle',
            parent=styles['h1'],
            fontSize=24,
            leading=28,
            alignment=TA_CENTER,
            spaceAfter=20
        )

        body_style = ParagraphStyle(
            'BodyStyle',
            parent=styles['Normal'],
            fontSize=12,
            leading=16,
            alignment=TA_LEFT,
            spaceAfter=14
        )

        story = []

        for i, topic in enumerate(topics):
            prompt = (
                f"Generate a concise title and a detailed paragraph of text (at least 200 words) about '{topic}'. "
                f"Start with the title on the first line, followed by a newline, then the paragraph. "
                f"Ensure the text is comprehensive and informative. "
                f"Please **bold** important keywords or phrases using double asterisks."
            )

            print(f"Requesting content for '{topic}' (Topic {i+1}/{len(topics)}) from Gemini...")
            gemini_response = ""
            try:
                gemini_response = self.client.generate_content(prompt)
                if "API Call Error:" in gemini_response:
                    print(f"Warning: {gemini_response} for topic '{topic}'")
                    gemini_response = f"Could not generate content for '{topic}'. {gemini_response}"
            except Exception as e:
                print(f"Failed to get response from Gemini for topic '{topic}': {e}")
                gemini_response = f"Failed to get response for '{topic}': {e}"

            lines = gemini_response.strip().split('\n', 1)
            title = lines[0].strip() if lines else f"Untitled - {topic}"
            body_text = lines[1].strip() if len(lines) > 1 else "No body text generated."

            body_text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', body_text)

            story.append(Paragraph(title, title_style))
            story.append(Paragraph(body_text, body_style))

            if i < len(topics) - 1:
                story.append(PageBreak())
            
            time.sleep(0.5)

        try:
            doc.build(story)
            return f"Successfully created multi-page PDF: {filename}"
        except Exception as e:
            return f"Error building multi-page PDF: {e}"