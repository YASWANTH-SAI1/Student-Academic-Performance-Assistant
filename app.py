import streamlit as st
import pandas as pd
import os
import re
from dotenv import load_dotenv
from google import genai
from io import BytesIO
from pathlib import Path

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from xml.sax.saxutils import escape


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="StudentAI | Academic Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# 2. PROFESSIONAL UI THEME
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #F5F7FC;
    color: #1E293B;
    font-family: 'Segoe UI', sans-serif;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid #E5E7EB;
}

[data-testid="stSidebar"] h1 {
    color: #4338CA;
    font-size: 27px;
    font-weight: 800;
}

[data-testid="stSidebar"] p {
    color: #64748B;
}

/* Headings */

h1 {
    color: #172554 !important;
    font-weight: 750 !important;
    letter-spacing: -0.7px;
}

h2, h3 {
    color: #1E293B !important;
    font-weight: 700 !important;
}

/* Welcome Banner */

.hero-banner {
    background: linear-gradient(
        120deg,
        #312E81,
        #4F46E5,
        #6366F1
    );
    padding: 32px;
    border-radius: 18px;
    margin-bottom: 25px;
    box-shadow: 0 8px 24px rgba(79,70,229,0.15);
}

.hero-banner h2 {
    color: white !important;
    font-size: 29px;
    margin-bottom: 10px;
}

.hero-banner p {
    color: #E0E7FF !important;
    font-size: 15px;
    margin-bottom: 0;
}

/* Page Banner */

.page-banner {
    background: white;
    padding: 22px 25px;
    border-radius: 14px;
    border: 1px solid #E2E8F0;
    margin-bottom: 22px;
}

.page-banner p {
    color: #64748B;
    margin-bottom: 0;
}

/* Metric Cards */

[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E2E8F0;
    padding: 20px;
    border-radius: 14px;
    box-shadow: 0 3px 10px rgba(15,23,42,0.04);
    transition: 0.2s;
}

[data-testid="stMetric"]:hover {
    border-color: #A5B4FC;
    box-shadow: 0 5px 15px rgba(79,70,229,0.08);
}

[data-testid="stMetricLabel"] {
    color: #64748B !important;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #3730A3 !important;
    font-weight: 750;
}

/* Section Heading */

.section-heading {
    color: #1E293B;
    font-size: 21px;
    font-weight: 750;
    margin-top: 15px;
    margin-bottom: 18px;
}

/* Insight Cards */

.insight-card {
    background: white;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
    padding: 20px;
    min-height: 115px;
}

.insight-card h4 {
    color: #64748B;
    font-size: 14px;
    margin-bottom: 12px;
}

.insight-card p {
    color: #3730A3;
    font-size: 25px;
    font-weight: 750;
    margin: 0;
}

/* Buttons */

.stButton > button {
    background: #4F46E5;
    color: white;
    border: none;
    border-radius: 9px;
    padding: 10px 18px;
    font-weight: 650;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #3730A3;
    color: white;
    border: none;
}

/* Download Button */

.stDownloadButton > button {
    background: #4F46E5;
    color: white;
    border-radius: 9px;
    border: none;
    font-weight: 650;
}

.stDownloadButton > button:hover {
    background: #3730A3;
    color: white;
}

/* Inputs */

.stSelectbox > div > div,
.stTextInput input {
    border-radius: 9px;
    background: white;
}

/* Tables */

[data-testid="stDataFrame"] {
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    overflow: hidden;
}

/* Alerts */

[data-testid="stAlert"] {
    border-radius: 10px;
}

/* Divider */

hr {
    border-color: #E2E8F0;
}

/* Footer */

.footer {
    text-align: center;
    color: #94A3B8;
    font-size: 13px;
    padding: 20px;
}

/* Hide Branding */

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. GEMINI API CONFIGURATION
# ==========================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

GEMINI_MODEL = "gemini-3.5-flash"

client = None

if api_key:
    client = genai.Client(api_key=api_key)



# ==========================================
# 4. AI RESPONSE CACHING
# ==========================================

@st.cache_data(ttl=86400, show_spinner=False)
def generate_ai_response(prompt):

    # Check Gemini API connection
    if client is None:
        raise ValueError(
            "Gemini API key is missing. Please check your .env file."
        )

    try:

        # Generate AI response
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        # Check whether AI generated a response
        if not response or not response.text:
            raise ValueError(
                "Gemini returned an empty response. Please try again."
            )

        return response.text.strip()

    except Exception as e:

        # Raise a clear error message
        raise RuntimeError(
            f"Gemini AI Error: {str(e)}"
        ) from e


# ==========================================
# 5. COMMON HELPER FUNCTIONS
# ==========================================

def page_header(title, description):

    st.markdown(
        f"""
        <div class="page-banner">
            <h2>{title}</h2>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def section_title(title):

    st.markdown(
        f'<div class="section-heading">{title}</div>',
        unsafe_allow_html=True
    )


def student_profile(student):

    st.markdown(
        f"""
        <div class="insight-card">
            <h4>🎓 {escape(str(student['Student_Name']))}</h4>
            <p>{student['Marks']} Marks</p>
            <br>
            <span style="color:#64748B;font-size:13px;">
                ID: {escape(str(student['Student_ID']))}
                &nbsp; | &nbsp;
                Attendance: {student['Attendance']}%
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )


# ==========================================
# 6. LOAD EXCEL DATA
# ==========================================

file_path = Path(__file__).resolve().parent / "Student_Performance_Dashboard.xlsx"

try:

    df = pd.read_excel(
        file_path,
        sheet_name="Student_Data"
    )

except Exception as e:

    st.error("Unable to read Excel file.")

    st.caption(str(e))

    st.stop()


# Validate columns

required_columns = [
    "Student_ID",
    "Student_Name",
    "Subject",
    "Marks",
    "Attendance",
    "Result",
    "Attendance Status"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:

    st.error(
        f"Missing Excel columns: {', '.join(missing_columns)}"
    )

    st.stop()


# Clean data

# Clean and Validate Data

# Convert Marks and Attendance into numeric values

df["Marks"] = pd.to_numeric(
    df["Marks"],
    errors="coerce"
)

df["Attendance"] = pd.to_numeric(
    df["Attendance"],
    errors="coerce"
)

# Clean text columns
df["Student_ID"] = df["Student_ID"].astype("string").str.strip()
df["Student_Name"] = df["Student_Name"].astype("string").str.strip()

# Remove empty student details
df = df.replace({
    "Student_ID": {"": pd.NA},
    "Student_Name": {"": pd.NA}
})

# Remove records with missing essential values
df = df.dropna(
    subset=[
        "Student_ID",
        "Student_Name",
        "Marks",
        "Attendance"
    ]
)

# Validate Marks and Attendance
valid_records = (
    df["Marks"].between(0, 100)
    & df["Attendance"].between(0, 100)
)

invalid_count = len(df) - valid_records.sum()

if invalid_count > 0:
    st.warning(
        f"{invalid_count} invalid student record(s) were excluded."
    )

df = df[valid_records].copy()

# Clean remaining text columns
for column in ["Subject", "Result", "Attendance Status"]:
    df[column] = (
        df[column]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
    )
    df["Result"] = df["Result"].str.title()

# Reset DataFrame index
df = df.reset_index(drop=True)

# Check whether valid records exist
if df.empty:
    st.error("No valid student records found in the Excel file.")
    st.stop()

# ==========================================
# 7. SIDEBAR NAVIGATION
# ==========================================

with st.sidebar:

    st.title("🎓 StudentAI")

    st.caption("Academic Performance Assistant")

    st.divider()

    st.subheader("Navigation")

    page = st.radio(
        "Go to",
        [
            "Overview",
            "Student Data",
            "Analytics",
            "Individual Analysis",
            "Student Comparison",
            "PDF Reports"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown(
        """
        <div style="
            background:#EEF2FF;
            padding:15px;
            border-radius:10px;
        ">
            <p style="color:#3730A3;font-weight:700;">
                🤖 AI Assistant
            </p>
            <p style="font-size:12px;">
                Analyze academic performance
                and explore student insights.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    st.caption("StudentAI | Version 2.0")


# ==========================================
# 8. OVERVIEW PAGE
# ==========================================

if page == "Overview":

    total_students = len(df)

    average_marks = df["Marks"].mean()

    average_attendance = df["Attendance"].mean()

    known_results = df["Result"].astype(str).str.strip().str.lower()

    known_results = known_results[known_results.isin(["pass", "fail"])]

    if len(known_results) > 0:

        pass_percentage = (

        (known_results == "pass").sum() / len(known_results)
    ) * 100
    else:
        pass_percentage = 0
    
    highest_marks = df["Marks"].max()

    lowest_marks = df["Marks"].min()

    # Welcome Banner

    st.markdown(
        """
        <div class="hero-banner">
            <h2>🎓 Welcome to StudentAI</h2>
            <p>
                Your intelligent academic performance assistant.
                Monitor student progress, explore analytics and
                generate AI-powered academic insights.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # KPI Cards

    section_title("📊 Class Performance Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "👨‍🎓 Total Students",
            total_students
        )

    with col2:

        st.metric(
            "📚 Average Marks",
            f"{average_marks:.2f}"
        )

    with col3:

        st.metric(
            "✅ Pass Percentage",
            f"{pass_percentage:.0f}%"
        )

    with col4:

        st.metric(
            "📅 Average Attendance",
            f"{average_attendance:.1f}%"
        )

    st.divider()

    # Charts

    section_title("📈 Academic Performance Analytics")

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:

        st.subheader("Student Marks")

        marks_chart = df.set_index(
            "Student_Name"
        )[["Marks"]]

        st.bar_chart(
            marks_chart,
            color="#6366F1"
        )

    with chart_col2:

        st.subheader("Student Attendance")

        attendance_chart = df.set_index(
            "Student_Name"
        )[["Attendance"]]

        st.bar_chart(
            attendance_chart,
            color="#0EA5E9"
        )

    st.divider()

    # Quick Insights

    section_title("💡 Quick Class Insights")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown(
            f"""
            <div class="insight-card">
                <h4>🏆 Highest Marks</h4>
                <p>{highest_marks:g}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:

        st.markdown(
            f"""
            <div class="insight-card">
                <h4>📉 Lowest Marks</h4>
                <p>{lowest_marks:g}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:

        st.markdown(
            f"""
            <div class="insight-card">
                <h4>📊 Average Marks</h4>
                <p>{average_marks:.2f}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()

    st.caption(
        "StudentAI | AI-Powered Academic Performance Assistant"
    )


# ==========================================
# 9. STUDENT DATA PAGE
# ==========================================

elif page == "Student Data":

    page_header(
        "📋 Student Data",
        "Explore, search and filter student academic records."
    )

    section_title("🔍 Student Filters")

    col1, col2, col3 = st.columns(3)

    with col1:

        search_name = st.text_input(
            "Search Student",
            placeholder="Enter student name or ID"
        )

    with col2:

        subjects = ["All"] + sorted(
            df["Subject"].dropna().astype(str).unique().tolist()
        )

        selected_subject = st.selectbox(
            "Filter by Subject",
            subjects
        )

    with col3:

        results = ["All"] + sorted(
            df["Result"].dropna().astype(str).unique().tolist()
        )

        selected_result = st.selectbox(
            "Filter by Result",
            results
        )

    filtered_df = df.copy()

    if search_name:

        filtered_df = filtered_df[
            filtered_df["Student_Name"].str.contains(
                search_name,
                case=False,
                na=False,
                regex=False
            )
            |
            filtered_df["Student_ID"].astype(str).str.contains(
                search_name,
                case=False,
                na=False,
                regex=False
            )
        ]

    if selected_subject != "All":

        filtered_df = filtered_df[
            filtered_df["Subject"] == selected_subject
        ]

    if selected_result != "All":

        filtered_df = filtered_df[
            filtered_df["Result"] == selected_result
        ]

    st.divider()

    # Records summary

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Total Records",
            len(filtered_df)
        )

    with col2:

        st.metric(
            "Average Marks",
            f"{filtered_df['Marks'].mean():.2f}"
            if not filtered_df.empty else "N/A"
        )

    section_title("📑 Student Records")

    if filtered_df.empty:

        st.warning("No students found for the selected filters.")

    else:

        st.dataframe(
            filtered_df,
            use_container_width=True,
            hide_index=True
        )

        csv_data = filtered_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "⬇️ Download Student Data (CSV)",
            data=csv_data,
            file_name="Student_Data.csv",
            mime="text/csv"
        )

    st.caption(
        f"Showing {len(filtered_df)} of {len(df)} records."
    )


# ==========================================
# 10. ANALYTICS PAGE
# ==========================================

elif page == "Analytics":

    page_header(
        "📈 Performance Analytics",
        "Understand academic performance through visual analytics."
    )

    # Performance Metrics

    section_title("📊 Performance Metrics")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Highest Marks",
            f"{df['Marks'].max():g}"
        )

    with col2:

        st.metric(
            "Lowest Marks",
            f"{df['Marks'].min():g}"
        )

    with col3:

        st.metric(
            "Average Marks",
            f"{df['Marks'].mean():.2f}"
        )

    with col4:

        st.metric(
            "Average Attendance",
            f"{df['Attendance'].mean():.1f}%"
        )

    st.divider()

    # Marks and Attendance

    section_title("📊 Student Performance Analysis")

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Marks Distribution")

        marks_chart = df.set_index(
            "Student_Name"
        )[["Marks"]]

        st.bar_chart(
            marks_chart,
            color="#6366F1"
        )

    with col2:

        st.subheader("Attendance Distribution")

        attendance_chart = df.set_index(
            "Student_Name"
        )[["Attendance"]]

        st.bar_chart(
            attendance_chart,
            color="#0EA5E9"
        )

    st.divider()

    # Subject Analysis

    section_title("📚 Subject-wise Performance")

    subject_analysis = (
        df.groupby("Subject")["Marks"]
        .mean()
        .reset_index()
    )

    subject_analysis.columns = [
        "Subject",
        "Average Marks"
    ]

    st.bar_chart(
        subject_analysis.set_index("Subject"),
        color="#8B5CF6"
    )

    st.divider()

    # Result Analysis

    section_title("🎯 Result Distribution")

    result_counts = (
        df["Result"]
        .value_counts()
        .reset_index()
    )

    result_counts.columns = [
        "Result",
        "Students"
    ]

    col1, col2 = st.columns(2)

    with col1:

        st.bar_chart(
            result_counts.set_index("Result"),
            color="#10B981"
        )

    with col2:

        st.dataframe(
            subject_analysis,
            use_container_width=True,
            hide_index=True
        )


# ==========================================
# 11. INDIVIDUAL STUDENT ANALYSIS
# ==========================================

elif page == "Individual Analysis":

    page_header(
        "👤 Individual Student Analysis",
        "Explore individual academic records and AI-generated insights."
    )

    student_indices = df.index.tolist()

    selected_index = st.selectbox(
        "Select a Student",
        student_indices,
        format_func=lambda i: (
            f"{df.loc[i, 'Student_Name']} "
            f"(ID: {df.loc[i, 'Student_ID']})"
        ),
        key="individual_student"
    )

    student = df.loc[selected_index]

    st.divider()

    section_title("🎓 Student Profile")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Student ID",
            str(student["Student_ID"])
        )

        st.metric(
            "Student Name",
            student["Student_Name"]
        )

    with col2:

        st.metric(
            "Subject",
            student["Subject"]
        )

        st.metric(
            "Marks",
            f"{student['Marks']:g}"
        )

    with col3:

        st.metric(
            "Attendance",
            f"{student['Attendance']:g}%"
        )

        st.metric(
            "Result",
            student["Result"]
        )

    st.info(
        f"Attendance Status: {student['Attendance Status']}"
    )

    st.divider()

    # AI Analysis

    section_title("🤖 AI Performance Summary")

    st.write(
        "Generate an AI-powered academic performance report "
        "with strengths and personalized improvement suggestions."
    )

    if st.button(
        "✨ Generate AI Performance Summary",
        use_container_width=True
    ):

        prompt = f"""
        Analyze the academic performance of this student.

        Student Name: {student['Student_Name']}
        Student ID: {student['Student_ID']}
        Subject: {student['Subject']}
        Marks: {student['Marks']}
        Attendance: {student['Attendance']}%
        Result: {student['Result']}
        Attendance Status: {student['Attendance Status']}

        Give the analysis using these headings:

        1. Overall Performance
        2. Strengths
        3. Areas for Improvement
        4. Personalized Suggestions

        Use simple English.
        Give practical suggestions.
        Do not invent student information.
        """

        try:

            with st.spinner(
                "🤖 AI is analyzing student performance..."
            ):

                ai_summary = generate_ai_response(prompt)

            st.session_state["individual_ai_summary"] = ai_summary

            st.session_state["summary_student"] = selected_index

        except Exception as e:

            st.error(
                "Unable to generate AI summary."
            )

            st.caption("Please try again after some time.")

    # Display AI Summary

    if (
        st.session_state.get("summary_student") == selected_index
        and "individual_ai_summary" in st.session_state
    ):

        st.success("AI Performance Analysis Generated Successfully!")

        st.markdown(
            st.session_state["individual_ai_summary"]
        )


# ==========================================
# 12. STUDENT COMPARISON PAGE
# ==========================================

elif page == "Student Comparison":

    page_header(
        "⚖️ Student Performance Comparison",
        "Compare academic performance and explore AI-generated insights."
    )

    student_indices = df.index.tolist()

    col1, col2 = st.columns(2)

    with col1:

        student1_index = st.selectbox(
            "Select First Student",
            student_indices,
            format_func=lambda i: (
                f"{df.loc[i, 'Student_Name']} "
                f"(ID: {df.loc[i, 'Student_ID']})"
            ),
            key="student1"
        )

    with col2:

        student2_index = st.selectbox(
            "Select Second Student",
            student_indices,
            index=1 if len(df) > 1 else 0,
            format_func=lambda i: (
                f"{df.loc[i, 'Student_Name']} "
                f"(ID: {df.loc[i, 'Student_ID']})"
            ),
            key="student2"
        )

    st.divider()

    if student1_index == student2_index:

        st.warning(
            "Please select two different students to compare."
        )

    else:

        student1 = df.loc[student1_index]

        student2 = df.loc[student2_index]

        # Student Profile Cards

        section_title("🎓 Student Profiles")

        col1, col2 = st.columns(2)

        with col1:

            student_profile(student1)

        with col2:

            student_profile(student2)

        st.divider()

        # Action Buttons

        col1, col2 = st.columns(2)

        with col1:

            compare_clicked = st.button(
                "📊 Compare Students",
                use_container_width=True
            )

        with col2:

            analyze_clicked = st.button(
                "🤖 AI Analyze Students",
                use_container_width=True
            )

        if compare_clicked or analyze_clicked:

            if compare_clicked:

                st.session_state["comparison_table_students"] = (
                    student1_index,
                    student2_index
                )

            if analyze_clicked:

                prompt = f"""

                Compare the academic performance of these two students.

                Student 1:

                Name: {student1['Student_Name']}
                ID: {student1['Student_ID']}
                Subject: {student1['Subject']}
                Marks: {student1['Marks']}
                Attendance: {student1['Attendance']}%
                Result: {student1['Result']}

                Student 2:

                Name: {student2['Student_Name']}
                ID: {student2['Student_ID']}
                Subject: {student2['Subject']}
                Marks: {student2['Marks']}
                Attendance: {student2['Attendance']}%
                Result: {student2['Result']}

                Provide analysis using these headings:

                1. Overall Comparison
                2. Academic Strengths
                3. Areas for Improvement
                4. Personalized Suggestions

                Compare marks and attendance.
                Give practical suggestions for both students.
                Use simple English.
                Do not invent student information.

                """

                try:

                    with st.spinner(
                        "🤖 AI is analyzing both students..."
                    ):

                        ai_comparison = generate_ai_response(prompt)

                    st.session_state["comparison_ai_summary"] = (
                        ai_comparison
                    )

                    st.session_state["comparison_students"] = (
                        student1_index,
                        student2_index
                    )

                except Exception as e:

                    st.error(
                        "Unable to generate AI comparison."
                    )

                    st.caption(str(e))

        # Comparison Table

        if (
            st.session_state.get("comparison_table_students")
            == (student1_index, student2_index)
        ):

            st.divider()

            section_title("📊 Detailed Comparison")

            comparison = pd.DataFrame({

                "Details": [
                    "Student ID",
                    "Subject",
                    "Marks",
                    "Attendance",
                    "Result",
                    "Attendance Status"
                ],

                f"{student1['Student_Name']} (ID: {student1['Student_ID']})": [
                    student1["Student_ID"],
                    student1["Subject"],
                    student1["Marks"],
                    student1["Attendance"],
                    student1["Result"],
                    student1["Attendance Status"]
                ],

                f"{student2['Student_Name']} (ID: {student2['Student_ID']})": [
                    student2["Student_ID"],
                    student2["Subject"],
                    student2["Marks"],
                    student2["Attendance"],
                    student2["Result"],
                    student2["Attendance Status"]
                ]

            })

            st.dataframe(
                comparison,
                use_container_width=True,
                hide_index=True
            )

            # Performance Result

            if student1["Marks"] > student2["Marks"]:

                st.success(
                    f"🏆 {student1['Student_Name']} scored "
                    f"{student1['Marks'] - student2['Marks']:g} "
                    f"more marks."
                )

            elif student2["Marks"] > student1["Marks"]:

                st.success(
                    f"🏆 {student2['Student_Name']} scored "
                    f"{student2['Marks'] - student1['Marks']:g} "
                    f"more marks."
                )

            else:

                st.info(
                    "Both students scored equal marks."
                )

        # AI Comparison Display

        if (
            st.session_state.get("comparison_students")
            == (student1_index, student2_index)
            and "comparison_ai_summary" in st.session_state
        ):

            st.divider()

            section_title("🤖 AI Student Comparison Analysis")

            st.markdown(
                st.session_state["comparison_ai_summary"]
            )


# ==========================================
# 13. PDF REPORT PAGE
# ==========================================

elif page == "PDF Reports":

    page_header(
        "📄 Student PDF Reports",
        "Generate professional academic performance reports."
    )

    student_indices = df.index.tolist()

    pdf_student_index = st.selectbox(
        "Select Student for PDF Report",
        student_indices,
        format_func=lambda i: (
            f"{df.loc[i, 'Student_Name']} "
            f"(ID: {df.loc[i, 'Student_ID']})"
        ),
        key="pdf_student"
    )

    pdf_student = df.loc[pdf_student_index]

    st.divider()

    section_title("🎓 Student Report Preview")

    col1, col2 = st.columns(2)

    with col1:

        st.write("**Student Name:**", pdf_student["Student_Name"])

        st.write("**Student ID:**", pdf_student["Student_ID"])

        st.write("**Subject:**", pdf_student["Subject"])

    with col2:

        st.write("**Marks:**", pdf_student["Marks"])

        st.write(
            "**Attendance:**",
            f"{pdf_student['Attendance']}%"
        )

        st.write("**Result:**", pdf_student["Result"])

    st.info(
        f"Attendance Status: {pdf_student['Attendance Status']}"
    )

    # Retrieve AI Summary

    summary_for_pdf = None

    if (
        st.session_state.get("summary_student")
        == pdf_student_index
    ):

        summary_for_pdf = st.session_state.get(
            "individual_ai_summary"
        )

    st.divider()

    section_title("📑 Generate PDF Report")

    def create_student_pdf(student, summary=None):

        buffer = BytesIO()

        pdf = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=20 * mm,
            leftMargin=20 * mm,
            topMargin=20 * mm,
            bottomMargin=20 * mm
        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Title"],
            textColor=colors.HexColor("#312E81"),
            fontSize=20,
            alignment=TA_CENTER,
            spaceAfter=15
        )

        heading_style = ParagraphStyle(
            "CustomHeading",
            parent=styles["Heading2"],
            textColor=colors.HexColor("#3730A3"),
            fontSize=14,
            spaceBefore=15,
            spaceAfter=10
        )

        body_style = ParagraphStyle(
            "CustomBody",
            parent=styles["BodyText"],
            fontSize=10,
            leading=16,
            spaceAfter=7
        )

        elements = []

        # PDF Title

        elements.append(
            Paragraph(
                "StudentAI",
                title_style
            )
        )

        elements.append(
            Paragraph(
                "Student Academic Performance Report",
                styles["Heading2"]
            )
        )

        elements.append(Spacer(1, 15))

        # Student Information

        elements.append(
            Paragraph(
                "Student Information",
                heading_style
            )
        )

        data = [

            ["Details", "Information"],

            ["Student ID", escape(str(student["Student_ID"]))],

            ["Student Name",  escape(str(student["Student_Name"]))],

            ["Subject",  escape(str(student["Subject"]))],

            ["Marks",  str(student["Marks"])],

            ["Attendance", f"{student['Attendance']}%"],

            ["Result",  escape(str(student["Result"]))],

            ["Attendance Status",  escape(str(student["Attendance Status"]))]

        ]

        table = Table(
            data,
            colWidths=[65 * mm, 100 * mm]
        )

        table.setStyle(

            TableStyle([

                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#4338CA")
                ),

                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white
                ),

                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.HexColor("#CBD5E1")
                ),

                (
                    "BACKGROUND",
                    (0, 1),
                    (-1, -1),
                    colors.HexColor("#F8FAFC")
                ),

                (
                    "PADDING",
                    (0, 0),
                    (-1, -1),
                    9
                ),

                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold"
                ),

            ])

        )

        elements.append(table)

        # AI Summary

        if summary:

            elements.append(
                Paragraph(
                    "AI Performance Summary",
                    heading_style
                )
            )

            for line in summary.splitlines():

                line = line.strip()

                if not line:
                    continue

                elements.append(
                    Paragraph(
                        escape(line),
                        body_style
                    )
                )

        else:

            elements.append(
                Paragraph(
                    "AI Performance Summary",
                    heading_style
                )
            )

            elements.append(
                Paragraph(
                    "AI summary has not been generated for this student.",
                    body_style
                )
            )

        elements.append(Spacer(1, 20))

        elements.append(
            HRFlowable(
                width="100%",
                color=colors.HexColor("#CBD5E1")
            )
        )

        elements.append(Spacer(1, 10))

        elements.append(
            Paragraph(
                "Generated using StudentAI Academic Performance Assistant.",
                styles["Italic"]
            )
        )

        pdf.build(elements)

        buffer.seek(0)

        return buffer

    pdf_buffer = create_student_pdf(
        pdf_student,
        summary_for_pdf
    )

    st.download_button(

        label="⬇️ Download Student PDF Report",

        data=pdf_buffer,

        file_name=(f"{re.sub(r'[^A-Za-z0-9_-]', '_', str(pdf_student['Student_Name']))}_Performance_Report.pdf"),

        mime="application/pdf",

        use_container_width=True

    )

    if summary_for_pdf:

        st.success(
            "AI Performance Summary is included in this PDF."
        )

    else:

        st.info(
            "Generate the student's AI summary from Individual "
            "Analysis to include it in the PDF."
        )
