import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import sys
import os
import time

# Add current directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Import modules
import resume_parser as rp
import job_matcher as jm
import src.scorer as sc

ResumeParser = rp.ResumeParser
JobMatcher = jm.JobMatcher
ResumeScorer = sc.ResumeScorer
# Page Config
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS Styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        text-align: center;
        margin-bottom: 2rem;
        color: white;
    }
    .metric-card {
        background: linear-gradient(135deg, #1e1e2e, #2d2d44);
        border: 1px solid #444;
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        margin: 0.5rem;
    }
    .score-display {
        font-size: 4rem;
        font-weight: bold;
        color: #667eea;
    }
    .skill-tag {
        background: #667eea;
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-size: 0.85rem;
        margin: 0.2rem;
        display: inline-block;
    }
    .missing-tag {
        background: #e74c3c;
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-size: 0.85rem;
        margin: 0.2rem;
        display: inline-block;
    }
    .success-box {
        background: linear-gradient(135deg, #11998e, #38ef7d);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        font-size: 1.1rem;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Load Models
@st.cache_resource
def load_models():
    return ResumeParser(), JobMatcher(), ResumeScorer()

parser, matcher, scorer = load_models()

# Sidebar
with st.sidebar:
    st.markdown("## 🤖 AI Resume Analyzer")
    st.markdown("---")
    st.markdown("### 📋 How to Use")
    st.markdown("""
    1. 📤 Upload resume (PDF/DOCX)
    2. 🔍 Click Analyze Resume
    3. 📊 View score & insights
    4. 💼 See matching jobs
    5. 💡 Get improvement tips
    """)
    st.markdown("---")
    st.markdown("### 👤 Developer")
    st.markdown("""
    **Areti Sarvesh Babu**
    📧 sarveshareti04@gmail.com
    🎓 B.Tech IT | VIT
    """)

# Main Header
st.markdown("""
<div class="main-header">
    <h1>🤖 AI Resume Analyzer & Job Matching</h1>
    <p>Upload your resume for instant AI-powered analysis and job recommendations!</p>
</div>
""", unsafe_allow_html=True)

# File Upload
st.markdown("### 📤 Upload Your Resume")
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    uploaded_file = st.file_uploader(
        "Choose resume file",
        type=['pdf', 'docx', 'txt'],
        help="Upload PDF, DOCX, or TXT"
    )

# Analysis
if uploaded_file is not None:
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        analyze_btn = st.button(
            "🔍 Analyze My Resume",
            use_container_width=True,
            type="primary"
        )

    if analyze_btn:
        progress_bar = st.progress(0)
        status_text = st.empty()

        status_text.text("📄 Parsing resume...")
        progress_bar.progress(20)
        resume_data = parser.parse_resume(uploaded_file)

        if not resume_data["raw_text"]:
            st.error("❌ Could not read resume. Try different format.")
            st.stop()

        status_text.text("📊 Calculating score...")
        progress_bar.progress(50)
        score_result = scorer.calculate_score(resume_data)

        status_text.text("💼 Finding matching jobs...")
        progress_bar.progress(80)
        job_matches = matcher.match_jobs(resume_data)

        status_text.text("✅ Analysis Complete!")
        progress_bar.progress(100)
        time.sleep(0.5)
        progress_bar.empty()
        status_text.empty()

        # Success Message
        st.markdown(f"""
        <div class="success-box">
            ✅ Analysis Complete! | Score: {score_result['total_score']}/100 |
            Grade: {score_result['grade']} | {score_result['message']}
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        # Results Tabs
        tab1, tab2, tab3, tab4 = st.tabs([
            "📊 Resume Score",
            "👤 Profile Info",
            "💼 Job Matches",
            "💡 Suggestions"
        ])

        # TAB 1: Score
        with tab1:
            st.markdown("### 📊 Resume Score Analysis")
            col1, col2, col3 = st.columns(3)

            with col1:
                st.markdown(f"""
                <div class="metric-card">
                    <div>OVERALL SCORE</div>
                    <div class="score-display">{score_result['total_score']}</div>
                    <div>out of 100</div>
                </div>""", unsafe_allow_html=True)

            with col2:
                st.markdown(f"""
                <div class="metric-card">
                    <div>GRADE</div>
                    <div class="score-display">{score_result['grade']}</div>
                    <div>Resume Grade</div>
                </div>""", unsafe_allow_html=True)

            with col3:
                st.markdown(f"""
                <div class="metric-card">
                    <div>SKILLS FOUND</div>
                    <div class="score-display">{len(resume_data['skills'])}</div>
                    <div>Technical Skills</div>
                </div>""", unsafe_allow_html=True)

            st.markdown("---")
            st.markdown("#### 📈 Score Breakdown")

            breakdown = score_result["breakdown"]
            categories = list(breakdown.keys())
            values = list(breakdown.values())
            max_values = [30, 20, 20, 10, 10, 10]

            fig_radar = go.Figure()
            fig_radar.add_trace(go.Scatterpolar(
                r=values,
                theta=[c.replace("_", " ").title() for c in categories],
                fill='toself',
                fillcolor='rgba(102, 126, 234, 0.3)',
                line=dict(color='#667eea', width=2),
                name='Your Score'
            ))
            fig_radar.add_trace(go.Scatterpolar(
                r=max_values,
                theta=[c.replace("_", " ").title() for c in categories],
                fill='toself',
                fillcolor='rgba(255,255,255,0.05)',
                line=dict(color='gray', width=1, dash='dash'),
                name='Max Score'
            ))
            fig_radar.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 30])),
                showlegend=True,
                title="Score Radar Chart",
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig_radar, use_container_width=True)

            df_scores = pd.DataFrame({
                'Category': [c.replace("_", " ").title() for c in categories],
                'Your Score': values,
                'Max Score': max_values
            })
            fig_bar = px.bar(
                df_scores, x='Category',
                y=['Your Score', 'Max Score'],
                barmode='group',
                title="Score by Category",
                color_discrete_map={
                    'Your Score': '#667eea',
                    'Max Score': '#444'
                }
            )
            fig_bar.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig_bar, use_container_width=True)

        # TAB 2: Profile
        with tab2:
            st.markdown("### 👤 Extracted Profile Information")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("📧 Email", resume_data["email"])
            with col2:
                st.metric("📱 Phone", resume_data["phone"])
            with col3:
                st.metric("📝 Words", resume_data["word_count"])

            st.markdown("---")
            st.markdown("#### 🛠️ Skills Found")
            if resume_data["skills"]:
                skills_html = "".join([
                    f'<span class="skill-tag">{s}</span>'
                    for s in resume_data["skills"]
                ])
                st.markdown(skills_html, unsafe_allow_html=True)
            else:
                st.warning("No skills detected!")

            st.markdown("---")
            st.markdown("#### 🎓 Education")
            if resume_data["education"]:
                for edu in resume_data["education"]:
                    st.markdown(f"• {edu}")
            else:
                st.warning("Education not detected clearly.")

        # TAB 3: Jobs
        with tab3:
            st.markdown("### 💼 Matching Job Opportunities")
            if job_matches:
                top = job_matches[0]
                st.success(
                    f"🎯 Best Match: **{top['title']}** at "
                    f"**{top['company']}** - {top['overall_score']:.1f}% match"
                )

            match_df = pd.DataFrame([{
                'Job Title': j['title'],
                'Match Score': j['overall_score']
            } for j in job_matches])

            fig_match = px.bar(
                match_df, x='Match Score', y='Job Title',
                orientation='h', title="Job Match Scores",
                color='Match Score',
                color_continuous_scale='viridis'
            )
            fig_match.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig_match, use_container_width=True)

            st.markdown("#### 📋 Detailed Job Analysis")
            for i, job in enumerate(job_matches):
                with st.expander(
                    f"#{i+1} {job['title']} at {job['company']} | "
                    f"Match: {job['overall_score']:.1f}%"
                ):
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("🏢 Company", job['company'])
                    with col2:
                        st.metric("📍 Location", job['location'])
                    with col3:
                        st.metric("⏱️ Experience", job['experience'])

                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("🎯 Overall", f"{job['overall_score']:.1f}%")
                    with col2:
                        st.metric("🛠️ Skills", f"{job['skill_match_percentage']:.1f}%")

                    if job['matched_skills']:
                        st.markdown("**✅ Matched Skills:**")
                        st.markdown("".join([
                            f'<span class="skill-tag">✓ {s}</span>'
                            for s in job['matched_skills']
                        ]), unsafe_allow_html=True)

                    if job['missing_skills']:
                        st.markdown("**❌ Skills to Learn:**")
                        st.markdown("".join([
                            f'<span class="missing-tag">+ {s}</span>'
                            for s in job['missing_skills']
                        ]), unsafe_allow_html=True)

        # TAB 4: Suggestions
        with tab4:
            st.markdown("### 💡 Resume Improvement Suggestions")
            st.markdown(
                f"**Score: {score_result['total_score']}/100 "
                f"- {score_result['message']}**"
            )
            st.markdown("---")
            for suggestion in score_result['suggestions']:
                st.markdown(f"""
                <div style="background:#1e1e2e; border-left:4px solid #667eea;
                     padding:1rem; margin:0.5rem 0; border-radius:5px;">
                    {suggestion}
                </div>""", unsafe_allow_html=True)

            st.markdown("---")
            st.markdown("#### 🚀 General Tips")
            tips = [
                "📌 Keep resume to 1-2 pages",
                "🎯 Tailor resume for each job",
                "📊 Add quantifiable achievements",
                "🔑 Use keywords from job descriptions",
                "🏆 Add certifications and courses",
                "💼 Include GitHub project links",
                "✍️ Use action verbs: Developed, Built, Implemented",
                "📱 Keep contact information visible"
            ]
            for tip in tips:
                st.markdown(f"• {tip}")

else:
    # Welcome Screen
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h3>📊 Smart Scoring</h3>
            <p>Detailed resume score with category breakdown</p>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="metric-card">
            <h3>💼 Job Matching</h3>
            <p>AI-powered matching with relevant job opportunities</p>
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class="metric-card">
            <h3>💡 Smart Tips</h3>
            <p>Personalized suggestions to improve your resume</p>
        </div>""", unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align:center; color:#666; padding:1rem;">
    🤖 AI Resume Analyzer | Built by Areti Sarvesh Babu |
    B.Tech IT - Vishnu Institute of Technology
</div>""", unsafe_allow_html=True)
