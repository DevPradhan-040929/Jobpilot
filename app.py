import streamlit as st
from groq import Groq
import fitz
from fpdf import FPDF
import os
from dotenv import load_dotenv
import subprocess
import tempfile
import cv2
import mediapipe as mp

# ------------------------
# Load API Key
# ------------------------
load_dotenv()
GROQ_API_KEY = os.getenv("your_api_key")

# Groq client
client = Groq(api_key="your_api_key")
def groq_generate(prompt, max_tokens=500):
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a sharp technical recruiter."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=max_tokens,
            temperature=0.7,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"⚠️ Groq API Error: {str(e)}"


# ------------------------
# PDF Extractor
# ------------------------
def extract_text_from_pdf(file):
    text = ""
    with fitz.open(stream=file.read(), filetype="pdf") as doc:
        for page in doc:
            text += page.get_text("text")
    return text.strip()


# ------------------------
# Code Runner (Python, C++, Java)
# ------------------------
def run_code(lang, code, test_input):
    with tempfile.TemporaryDirectory() as tmpdir:
        try:
            if lang == "Python":
                file_path = os.path.join(tmpdir, "solution.py")
                with open(file_path, "w") as f:
                    f.write(code)
                result = subprocess.run(
                    ["python", file_path],
                    input=test_input.encode(),
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                return result.stdout.strip() if result.returncode == 0 else result.stderr.strip()

            elif lang == "C++":
                file_path = os.path.join(tmpdir, "solution.cpp")
                with open(file_path, "w") as f:
                    f.write(code)
                exe_path = os.path.join(tmpdir, "a.out")
                compile_res = subprocess.run(["g++", file_path, "-o", exe_path], capture_output=True, text=True)
                if compile_res.returncode != 0:
                    return compile_res.stderr
                result = subprocess.run(
                    [exe_path],
                    input=test_input.encode(),
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                return result.stdout.strip()

            elif lang == "Java":
                file_path = os.path.join(tmpdir, "Solution.java")
                with open(file_path, "w") as f:
                    f.write(code)
                compile_res = subprocess.run(["javac", file_path], capture_output=True, text=True)
                if compile_res.returncode != 0:
                    return compile_res.stderr
                result = subprocess.run(
                    ["java", "-cp", tmpdir, "Solution"],
                    input=test_input.encode(),
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                return result.stdout.strip()
        except subprocess.TimeoutExpired:
            return "⏳ Execution timed out"
        except Exception as e:
            return f"⚠️ Runtime Error: {str(e)}"


# ------------------------
# Camera Proctoring
# ------------------------
mp_face = mp.solutions.face_mesh
mp_drawing = mp.solutions.drawing_utils

def start_camera():
    cap = cv2.VideoCapture(0)
    abnormal_detected = False

    with mp_face.FaceMesh(
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
    ) as face_mesh:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = face_mesh.process(rgb_frame)

            if results.multi_face_landmarks:
                for face_landmarks in results.multi_face_landmarks:
                    left_eye = face_landmarks.landmark[33]
                    right_eye = face_landmarks.landmark[263]

                    if abs(left_eye.x - right_eye.x) > 0.15:  # too much head turn
                        abnormal_detected = True

                    mp_drawing.draw_landmarks(frame, face_landmarks, mp_face.FACEMESH_CONTOURS)

            cv2.imshow("Candidate Monitoring", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

            if abnormal_detected:
                st.error("🚨 Abnormal activity detected! Interview terminated ❌")
                cap.release()
                cv2.destroyAllWindows()
                st.stop()

        cap.release()
        cv2.destroyAllWindows()


# ------------------------
# Streamlit Config
# ------------------------
st.set_page_config(page_title="GenAI Recruiter (Groq)", page_icon="🤖", layout="wide")

if "conversation" not in st.session_state:
    st.session_state.conversation = []
if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""
if "jd_text" not in st.session_state:
    st.session_state.jd_text = ""
if "scores" not in st.session_state:
    st.session_state.scores = {"technical": [], "aptitude": [], "coding": []}
if "interview_started" not in st.session_state:
    st.session_state.interview_started = False
if "interview_ended" not in st.session_state:
    st.session_state.interview_ended = False
if "section" not in st.session_state:
    st.session_state.section = "technical"
if "q_count" not in st.session_state:
    st.session_state.q_count = 0
if "submitted_code" not in st.session_state:
    st.session_state.submitted_code = []

SECTION_LIMITS = {"technical": 5, "aptitude": 5, "coding": 5}

def next_section(current):
    if current == "technical":
        return "aptitude"
    elif current == "aptitude":
        return "coding"
    else:
        return None


# ------------------------
# Sidebar Upload
# ------------------------
st.sidebar.header("📂 Upload Files")
resume_file = st.sidebar.file_uploader("Upload Resume (PDF)", type=["pdf"])
jd_file = st.sidebar.file_uploader("Upload Job Description (PDF)", type=["pdf"])

if resume_file:
    st.session_state.resume_text = extract_text_from_pdf(resume_file)
if jd_file:
    st.session_state.jd_text = extract_text_from_pdf(jd_file)


# ------------------------
# Start Interview
# ------------------------
st.title("🤖 Groq Recruiter Simulator")
st.write("Upload your Resume & Job Description, then experience a proctored AI interview.")

if resume_file and jd_file and not st.session_state.interview_started:
    if st.button("🚀 Start AI Interview", use_container_width=True):
        st.session_state.interview_started = True
        st.session_state.section = "technical"
        st.session_state.q_count = 0
        st.session_state.conversation = []
        st.session_state.scores = {"technical": [], "aptitude": [], "coding": []}
        st.session_state.submitted_code = []

        # Start camera proctoring in background
        start_camera()

        prompt = f"""
        You are an expert recruiter.
        Candidate Resume:
        {st.session_state.resume_text}
        Job Description:
        {st.session_state.jd_text}

        Task:
        - Ask the first **Technical Question**.
        - Start easy, then increase difficulty.
        """
        response = groq_generate(prompt)
        st.session_state.conversation.append({"role": "recruiter", "content": response})
        st.session_state.q_count = 1


# ------------------------
# Coding Challenges with Skip
# ------------------------
if st.session_state.interview_started and not st.session_state.interview_ended:
    st.subheader("💬 Interview Conversation")

    for chat in st.session_state.conversation:
        if chat["role"] == "recruiter":
            st.markdown(f"**🤖 Recruiter:** {chat['content']}")
        else:
            st.markdown(f"**🧑 Candidate:** {chat['content']}")

    if st.session_state.section == "coding":
        st.subheader("💻 Coding Challenge")

        lang = st.selectbox("Select Language", ["Python", "C++", "Java"], key="lang_select")
        code_input = st.text_area("Write your solution:", height=300, key="code_input")

        # Hard test cases
        public_cases = [
            {"input": "5\n", "expected": "120"},
            {"input": "3\n", "expected": "6"}
        ]
        hidden_cases = [
            {"input": "10\n", "expected": "3628800"},
            {"input": "0\n", "expected": "1"}
        ]

        col1, col2 = st.columns([1, 1])
        with col1:
            run_code_btn = st.button("▶️ Run Code")
        with col2:
            skip_btn = st.button("⏭ Skip Question")

        if skip_btn:
            st.session_state.conversation.append({"role": "candidate", "content": "Skipped the coding question."})
            st.session_state.q_count += 1
            if st.session_state.q_count > SECTION_LIMITS["coding"]:
                st.session_state.interview_ended = True
            st.rerun()

        if run_code_btn and code_input.strip():
            all_passed = True
            results = []

            for i, case in enumerate(public_cases + hidden_cases, 1):
                output = run_code(lang, code_input, case["input"])
                if output.strip() == case["expected"]:
                    results.append(f"Test {i}: Passed")
                else:
                    results.append(f"Test {i}: Failed")
                    all_passed = False

            score = 10 if all_passed else 5 if "Passed" in results else 2
            st.session_state.scores["coding"].append(score)
            st.session_state.submitted_code.append({"lang": lang, "code": code_input, "results": results})

            st.session_state.conversation.append({"role": "candidate", "content": f"Submitted {lang} code."})
            st.session_state.conversation.append({"role": "recruiter", "content": f"Score: {score}/10\nCoding Test Completed."})

            st.session_state.q_count += 1
            if st.session_state.q_count > SECTION_LIMITS["coding"]:
                st.session_state.interview_ended = True

            st.rerun()


# ------------------------
# Final Report
# ------------------------
if st.session_state.interview_ended:
    st.subheader("✅ Interview Complete")

    scores = st.session_state.scores
    all_scores = scores["technical"] + scores["aptitude"] + scores["coding"]

    if all_scores:
        avg_score = sum(all_scores) / len(all_scores)

        if avg_score >= 8:
            rec = "✅ Strong Hire"
        elif avg_score >= 6:
            rec = "👍 Consider"
        else:
            rec = "❌ Reject"

        st.metric("Average Score", f"{avg_score:.1f}/10")
        st.write(f"### Final Recommendation: {rec}")

    if st.button("📥 Download Full Report"):
        pdf = FPDF()
        pdf.add_page()

        # ✅ Use Unicode font
        pdf.add_font("DejaVu", "", "DejaVuSans.ttf", uni=True)
        pdf.set_font("DejaVu", size=12)

        pdf.multi_cell(0, 10, "GenAI Interview Report\n")
        for chat in st.session_state.conversation:
            role = "Recruiter" if chat["role"] == "recruiter" else "Candidate"
            pdf.multi_cell(0, 10, f"{role}: {chat['content']}")
            pdf.ln(2)

        pdf.output("interview_report.pdf", "F")
        with open("interview_report.pdf", "rb") as f:
            st.download_button("⬇️ Download PDF", f, file_name="interview_report.pdf")
