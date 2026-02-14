import streamlit as st
import google.generativeai as genai

# [필수 규칙 1] API 키 보안 설정
genai.configure(api_key=st.secrets["GEMINI_API_KEY"])

# 페이지 설정
st.set_page_config(page_title="Gemini 2.5 Pro Ultra", page_icon="🚀", layout="wide")

# --- UI 세팅 ---
st.title("🚀 Gemini 2.5 All-in-One")
st.caption("스트리밍, 파일 분석, 실시간 검색 기능이 통합된 버전입니다.")

# 세션 상태 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- 사이드바 설정 영역 ---
with st.sidebar:
    st.header("⚙️ 설정 및 도구")
    
    # [기능 1] 시스템 프롬프트 (AI 성격 설정)
    system_instruction = st.selectbox(
        "AI 페르소나 설정",
        ["친절하고 전문적인 어시스턴트", "코드 리뷰 전문가", "데이터 분석가", "창의적인 요약가","엄청난 악동","미친 사람"]
    )
    
    # [기능 2] 실시간 구글 검색 활성화 (Grounding)
    use_google_search = st.checkbox("실시간 구글 검색 사용", value=False)
    
    st.divider()
    
    # [기능 3] 멀티모달 파일 업로드
    st.header("📂 파일 업로드")
    uploaded_file = st.file_uploader(
        "이미지, PDF, TXT 분석", 
        type=["png", "jpg", "jpeg", "pdf", "txt"]
    )
    
    if uploaded_file:
        st.success(f"파일 준비됨: {uploaded_file.name}")
        if uploaded_file.type.startswith("image"):
            st.image(uploaded_file, use_container_width=True)

    if st.button("대화 기록 초기화"):
        st.session_state.messages = []
        st.rerun()

# --- 메인 채팅 화면 ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- 채팅 로직 ---
if prompt := st.chat_input("무엇이든 물어보세요..."):
    
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # [기능 4] 도구(Tools) 및 모델 설정
    tools = []
    if use_google_search:
        tools.append({"google_search_retrieval": {}}) # 실시간 검색 도구 추가

    # [필수 규칙 3] 모델 호출
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        tools=tools,
        system_instruction=system_instruction
    )
    
    with st.chat_message("assistant"):
        try:
            # 입력 페이로드 구성
            content_payload = [prompt]
            if uploaded_file:
                file_data = uploaded_file.read()
                content_payload.append({"mime_type": uploaded_file.type, "data": file_data})

            # [기능 5] 답변 스트리밍 구현
            response_placeholder = st.empty()
            full_response = ""
            
            # 스트리밍 호출
            response = model.generate_content(content_payload, stream=True)
            
            for chunk in response:
                if chunk.text:
                    full_response += chunk.text
                    response_placeholder.markdown(full_response + "▌") # 타이핑 효과
            
            response_placeholder.markdown(full_response) # 최종 텍스트 고정
            
            # 대화 기록 저장
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            
        except Exception as e:
            st.error(f"오류가 발생했습니다: {e}")
            st.info("Tip: gemini-2.5-flash 모델이 현재 사용 가능한지 확인해 주세요.")