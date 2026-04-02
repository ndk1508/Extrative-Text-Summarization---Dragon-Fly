import streamlit as st
import nltk
import re
import heapq
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from collections import Counter

# --- 1. CẤU HÌNH TRANG (PHẢI ĐẶT ĐẦU TIÊN) ---
st.set_page_config(page_title="Advanced Text Summarizer", page_icon="📝", layout="wide")

# --- 2. TẢI DỮ LIỆU NLTK ---
@st.cache_resource
def download_nltk_data():
    nltk.download('punkt')
    nltk.download('stopwords')
    nltk.download('punkt_tab')

download_nltk_data()

class LocalSummarizer:
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))

    def get_keywords(self, text, n=10):
        # Lấy từ khóa quan trọng
        words = [w.lower() for w in word_tokenize(text) if w.isalnum() and w.lower() not in self.stop_words]
        return Counter(words).most_common(n)

    def summarize(self, text, num_sentences):
        sentences = sent_tokenize(text)
        if len(sentences) <= num_sentences: return text
        
        clean_text = re.sub(r'\[[0-9]*\]', ' ', text)
        words = word_tokenize(clean_text.lower())
        
        word_frequencies = {}
        for word in words:
            if word.isalnum() and word not in self.stop_words:
                word_frequencies[word] = word_frequencies.get(word, 0) + 1
        
        if not word_frequencies: return "Văn bản không đủ dữ liệu."
        
        max_freq = max(word_frequencies.values())
        for word in word_frequencies:
            word_frequencies[word] = word_frequencies[word] / max_freq
            
        sent_scores = {}
        for sent in sentences:
            for word in word_tokenize(sent.lower()):
                if word in word_frequencies:
                    sent_scores[sent] = sent_scores.get(sent, 0) + word_frequencies[word]
        
        summary_sentences = heapq.nlargest(num_sentences, sent_scores, key=sent_scores.get)
        return ' '.join(summary_sentences)

def main():
    # Tiêu đề chính
    st.title("📊 English Text Summarizer & Analyzer")
    # KHÔNG CÒN DÒNG CHỮ (Hệ thống chạy 100%...) Ở ĐÂY NỮA

    # --- THANH BÊN (SIDEBAR) ---
    st.sidebar.header("📁 Dữ liệu đầu vào")
    uploaded_file = st.sidebar.file_uploader("Tải file văn bản (.txt)", type=['txt'])
    
    st.sidebar.header("⚙️ Cấu hình tóm tắt")
    num_sent = st.sidebar.slider("Số lượng câu muốn giữ lại:", 1, 15, 5)
    
    # --- KHU VỰC NHẬP LIỆU ---
    input_text = ""
    if uploaded_file is not None:
        input_text = uploaded_file.read().decode("utf-8")
        st.success("Đã tải văn bản từ file thành công!")
    else:
        input_text = st.text_area("Dán văn bản tiếng Anh vào đây:", height=250, placeholder="Paste your English text here...")

    if input_text:
        # Thống kê chỉ số
        words_list = [w for w in word_tokenize(input_text) if w.isalnum()]
        sentences_list = sent_tokenize(input_text)
        paragraphs = [p for p in input_text.split('\n\n') if p.strip() != ""]
        lines = [l for l in input_text.split('\n') if l.strip() != ""]
        
        st.subheader("📝 Thống kê chi tiết")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Số Chữ (Words)", len(words_list))
        c2.metric("Số Câu (Sentences)", len(sentences_list))
        c3.metric("Số Đoạn (Paragraphs)", len(paragraphs))
        c4.metric("Số Dòng (Lines)", len(lines))

        st.divider()

        # Hiển thị Kết quả và Từ khóa
        col_res, col_key = st.columns([2, 1])
        summarizer = LocalSummarizer()
        
        with col_res:
            st.write("### ✨ Kết quả tóm tắt")
            if st.button("Bắt đầu tóm tắt", type="primary", use_container_width=True):
                with st.spinner("Đang tính toán..."):
                    summary = summarizer.summarize(input_text, num_sent)
                    st.success(summary)
                    
                    # Tính tỷ lệ rút gọn
                    summary_words = len([w for w in word_tokenize(summary) if w.isalnum()])
                    reduction = 100 - (summary_words/len(words_list)*100) if len(words_list) > 0 else 0
                    st.info(f"Đã rút gọn được {reduction:.1f}% nội dung.")
                    st.download_button("📩 Tải bản tóm tắt (.txt)", summary, file_name="summary.txt")
        
        with col_key:
            st.write("### 🔑 Từ khóa quan trọng")
            keywords = summarizer.get_keywords(input_text)
            # Hiển thị từ khóa dưới dạng thẻ màu sắc
            key_html = ""
            for word, freq in keywords:
                key_html += f'<span style="background-color: #e8f0fe; color: #1a73e8; padding: 6px 15px; border-radius: 20px; margin: 5px; display: inline-block; border: 1px solid #1a73e8; font-weight: 500; font-size: 14px;">{word} ({freq})</span>'
            st.markdown(key_html, unsafe_allow_html=True)

if __name__ == "__main__":
    main()