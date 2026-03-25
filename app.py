import streamlit as st
import os
import json
from groq import Groq
from dotenv import load_dotenv, find_dotenv
from research_modules.deep_researcher import DeepResearcher

# Load environment variables
load_dotenv(find_dotenv(), override=True)

# Define the model inputs for Groq
MODEL = 'llama-3.3-70b-versatile'
MODEL_MINI = 'llama-3.1-8b-instant'

# Developer message definition
developer_message = """
You are an expert Deep Researcher.
You provide complete and in depth research to the user.
"""

def main():
    st.set_page_config(
        page_title="Deep Research Clone",
        page_icon="🔍",
        layout="wide"
    )
    
    st.title("🔍 Deep Research Clone")
    st.markdown("**An AI-powered research assistant that provides comprehensive, in-depth research on any topic.**")
    
    # Initialize OpenAI client (will be set in API key step)
    client = None
    
    # Initialize session state
    if 'step' not in st.session_state:
        st.session_state.step = 'api_key'
    
    # Main flow following the original program structure
    if st.session_state.step == 'api_key':
        show_api_key_step()
    elif st.session_state.step == 'topic':
        show_topic_step()
    elif st.session_state.step == 'questions':
        show_questions_step()
    elif st.session_state.step == 'research':
        show_research_step()
    elif st.session_state.step == 'report':
        show_report_step()

def show_api_key_step():
    """Step 0: API Key Input"""
    st.header("🔑 Step 1: Groq API Key")
    st.markdown("**Groq API key is loaded automatically from .env file.**")

    # Check if API key is available
    api_key = os.getenv('GROQ_API_KEY')

    if not api_key:
        st.error("❌ GROQ_API_KEY not found in environment variables")
        st.markdown("""
        Please set up your Groq API key:
        1. Create a `.env` file in the project directory
        2. Add: `GROQ_API_KEY=your_api_key_here`
        3. Reload the app
        """)
        st.stop()

    # Initialize Groq client and researcher
    st.session_state.client = Groq(api_key=api_key)
    st.session_state.researcher = DeepResearcher()

    st.success("✅ Groq API key loaded successfully!")
    st.info("🚀 **Ready to conduct deep research with Groq + DuckDuckGo search**")

    if st.button("Continue to Research Topic →"):
        st.session_state.step = 'topic'
        st.rerun()

def show_topic_step():
    """Step 2: Request the topic of research (exact same as original)"""
    st.header("Step 2: Research Topic")
    st.markdown("**Please enter the research topic:**")
    
    topic = st.text_input(
        "Research Topic:",
        placeholder="e.g., Climate change impacts on agriculture",
        key="topic_input"
    )
    
    if st.button("Start Research", disabled=not topic):
        if topic:
            st.session_state.topic = topic
            st.session_state.step = 'questions'
            st.rerun()

def show_questions_step():
    """Step 3: LLM asks questions"""
    st.header("Step 3: Clarifying Questions")
    st.markdown(f"**Research Topic:** {st.session_state.topic}")

    # Get researcher from session state
    researcher = st.session_state.researcher

    if 'questions' not in st.session_state:
        with st.spinner("Generating clarifying questions..."):
            questions = researcher.generate_clarifying_questions(st.session_state.topic)
            st.session_state.questions = questions

    # Display questions and collect answers
    st.markdown("**Please answer these questions:**")
    answers = []

    for i, question in enumerate(st.session_state.questions):
        st.markdown(f"**Question: {question}**")
        answer = st.text_area(
            f"Your Answer:",
            value="",
            placeholder="Type your answer here...",
            key=f"answer_{i}",
            label_visibility="collapsed"
        )
        answers.append(answer)
        st.markdown("---")

    col1, col2 = st.columns([1, 1])

    with col1:
        if st.button("← Back to Topic"):
            st.session_state.step = 'topic'
            st.rerun()

    with col2:
        all_answered = all(answer.strip() for answer in answers)
        if st.button("Continue to Research →", disabled=not all_answered):
            st.session_state.answers = answers
            st.session_state.step = 'research'
            st.rerun()

def show_research_step():
    """Step 4: Web searches and research"""
    st.header("Step 4: Research Execution")

    # Get researcher from session state
    researcher = st.session_state.researcher

    if 'goal' not in st.session_state:
        with st.spinner("Generating research plan..."):
            goal, queries = researcher.generate_research_plan(
                st.session_state.topic,
                st.session_state.questions,
                st.session_state.answers
            )
            st.session_state.goal = goal
            st.session_state.queries = queries

    st.markdown(f"**Research Goal:** {st.session_state.goal}")

    # Show research queries
    with st.expander("Research Queries", expanded=False):
        for i, query in enumerate(st.session_state.queries):
            st.write(f"{i+1}. {query}")

    # Conduct research
    if 'collected' not in st.session_state:
        progress_bar = st.progress(0)
        status_text = st.empty()

        def progress_callback(current, total, message):
            progress = min(current / total, 1.0)
            progress_bar.progress(progress)
            status_text.text(message)

        with st.spinner("Conducting research..."):
            collected = researcher.conduct_research(
                st.session_state.goal,
                st.session_state.queries,
                progress_callback=progress_callback
            )
            st.session_state.collected = collected

    # Show research results
    st.subheader("Research Results")
    for i, data in enumerate(st.session_state.collected):
        with st.expander(f"Search {i+1}: {data['query']}", expanded=False):
            st.markdown(data['research_output'])

    col1, col2 = st.columns([1, 1])

    with col1:
        if st.button("← Back to Questions"):
            st.session_state.step = 'questions'
            st.rerun()

    with col2:
        if st.button("Generate Report →"):
            st.session_state.step = 'report'
            st.rerun()

def show_report_step():
    """Step 5: Write the final report"""
    st.header("Step 5: Final Report")

    # Get researcher from session state
    researcher = st.session_state.researcher

    if 'final_report' not in st.session_state:
        with st.spinner("Generating comprehensive report..."):
            final_report = researcher.generate_final_report(
                st.session_state.goal,
                st.session_state.collected
            )
            st.session_state.final_report = final_report

    st.markdown("### Research Report")
    st.markdown(st.session_state.final_report)

    # Format selection
    st.markdown("---")
    st.markdown("### 📄 Download Options")

    # Create columns for format selection
    col1, col2, col3, col4 = st.columns([1, 1, 1, 1])

    with col1:
        if st.button("← Back to Research"):
            st.session_state.step = 'research'
            st.rerun()

    with col2:
        if st.button("Start New Research"):
            # Clear all session state except API key
            researcher = st.session_state.get('researcher', None)
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.session_state.researcher = researcher
            st.session_state.step = 'api_key'
            st.rerun()

    # Download options
    with col3:
        # Download as Markdown
        st.download_button(
            label="📝 Download as Markdown",
            data=st.session_state.final_report,
            file_name=f"research_report_{st.session_state.topic.replace(' ', '_')}.md",
            mime="text/markdown",
            help="Download as Markdown file (.md)"
        )

    with col4:
        # Download as TXT
        st.download_button(
            label="📄 Download as TXT",
            data=st.session_state.final_report,
            file_name=f"research_report_{st.session_state.topic.replace(' ', '_')}.txt",
            mime="text/plain",
            help="Download as plain text file (.txt)"
        )

    # PDF download option (requires additional processing)
    st.markdown("---")
    st.markdown("### 🎨 Advanced Download Options")

    # Add PDF conversion option
    if st.button("📊 Download as PDF", help="Convert report to PDF format"):
        try:
            # Import required libraries for PDF conversion
            import io
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY

            # Create PDF buffer
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=letter)
            story = []

            # Get styles
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                spaceAfter=30,
                alignment=TA_CENTER
            )
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=14,
                spaceAfter=12,
                spaceBefore=12
            )
            normal_style = ParagraphStyle(
                'CustomNormal',
                parent=styles['Normal'],
                fontSize=11,
                spaceAfter=6,
                alignment=TA_JUSTIFY
            )

            # Add title
            story.append(Paragraph(f"Research Report: {st.session_state.topic}", title_style))
            story.append(Spacer(1, 20))

            # Add goal
            story.append(Paragraph("Research Goal:", heading_style))
            story.append(Paragraph(st.session_state.goal, normal_style))
            story.append(Spacer(1, 20))

            # Process the report content
            lines = st.session_state.final_report.split('\n')
            for line in lines:
                line = line.strip()
                if not line:
                    story.append(Spacer(1, 6))
                    continue

                # Handle different markdown elements
                if line.startswith('# '):
                    # Main heading
                    story.append(Paragraph(line[2:], title_style))
                elif line.startswith('## '):
                    # Sub heading
                    story.append(Paragraph(line[3:], heading_style))
                elif line.startswith('### '):
                    # Sub sub heading
                    story.append(Paragraph(line[4:], heading_style))
                elif line.startswith('**') and line.endswith('**'):
                    # Bold text
                    bold_style = ParagraphStyle(
                        'Bold',
                        parent=normal_style,
                        fontName='Helvetica-Bold'
                    )
                    story.append(Paragraph(line[2:-2], bold_style))
                elif line.startswith('```'):
                    # Code block - skip the opening and closing markers
                    continue
                elif line.startswith('`') and line.endswith('`'):
                    # Inline code
                    code_style = ParagraphStyle(
                        'Code',
                        parent=normal_style,
                        fontName='Courier',
                        fontSize=10,
                        leftIndent=20
                    )
                    story.append(Paragraph(line[1:-1], code_style))
                else:
                    # Regular text
                    story.append(Paragraph(line, normal_style))

            # Build PDF
            doc.build(story)
            buffer.seek(0)

            # Download PDF
            st.download_button(
                label="✅ PDF Ready - Click to Download",
                data=buffer.getvalue(),
                file_name=f"research_report_{st.session_state.topic.replace(' ', '_')}.pdf",
                mime="application/pdf"
            )

        except ImportError:
            st.error("❌ PDF conversion requires additional libraries. Please install: `pip install reportlab`")
            st.info("For now, you can download as Markdown or TXT format.")
        except Exception as e:
            st.error(f"❌ Error generating PDF: {str(e)}")
            st.info("Please try downloading as Markdown or TXT format instead.")

if __name__ == "__main__":
    main()
