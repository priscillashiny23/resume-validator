import streamlit as st
import PyPDF2
import io
import os
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(page_title="Resume Analyzer", page_icon="📃", layout="centered")

# Open wrapper for card
st.markdown('<div class="main-card">', unsafe_allow_html=True)

st.title("Resume Validator & Career Fit Analyzer")
st.markdown("""
Validate your resume against industry standards and discover perfect career matches with our AI-powered analysis tool.
""")
st.markdown("### Upload your resume and get AI-powered feedback tailored to your needs!")

# Environment Variables for OpenAI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# File upload section
uploaded_file = st.file_uploader("📂 Upload your resume (PDF or TXT)", type=["pdf", "txt"])

# Text input for job role
job_role = st.text_input("🎯 Enter the job role that you are targeting (optional).")

# Center the button by placing it in the middle column
col_left, col_center, col_right = st.columns([1, 2, 1])
with col_center:
    analyze = st.button("Start Analysis", key="analyze_btn")

# Function to extract text from PDF
def extract_text_from_pdf(uploaded_file):
    pdf_reader = PyPDF2.PdfReader(uploaded_file)
    text = ""
    for page in pdf_reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted + "\n"
    return text

# Function to handle file type
def extract_text_from_file(uploaded_file):
    if uploaded_file.type == "application/pdf":
        return extract_text_from_pdf(io.BytesIO(uploaded_file.read()))
    return uploaded_file.read().decode("utf-8")

if analyze and uploaded_file:
    try:
        file_content = extract_text_from_file(uploaded_file)

        if not file_content.strip():
            st.error("File does not have any content...")
            st.stop()

        prompt = f"""Please analyze this resume and provide constructive feedback.
Focus on the following aspects:
1. Content clarity and impact
2. Skills presentation
3. Experience description
4. Specific improvements for {job_role if job_role else 'general job applications'}

Resume content:
{file_content}

Please provide your analysis in a clear, structured format with specific recommendations."""

        # Initialize OpenAI client
        client = OpenAI(api_key=OPENAI_API_KEY)

        # Generate AI response
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert resume reviewer with years of experience in HR and recruitment"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1000
        )

        # Display results
        st.subheader("Resume Analysis Results")
        try:
            content = response.choices[0].message.content
        except Exception:
            content = response['choices'][0]['message']['content']
        st.markdown(content)

    except Exception as e:
        st.error(f"An error occurred: {str(e)}")

# Close wrapper for card
st.markdown('</div>', unsafe_allow_html=True)

# Custom CSS for styling
st.markdown("""
    <style>
        /* Background */
        [data-testid="stAppViewContainer"] {
            background: linear-gradient(to bottom right, #E3F2FD, #BBDEFB) !important;
        }

        /* Central card */
        .main-card {
            background: white !important;
            padding: 40px !important;
            border-radius: 20px !important;
            box-shadow: 0 8px 25px rgba(0,0,0,0.15) !important;
            max-width: 900px !important;
            margin: 40px auto !important;
            color: black !important;
        }

        /* Headings */
        h1 { color: #0D47A1 !important; text-align: center !important; font-family: "Segoe UI", sans-serif !important; }
        h3 { color: #1976D2 !important; font-family: "Segoe UI", sans-serif !important; }

        /* Paragraph text (like description under title) */
        p {
            color: black !important;
            font-family: "Segoe UI", sans-serif !important;
            font-size: 16px !important;
        }

        /* File uploader drag & drop area */
        [data-testid="stFileUploader"] section.stFileUploaderDropzone {
            background-color: white !important;
            border: 2px dashed black !important;
            border-radius: 15px !important;
            padding: 20px !important;
            color: black !important;
        }

        /* Keep white background when dragging a file */
        [data-testid="stFileUploader"] section.stFileUploaderDropzone:hover {
            background-color: white !important;
            border-color: #1976D2 !important;
        }

        /* Force input boxes to white background, black text */
        input[type="text"], textarea, .stTextInput input, .stTextArea textarea {
            background-color: white !important;
            color: black !important;
            border: 2px solid black !important;
            border-radius: 10px !important;
            padding: 8px !important;
        }

        /* Force label text (like job role label) to black */
        label, .stTextInput label, .stTextArea label {
            color: black !important;
            font-weight: 500 !important;
        }

        /* Buttons */
        div.stButton > button {
            font-size: 18px !important;
            border-radius: 30px !important;
            padding: 10px 24px !important;
            transition: 0.2s !important;
            background-color: #1976D2 !important;
            color: white !important;
            border: none !important;
            width: 240px !important;
        }
        div.stButton > button:hover {
            filter: brightness(90%) !important;
        }

        /* Center button container */
        .stButton { display: flex !important; justify-content: center !important; }

        /* Hide empty sidebar (white box on top) */
        [data-testid="stSidebar"] {
            display: none !important;
        }
    </style>
""", unsafe_allow_html=True)
