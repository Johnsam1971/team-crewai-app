import streamlit as st
import os
from crewai import Agent, Crew, Process, Task
from langchain_openai import ChatOpenAI

# 頁面標題與佈局
st.set_page_config(page_title="團隊 AI 助手 (CrewAI)", page_icon="🤖", layout="wide")
st.title("🤖 團隊 AI 協作助手 (CrewAI)")
st.caption("Powered by OpenRouter & Streamlit")

# 讀取 OpenRouter API Key (從 Streamlit Secrets 取得)
openrouter_api_key = st.secrets.get("OPENROUTER_API_KEY") or os.getenv("OPENROUTER_API_KEY")

if not openrouter_api_key:
    st.error("⚠️ 未設定 OpenRouter API Key，請至 Streamlit App Settings 設定 Secrets。")
    st.stop()

# 初始化基於 OpenRouter 的 LLM
# 可依需求替換為: anthropic/claude-3.5-sonnet, deepseek/deepseek-r1, openai/gpt-4o-mini 等
llm = ChatOpenAI(
    model_name="openai/gpt-4o-mini",  # 或使用 "anthropic/claude-3.5-sonnet"
    openai_api_key=openrouter_api_key,
    openai_api_base="https://openrouter.ai/api/v1",
    default_headers={
        "HTTP-Referer": "https://streamlit.io",  # OpenRouter 統計用
        "X-Title": "CrewAI Team App"
    }
)

# 使用者輸入區域
with st.form("crew_form"):
    topic_input = st.text_input("請輸入研究主題 / 任務指令：", placeholder="例如：2026 年 AI 科技趨勢簡報重點")
    submitted = st.form_submit_button("🚀 啟動 CrewAI 執行任務", use_container_width=True)

if submitted and topic_input:
    with st.spinner("🤖 Agent 團隊正在協作執行中，請稍候..."):
        try:
            # 1. 定義 Agent
            researcher = Agent(
                role='高級研究員',
                goal=f'針對「{topic_input}」進行深入研究與資料收集',
                backstory='你是一位經驗豐富的行業分析師，擅長歸納重點與尋找關鍵數據。',
                verbose=True,
                allow_delegation=False,
                llm=llm
            )

            writer = Agent(
                role='資深內容編輯',
                goal=f'將研究結果整理成結構清晰、專業的摘要報告',
                backstory='你是一位專業的科技文案與內容編輯，擅長將複雜資料轉化為易讀的點列報告。',
                verbose=True,
                allow_delegation=False,
                llm=llm
            )

            # 2. 定義 Task
            task1 = Task(
                description=f'深入分析主題：{topic_input}。整理出 3 至 5 個核心趨勢或重要洞察。',
                expected_output='包含核心趨勢與重點分析的詳細報告草稿。',
                agent=researcher
            )

            task2 = Task(
                description='根據研究員的結果，整理並撰寫一份最終的團隊報告，包含引言、核心重點與結論。',
                expected_output='Markdown 格式的最終團隊簡報摘要。',
                agent=writer
            )

            # 3. 組成 Crew 並執行
            crew = Crew(
                agents=[researcher, writer],
                tasks=[task1, task2],
                process=Process.sequential
            )

            result = crew.kickoff()

            # 4. 呈現結果
            st.success("✅ 任務執行完成！")
            st.markdown("### 📝 執行成果")
            st.markdown(result.raw)

            # 提供下載按鈕
            st.download_button(
                label="📥 下載 Markdown 報告",
                data=result.raw,
                file_name=f"crewai_report_{topic_input}.md",
                mime="text/markdown"
            )

        except Exception as e:
            st.error(f"❌ 執行過程中發生錯誤：{str(e)}")