"""Helper script to generate sample PDFs for demonstration."""
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import os

SAMPLES = [
    {
        "filename": "invoice_2024_001.pdf",
        "content": """
        INVOICE #2024-001
        Date: January 15, 2024
        Bill To: ABC Corporation
        
        This invoice is for software development services rendered during Q4 2023.
        Services include web application development, API integration, and database design.
        
        Item 1: Backend Development - $5,000
        Item 2: Frontend UI Design - $3,000
        Item 3: API Integration - $2,000
        
        Subtotal: $10,000
        Tax (10%): $1,000
        Total Amount Due: $11,000
        
        Payment Terms: Net 30 days
        Bank Account: 1234567890
        Please make payment by February 15, 2024.
        """,
    },
    {
        "filename": "patient_report_john_doe.pdf",
        "content": """
        MEDICAL REPORT
        Patient Name: John Doe
        Date of Birth: 1985-03-22
        Doctor: Dr. Sarah Johnson
        Hospital: City General Hospital
        
        Chief Complaint: Patient presents with persistent cough, fever, and shortness of breath.
        
        Diagnosis: Community-acquired pneumonia
        
        Prescription:
        - Amoxicillin 500mg - twice daily for 7 days
        - Ibuprofen 400mg - as needed for fever
        - Rest and increased fluid intake recommended
        
        Follow-up appointment scheduled in 10 days.
        Blood pressure: 120/80 mmHg
        Heart rate: 88 bpm
        """,
    },
    {
        "filename": "legal_contract_services.pdf",
        "content": """
        SERVICE AGREEMENT CONTRACT
        
        This Agreement is entered into as of January 1, 2024, between XYZ Ltd ("Client") 
        and Tech Solutions Inc ("Service Provider").
        
        WHEREAS, the Client desires to engage the Service Provider to provide certain 
        technology services, and the Service Provider desires to provide such services.
        
        1. SERVICES: Service Provider shall develop and maintain software systems.
        2. TERM: This Agreement shall commence on January 1, 2024.
        3. PAYMENT: Client shall pay $10,000 per month.
        4. CONFIDENTIALITY: Both parties agree to maintain confidentiality.
        5. TERMINATION: Either party may terminate with 30 days written notice.
        
        This contract is governed by the laws of the State of California.
        Signed and agreed by authorized representatives of both parties.
        """,
    },
    {
        "filename": "resume_jane_smith.pdf",
        "content": """
        CURRICULUM VITAE
        
        Jane Smith
        Email: jane.smith@email.com | Phone: +1-555-0100
        LinkedIn: linkedin.com/in/janesmith
        
        PROFESSIONAL SUMMARY
        Experienced software engineer with 7+ years in full-stack development.
        
        WORK EXPERIENCE
        Senior Software Engineer - Google Inc. (2020 - Present)
        - Led development of microservices architecture
        - Managed team of 5 developers
        - Reduced system latency by 40%
        
        Software Developer - Startup XYZ (2017 - 2020)
        - Built REST APIs using Python and Django
        
        EDUCATION
        Bachelor of Science in Computer Science
        Stanford University, 2017
        
        SKILLS: Python, Java, JavaScript, React, Node.js, AWS, Docker, Kubernetes
        CERTIFICATIONS: AWS Certified Solutions Architect, Google Cloud Professional
        """,
    },
    {
        "filename": "financial_report_q4_2023.pdf",
        "content": """
        FINANCIAL REPORT - Q4 2023
        Company: Acme Corporation
        
        EXECUTIVE SUMMARY
        Q4 2023 showed strong performance with revenue growth of 15% year-over-year.
        
        INCOME STATEMENT
        Total Revenue: $5,200,000
        Cost of Goods Sold: $2,100,000
        Gross Profit: $3,100,000
        Operating Expenses: $1,500,000
        EBITDA: $1,600,000
        Net Income: $1,200,000
        
        BALANCE SHEET HIGHLIGHTS
        Total Assets: $25,000,000
        Total Liabilities: $10,000,000
        Shareholders Equity: $15,000,000
        
        Cash and Cash Equivalents: $3,500,000
        Accounts Receivable: $2,200,000
        
        Earnings Per Share (EPS): $2.40
        Return on Equity (ROE): 8%
        """,
    },
    {
        "filename": "research_paper_ai.pdf",
        "content": """
        RESEARCH PAPER
        Title: Advances in Deep Learning for Natural Language Processing
        Authors: Dr. Alan Turing, Dr. Grace Hopper
        Journal: International Journal of Artificial Intelligence, 2024
        
        ABSTRACT
        This paper presents novel approaches to transformer-based architectures 
        for improved text classification and generation tasks.
        
        1. INTRODUCTION
        Natural Language Processing (NLP) has witnessed remarkable progress with 
        the advent of large language models and attention mechanisms.
        
        2. METHODOLOGY
        We propose a modified BERT architecture with additional cross-attention layers.
        Experiments were conducted on benchmark datasets including GLUE and SuperGLUE.
        
        3. RESULTS
        Our model achieves state-of-the-art performance with F1 score of 0.94.
        
        4. CONCLUSION
        The proposed approach demonstrates significant improvements over baseline models.
        
        REFERENCES
        [1] Vaswani et al., "Attention is All You Need", NeurIPS 2017
        [2] Devlin et al., "BERT", NAACL 2019
        """,
    },
]


def create_sample_pdfs(output_dir):
    styles = getSampleStyleSheet()
    os.makedirs(output_dir, exist_ok=True)
    for sample in SAMPLES:
        path = os.path.join(output_dir, sample["filename"])
        doc = SimpleDocTemplate(path, pagesize=letter)
        story = []
        for line in sample["content"].strip().split("\n"):
            line = line.strip()
            if line:
                story.append(Paragraph(line, styles["Normal"]))
                story.append(Spacer(1, 4))
        doc.build(story)
        print(f"  Created: {sample['filename']}")


if __name__ == "__main__":
    create_sample_pdfs("input_pdfs")
    print("All sample PDFs created successfully.")
