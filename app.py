import streamlit as st
import sys
import warnings
import os
from datetime import datetime
import time
import threading
from pathlib import Path

# Suppress warnings
warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# Import your crew
try:
    from crew import AiNews
except ImportError:
    st.error("Could not import crew. Make sure crew.py is in the same directory as app.py")
    st.stop()

# Configure Streamlit page
st.set_page_config(
    page_title="NewsNow - AI News Generator",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 3rem;
    }
    
    .stButton > button {
        background-color: #1f77b4;
        color: white;
        font-weight: bold;
        border: none;
        border-radius: 10px;
        padding: 0.5rem 1rem;
        font-size: 1.1rem;
    }
    
    .stButton > button:hover {
        background-color: #0d5aa7;
        border: none;
    }
    
    .status-box {
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
    }
    
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #b8daff;
        color: #0c5460;
    }
    
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'news_generated' not in st.session_state:
        st.session_state.news_generated = False
    if 'generation_in_progress' not in st.session_state:
        st.session_state.generation_in_progress = False
    if 'generated_content' not in st.session_state:
        st.session_state.generated_content = ""
    if 'last_topic' not in st.session_state:
        st.session_state.last_topic = ""
    if 'generation_logs' not in st.session_state:
        st.session_state.generation_logs = []

def validate_environment():
    """Check if required environment variables are set"""
    required_env_vars = ['OPENAI_API_KEY']
    missing_vars = []
    
    for var in required_env_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    return missing_vars

def create_news_directory():
    """Create news directory if it doesn't exist"""
    news_dir = Path("news")
    news_dir.mkdir(exist_ok=True)
    return news_dir

def generate_news_article(topic, date_str):
    """Generate news article using CrewAI"""
    try:
        st.session_state.generation_logs = []
        st.session_state.generation_logs.append(f"🚀 Starting news generation for topic: {topic}")
        
        inputs = {
            'topic': topic,
            'date': date_str
        }
        
        st.session_state.generation_logs.append("🔍 Initializing AI News Crew...")
        
        # Create and run the crew
        crew = AiNews().crew()
        st.session_state.generation_logs.append("🤖 Agents are working on your request...")
        
        result = crew.kickoff(inputs=inputs)
        
        st.session_state.generation_logs.append("✅ News article generated successfully!")
        
        return result, None
        
    except Exception as e:
        error_msg = f"❌ Error generating news article: {str(e)}"
        st.session_state.generation_logs.append(error_msg)
        return None, str(e)

def read_generated_file(date_str):
    """Read the generated news file"""
    try:
        file_path = Path(f"news/{date_str}_news_article.md")
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        else:
            return None
    except Exception as e:
        st.error(f"Error reading generated file: {str(e)}")
        return None

def main():
    # Initialize session state
    initialize_session_state()
    
    # Header
    st.markdown('<h1 class="main-header">📰 NewsNow</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">AI-Powered News Article Generator</p>', unsafe_allow_html=True)
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Environment check
        missing_vars = validate_environment()
        if missing_vars:
            st.error(f"Missing environment variables: {', '.join(missing_vars)}")
            st.info("Please set your OPENAI_API_KEY in the .env file")
        else:
            st.success("✅ Environment configured correctly")
        
        st.markdown("---")
        
        # About section
        st.header("ℹ️ About NewsNow")
        st.markdown("""
        NewsNow uses advanced AI agents to:
        - 🔍 Research the latest developments
        - 🌐 Scrape relevant websites
        - ✍️ Write comprehensive news articles
        - 💾 Save articles to files
        
        Built with CrewAI and Streamlit.
        """)
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("🎯 Generate News Article")
        
        # Input form
        with st.form("news_generation_form"):
            topic = st.text_input(
                "Enter the topic for news generation:",
                placeholder="e.g., AI for Scientific Discovery, Machine Learning in Healthcare, Quantum Computing...",
                help="Be specific about the topic you want news about"
            )
            
            # Date selection
            selected_date = st.date_input(
                "Select date for the news:",
                value=datetime.now().date(),
                help="This will be used in the filename and can influence the research timeframe"
            )
            
            submit_button = st.form_submit_button("🚀 Generate News Article")
            
            if submit_button:
                if not topic.strip():
                    st.error("Please enter a topic for news generation!")
                elif missing_vars:
                    st.error("Please configure your environment variables first!")
                else:
                    st.session_state.generation_in_progress = True
                    st.session_state.last_topic = topic
                    st.rerun()
    
    with col2:
        st.header("📊 Generation Status")
        
        if st.session_state.generation_in_progress:
            st.markdown('<div class="status-box info-box">🔄 Generation in progress...</div>', unsafe_allow_html=True)
        elif st.session_state.news_generated:
            st.markdown('<div class="status-box success-box">✅ News article generated!</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="status-box">⏳ Ready to generate</div>', unsafe_allow_html=True)
    
    # Generation process
    if st.session_state.generation_in_progress and not st.session_state.news_generated:
        st.header("🔄 Generation Progress")
        
        # Create progress bar
        progress_bar = st.progress(0)
        status_text = st.empty()
        logs_container = st.empty()
        
        # Generate news article
        date_str = selected_date.strftime("%Y-%m-%d")
        
        with st.spinner("AI agents are working..."):
            result, error = generate_news_article(st.session_state.last_topic, date_str)
            
            if error:
                st.error(f"Generation failed: {error}")
                st.session_state.generation_in_progress = False
            else:
                # Update progress
                for i in range(101):
                    progress_bar.progress(i)
                    time.sleep(0.01)
                
                status_text.success("✅ Generation completed!")
                
                # Try to read the generated file
                generated_content = read_generated_file(date_str)
                if generated_content:
                    st.session_state.generated_content = generated_content
                    st.session_state.news_generated = True
                else:
                    # If file reading fails, use the crew result
                    st.session_state.generated_content = str(result)
                    st.session_state.news_generated = True
                
                st.session_state.generation_in_progress = False
                st.rerun()
    
    # Display logs during generation
    if st.session_state.generation_logs:
        st.header("📋 Generation Logs")
        for log in st.session_state.generation_logs:
            st.text(log)
    
    # Display generated content
    if st.session_state.news_generated and st.session_state.generated_content:
        st.header("📰 Generated News Article")
        
        # Action buttons
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.button("🔄 Generate New Article"):
                st.session_state.news_generated = False
                st.session_state.generated_content = ""
                st.session_state.generation_logs = []
                st.rerun()
        
        with col2:
            st.download_button(
                label="📥 Download Article",
                data=st.session_state.generated_content,
                file_name=f"{st.session_state.last_topic.replace(' ', '_')}_news_article.md",
                mime="text/markdown"
            )
        
        with col3:
            if st.button("📋 Copy to Clipboard"):
                st.code(st.session_state.generated_content, language="markdown")
                st.success("Content displayed above for copying!")
        
        # Display the article
        st.markdown("---")
        st.markdown(st.session_state.generated_content)
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style="text-align: center; color: #666; margin-top: 2rem;">
            <p>NewsNow - Powered by CrewAI & Streamlit | Built with ❤️ for AI News Generation</p>
        </div>
        """,
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()