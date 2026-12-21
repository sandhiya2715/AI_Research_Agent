
import os
import logging
from datetime import datetime
from dotenv import load_dotenv
from tavily import TavilyClient
from google import genai
import streamlit as st

# =====================================
# 1. CONFIGURATION
# =====================================

load_dotenv()

def get_api_key(key):
    try:
        return st.secrets[key]
    except Exception:
        return os.getenv(key)


TAVILY_API_KEY = get_api_key("TAVILY_API_KEY")
GEMINI_API_KEY = get_api_key("GEMINI_API_KEY")

MODEL_NAME = "gemini-3.5-flash-lite"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# =====================================
# 2. API INITIALIZATION
# =====================================

def initialize_clients():

    if not TAVILY_API_KEY:
        raise ValueError("Tavily API key missing in .env")

    if not GEMINI_API_KEY:
        raise ValueError("Gemini API key missing in .env")

    tavily = TavilyClient(
        api_key=TAVILY_API_KEY
    )

    gemini = genai.Client(
        api_key=GEMINI_API_KEY
    )

    return tavily, gemini


# =====================================
# 3. WEB RESEARCH ENGINE
# =====================================

def search_research_topic(topic, max_results=7):

    if not topic or not topic.strip():
        raise ValueError("Research topic cannot be empty")

    tavily, _ = initialize_clients()

    logger.info("Searching research topic: %s", topic)

    response = tavily.search(
        query=topic,
        search_depth="advanced",
        max_results=max_results
    )

    results = response.get("results", [])

    if not results:
        raise ValueError("No research results found")

    return results


# =====================================
# 4. SOURCE PROCESSING
# =====================================

def process_search_results(results):

    research_data = []
    sources = []

    for index, item in enumerate(results, start=1):

        title = item.get("title", "Untitled")
        content = item.get("content", "")
        url = item.get("url", "")

        if not content.strip():
            continue

        research_data.append(
            f"""
            Source {index}
            Title: {title}
            Information: {content}
            URL: {url}
            """
        )

        if url:
            sources.append({
                "title": title,
                "url": url
            })

    return "\n".join(research_data), sources


# =====================================
# 5. ADVANCED PROMPT ENGINEERING
# =====================================

def create_research_prompt(
    topic,
    research_data,
    report_type="Detailed Research Report",
    word_count=1000,
    instructions=""
):

    prompt = f"""
    ROLE:
    You are a professional academic research assistant.

    RESEARCH TOPIC:
    {topic}

    REPORT TYPE:
    {report_type}

    TARGET LENGTH:
    Approximately {word_count} words.

    USER INSTRUCTIONS:
    {instructions}

    WEB RESEARCH DATA:
    {research_data}

    TASK:
    Analyze the provided research information and
    generate a detailed, structured research report.

    REPORT STRUCTURE:

    1. Title
    2. Abstract
    3. Introduction
    4. Research Objectives
    5. Research Methodology
    6. Background Study
    7. Key Research Findings
    8. Advantages
    9. Challenges and Disadvantages
    10. Future Scope
    11. Conclusion
    12. References

    QUALITY REQUIREMENTS:

    - Use clear professional English.
    - Use meaningful headings.
    - Explain important findings.
    - Avoid repeated information.
    - Do not invent statistics or facts.
    - Do not invent references.
    - Use only supplied source URLs.
    - Mention limitations in available information.
    - Separate facts from interpretations.

    OUTPUT:
    Generate a complete research report.
    """

    return prompt


# =====================================
# 6. GEMINI AI REPORT GENERATOR
# =====================================

def generate_ai_report(prompt):

    _, gemini = initialize_clients()

    logger.info("Generating report using Gemini AI")

    response = gemini.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response")

    return response.text


# =====================================
# 7. MAIN RESEARCH AGENT
# =====================================

def generate_research_report(
    topic,
    report_type="Detailed Research Report",
    word_count=1000,
    instructions=""
):

    start_time = datetime.now()

    try:

        # Step 1: Internet research
        results = search_research_topic(topic)

        # Step 2: Process research information
        research_data, sources = process_search_results(
            results
        )

        if not research_data:
            raise ValueError("Research content is empty")

        # Step 3: Create AI prompt
        prompt = create_research_prompt(
            topic,
            research_data,
            report_type,
            word_count,
            instructions
        )

        # Step 4: Generate report
        report = generate_ai_report(prompt)

        # Step 5: Calculate execution time
        end_time = datetime.now()

        execution_time = (
            end_time - start_time
        ).total_seconds()

        logger.info("Research report generated successfully")

        return {
            "success": True,
            "topic": topic,
            "report": report,
            "sources": sources,
            "total_sources": len(sources),
            "execution_time": round(execution_time, 2)
        }

    except Exception as error:

        logger.exception("Research generation failed")

        return {
            "success": False,
            "error": str(error)
        }


# =====================================
# 8. BACKEND STATUS
# =====================================

def check_backend_status():

    return {
        "tavily_configured": bool(TAVILY_API_KEY),
        "gemini_configured": bool(GEMINI_API_KEY),
        "model": MODEL_NAME,
        "status": "Backend Ready"
    }


print("AI RESEARCH AGENT BACKEND LOADED")



from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch
from io import BytesIO

def create_pdf_report(report_text):
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()
    story = []

    for line in report_text.split("\n"):
        if line.strip():
            story.append(Paragraph(line, styles["Normal"]))
            story.append(Spacer(1, 0.15 * inch))

    doc.build(story)

    buffer.seek(0)
    return buffer.getvalue()

from pypdf import PdfReader

def read_pdf_file(uploaded_file):

    pdf_reader = PdfReader(uploaded_file)

    pdf_text = ""

    for page in pdf_reader.pages:
        text = page.extract_text()

        if text:
            pdf_text += text + "\n"

    return pdf_text
