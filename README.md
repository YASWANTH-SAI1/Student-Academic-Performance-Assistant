# StudentAI – AI-Powered Student Academic Performance Assistant

## 1. Project Overview

StudentAI is an AI-powered student academic performance dashboard developed using Python, Streamlit, Pandas, and the Gemini API.

The application analyzes student academic records stored in an Excel file and presents useful insights through interactive dashboards, charts, individual student analysis, student comparisons, and downloadable PDF reports.

It also uses Google's Gemini API to generate AI-powered performance summaries and comparisons based on student data.

## 2. Problem Statement

Educational institutions maintain large amounts of student academic information, including marks, attendance, and examination results.

Manually analyzing this information can be time-consuming and makes it difficult to identify student performance patterns.

StudentAI addresses this problem by providing an interactive dashboard that simplifies student data analysis and generates AI-based academic insights.

## 3. Project Objectives

- To simplify student academic performance analysis.
- To display student information in an interactive dashboard.
- To analyze marks, attendance, and examination results.
- To provide individual student performance summaries.
- To compare the academic performance of two students.
- To generate AI-powered insights using the Gemini API.
- To create downloadable PDF performance reports.

## 4. Technologies Used

|----------------------------------------------------------------|
|    Technology      | Purpose                                   |
|--------------------|-------------------------------------------|
| Python             | Core programming language                 |
| Streamlit          | Web application and dashboard development |
| Pandas             | Data processing and analysis              |
| OpenPyXL           | Excel file handling                       |
| Google Gemini API  | AI-powered performance summaries          |
| python-dotenv      | Environment variable management           |
| ReportLab          | PDF report generation                     |
| Excel              | Student academic data storage             |
|----------------------------------------------------------------|

## 5. Key Features

### 5.1 Overview Dashboard
- Displays total students.
- Shows average marks.
- Shows average attendance.
- Displays overall pass percentage.
- Provides graphical performance insights.

### 5.2 Student Data
- Displays student academic records.
- Supports student search.
- Provides data filtering.
- Allows CSV data download.

### 5.3 Analytics
- Displays subject-wise performance.
- Provides marks and attendance analysis.
- Shows examination result distribution.
- Presents charts for better understanding.

### 5.4 Individual Student Analysis
- Allows users to select a student.
- Displays individual student information.
- Generates AI-powered performance summaries using Gemini.
- Identifies student strengths and areas for improvement.

### 5.5 Student Comparison
- Allows comparison between two students.
- Displays their academic details.
- Identifies the better performer based on marks.
- Generates AI-powered comparison summaries.

### 5.6 PDF Reports
- Generates individual student performance reports.
- Includes student academic information.
- Supports PDF report downloads.

## 6. System Architecture

The application follows a simple data-processing and AI integration workflow.

1. Student academic records are stored in an Excel file.
2. Python and Pandas load and process the data.
3. Data validation checks the student records.
4. Streamlit displays the processed information through an interactive dashboard.
5. Gemini API generates AI-powered academic summaries.
6. ReportLab generates downloadable PDF reports.

**Architecture Flow:**

Excel Student Data  
↓  
Python + Pandas  
↓  
Data Cleaning and Validation  
↓  
Streamlit Dashboard  
↓  
Analytics and Student Comparison  
↓  
Gemini API – AI Analysis  
↓  
PDF Report Generation

## 7. Project Structure

```text
Student_AI_Project/
│
├── app.py
├── Student_Performance_Dashboard.xlsx
├── requirements.txt
├── .env
├── .gitignore
└── venv/
```

## 8. Installation and Setup

### Prerequisites

- Python 3.10 or above
- VS Code or another Python IDE
- Google Gemini API key

### Step 1: Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
```

### Step 2: Navigate to the Project Folder

```bash
cd Student_AI_Project
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure Gemini API Key

Create a `.env` file in the project folder.

Add the following:

```env
GEMINI_API_KEY=your_actual_api_key
```

Replace the placeholder with your own Gemini API key.

### Step 7: Run the Application

```bash
streamlit run app.py
```

The application will open in your default web browser.

## 9. Excel Dataset Format

The application uses an Excel file named:

`Student_Performance_Dashboard.xlsx`

The dataset contains the following columns:

|---------------------------------------------------|
|      Column       |       Description             |
|-------------------|-------------------------------|
| Student_ID        | Unique student identification |
| Student_Name      | Student name                  |
| Subject           | Subject name                  |
| Marks             | Marks obtained                |
| Attendance        | Attendance percentage         |
| Result            | Pass or Fail status           |
| Attendance Status | Attendance classification     |
| Rank              | Student rank                  |
|---------------------------------------------------|

The application validates and processes the records before displaying them.

## 10. AI Integration

StudentAI integrates Google's Gemini API to generate natural-language academic performance insights.

The AI functionality includes:

- Individual student performance summaries.
- Identification of academic strengths.
- Suggestions for improvement.
- Comparison of two students.
- Natural-language explanations of academic performance.

Python and Pandas handle numerical calculations and data analysis, while Gemini generates the AI-based explanations.

## 11. Security

- API credentials are stored in a `.env` file.
- Environment variables are loaded using `python-dotenv`.
- Sensitive credentials should not be uploaded to GitHub.
- The `.gitignore` file excludes sensitive configuration and virtual environment files.

## 12. Future Enhancements

- Student performance prediction.
- Support for multiple Excel datasets.
- Faculty and administrator login.
- Historical academic performance tracking.
- Advanced academic analytics.
- Additional downloadable report formats.

## 13. Conclusion

StudentAI provides a simple and interactive approach to student academic performance analysis.

By combining Python-based data processing, Streamlit dashboards, Gemini AI integration, and PDF report generation, the application helps users understand student performance more effectively.

The project demonstrates the practical integration of AI technologies with data analytics to address an educational problem.

---

**Project Name:** StudentAI – AI-Powered Student Academic Performance Assistant

**Category:** Artificial Intelligence and Data Analytics

**Developed Using:** Python, Streamlit, Pandas, Gemini API, and ReportLab