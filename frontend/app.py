# frontend/app.py
import streamlit as st
from src.utils.css_loader import load_css
from src.service.api_client import ApiClient
from src.components.url_input import url_input_component
import json
import pandas as pd
import base64

def main():
    """Main function to run the comprehensive AI content analysis application."""
    st.set_page_config(page_title="AI Content Analyzer", layout="wide")
    load_css("assets/styles.css")

    # Initialize session state for API client and results
    if 'api_client' not in st.session_state:
        st.session_state.api_client = ApiClient()
    if 'single_analysis_results' not in st.session_state:
        st.session_state.single_analysis_results = None
    if 'multi_analysis_results' not in st.session_state:
        st.session_state.multi_analysis_results = None

    st.title("🌐 Web Content Analyzer")
    st.markdown("Enter a URL to perform a deep-dive analysis covering summarization, SEO, sentiment, and more.")

    # --- Create Tabs for Different Analyzers ---
    single_tab, multi_tab = st.tabs(["Single URL Analyzer", "Multi URL Analyzer"])

    with single_tab:
        handle_single_url_analysis()

    with multi_tab:
        handle_multi_url_analysis()

def handle_single_url_analysis():
    """Handles the logic for single URL analysis."""
    url = url_input_component()

    if st.button("Analyze Content"):
        if url:
            with st.spinner("Performing deep analysis with AI... This may take a moment."):
                results = st.session_state.api_client.analyze_urls([url]) # API expects a list
            
            if results and "error" in results[0]:
                st.session_state.single_analysis_results = {"error": results[0]["error"]}
            elif results and "ai_analysis" in results[0] and "error" in results[0]["ai_analysis"]:
                st.session_state.single_analysis_results = {"error": f"AI Analysis Failed: {results[0]['ai_analysis']['error']}"}
            else:
                st.session_state.single_analysis_results = results[0]
                st.success("Analysis Complete!")
        else:
            st.warning("Please enter a URL to analyze.")

    # --- Display Results Section ---
    if st.session_state.single_analysis_results:
        if "error" in st.session_state.single_analysis_results:
            st.error(st.session_state.single_analysis_results["error"])
        else:
            display_results(st.session_state.single_analysis_results)

def handle_multi_url_analysis():
    """Handles the logic for multi-URL analysis with an improved UI."""
    st.markdown("## 🚀 Analyze Multiple URLs")
    st.markdown("Enter up to 10 URLs, separated by commas, to perform a batch analysis. This is ideal for competitive analysis, content audits, or tracking multiple pages at once.")

    multi_urls = st.text_area(
        "Enter URLs (comma-separated)",
        height=80,
        placeholder="https://example.com/page1, https://example.com/page2, ...",
        key="multi_url_input"
    )

    if st.button("Analyze All URLs", type="primary"):
        if multi_urls:
            urls = [url.strip() for url in multi_urls.split(',') if url.strip()]
            if urls:
                if len(urls) > 10:
                    st.error("You can analyze a maximum of 10 URLs at a time.")
                else:
                    with st.spinner(f"Analyzing {len(urls)} URLs... This may take a while."):
                        results = st.session_state.api_client.analyze_urls(urls)
                    st.session_state.multi_analysis_results = results
                    st.success("Multi-URL analysis complete!")
            else:
                st.warning("Please enter at least one valid URL.")
        else:
            st.warning("Please enter URLs in the text area.")

    if st.session_state.multi_analysis_results:
        st.markdown("---")
        st.subheader("Multi-URL Analysis Results")
        
        # Add export buttons for the entire batch
        add_export_buttons(st.session_state.multi_analysis_results, is_multi=True)

        for i, result in enumerate(st.session_state.multi_analysis_results):
            with st.expander(f"Results for {result.get('url', 'Unknown URL')}"):
                if "error" in result:
                    st.error(f"Could not analyze this URL. Reason: {result['error']}")
                else:
                    display_results(result, is_multi=f"multi_{i}")

def add_export_buttons(data, is_multi=False):
    """Adds buttons to export the data as JSON and CSV."""
    st.subheader("Export Results")
    
    col1, col2 = st.columns(2)

    with col1:
        # JSON Export
        json_data = json.dumps(data, indent=4)
        b64 = base64.b64encode(json_data.encode()).decode()
        download_filename = "analysis_report_multi.json" if is_multi else "analysis_report.json"
        href = f'<a href="data:file/json;base64,{b64}" download="{download_filename}">Download as JSON</a>'
        st.markdown(href, unsafe_allow_html=True)

    with col2:
        # CSV Export
        if isinstance(data, list):
            df = pd.json_normalize(data)
        else:
            df = pd.json_normalize([data])
        
        csv = df.to_csv(index=False)
        b64_csv = base64.b64encode(csv.encode()).decode()
        download_filename_csv = "analysis_report_multi.csv" if is_multi else "analysis_report.csv"
        href_csv = f'<a href="data:file/csv;base64,{b64_csv}" download="{download_filename_csv}">Download as CSV</a>'
        st.markdown(href_csv, unsafe_allow_html=True)

def display_results(results, is_multi=False):
    """Displays the analysis results in a structured format."""
    # Safely get nested data
    ai_analysis = results.get("ai_analysis", {})
    extracted_data = results.get("extracted_data", {})
    
    # Create a unique key prefix for widgets to avoid duplicate keys in multi-url mode
    key_prefix = f"{results.get('url')}_{is_multi}"

    # --- Main Display: Summary and Top Image ---
    col1, col2 = st.columns([2, 1])
    with col1:
        st.subheader("📝 AI-Generated Summary")
        st.write(ai_analysis.get("summary", "No summary available."))
    with col2:
        st.subheader("🖼️ Media & Word Count")
        # Show total number of images found on the page
        image_count = extracted_data.get("media", {}).get("image_count", 0)
        st.metric(label="Total Images", value=str(image_count))
        
        # Show total word count from the scraper
        word_count = results.get("word_count", 0)
        st.metric(label="Total Words", value=f"{word_count:,}")

    st.markdown("---")

    # --- Tabs for Detailed Analysis ---
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["📊 AI Insights", "📈 SEO", "📄 Page Data", "📝 Main Content", "📤 Export", "🗂️ Classification"])

    with tab1:
        st.header("AI-Powered Insights")
        insight_col1, insight_col2 = st.columns(2)
        
        with insight_col1:
            st.subheader("😊 Sentiment Analysis")
            sentiment = ai_analysis.get("sentiment", {})
            st.metric(label="Overall Sentiment", value=sentiment.get("rating", "N/A"))
            st.write(f"**Reason:** {sentiment.get('reason', 'N/A')}")

            st.subheader("📚 Readability")
            readability = ai_analysis.get("readability", {})
            st.metric(label="Readability Level", value=readability.get("rating", "N/A"))
            st.write(f"**Reason:** {readability.get('reason', 'N/A')}")

        with insight_col2:
            st.subheader("🎯 Key Topics")
            topics = ai_analysis.get("topics", [])
            if topics:
                for topic in topics:
                    st.markdown(f"- {topic}")
            else:
                st.write("No topics identified.")

    with tab2:
        st.header("SEO & Marketing Analysis")
        seo_col1, seo_col2 = st.columns(2)

        with seo_col1:
            st.subheader("🔍 SEO Recommendations")
            seo = ai_analysis.get("seo_analysis", {})
            st.text_input("Suggested Title", value=seo.get("suggested_title", "N/A"), disabled=True, key=f"seo_title_{key_prefix}")
            st.text_area("Suggested Meta Description", value=seo.get("suggested_meta_description", "N/A"), height=100, disabled=True, key=f"seo_desc_{key_prefix}")

            st.subheader("🔑 Identified Keywords")
            keywords = seo.get("identified_keywords", [])
            if keywords:
                st.text_area("Identified Keywords", value=", ".join(keywords), height=150, disabled=True, key=f"seo_keywords_{key_prefix}", label_visibility="collapsed")
            else:
                st.write("No keywords identified.")

        with seo_col2:
            st.subheader("💡 Competitive Insights")
            insights = ai_analysis.get("competitive_insights", {})
            st.write("**Likely Target Audience:**")
            st.info(insights.get("target_audience", "N/A"))
            st.write("**Content's Unique Angle:**")
            st.info(insights.get("unique_angle", "N/A"))

    with tab3:
        st.header("Raw Extracted Data")
        meta_col1, meta_col2 = st.columns(2)
        
        with meta_col1:
            st.subheader("📄 Page Metadata")
            metadata = extracted_data.get("metadata", {})
            st.write(f"**Title:** {metadata.get('title', 'N/A')}")
            
            authors = metadata.get('authors', [])
            if isinstance(authors, list):
                st.write(f"**Authors:** {', '.join(authors) or 'N/A'}")
            else:
                st.write(f"**Authors:** {authors or 'N/A'}")
            
            st.write(f"**Published Date:** {metadata.get('publish_date', 'N/A')}")
        with meta_col2:
            st.subheader("🎬 Media")
            videos = extracted_data.get("media", {}).get("videos", [])
            if videos:
                for video in videos:
                    st.video(video)
            else:
                st.write("No videos found.")

        st.markdown("---")
        st.subheader("🔬 Structured Data (JSON-LD & Microdata)")
        structured_data = extracted_data.get("structured_data", {})
        if structured_data:
            st.json(structured_data)
        else:
            st.write("No structured data found.")

    with tab4:
        st.header("Extracted Main Content")
        st.text_area(
            label="Full extracted text from the page",
            value=extracted_data.get('main_content', 'No content extracted.'),
            height=500,
            key=f"main_content_{key_prefix}"
        )
    
    with tab5:
        st.header("Export")
        # In multi-URL mode, the main export buttons are outside the expander.
        # This prevents clutter. We can still offer it inside if needed.
        if not is_multi:
            add_export_buttons(results)

    with tab6:
        st.header("Content Classification")
        classification = ai_analysis.get("classification", {})
        
        st.write("**Primary Category:**")
        st.info(classification.get("primary_category", "N/A"))

        st.write("**Specific Page Type:**")
        st.info(classification.get("specific_page_type", "N/A"))

        st.write("**Industry and Niche:**")
        st.info(classification.get("industry_and_niche", "N/A"))

        st.write("**Content Intent:**")
        st.info(classification.get("content_intent", "N/A"))

        st.write("**Likely Business Model:**")
        st.info(classification.get("business_model", "N/A"))

if __name__ == "__main__":
    main()


