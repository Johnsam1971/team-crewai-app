<<<<<<< HEAD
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
=======
import os
import sys
import io
import re
from pathlib import Path
import markdown
import streamlit as st
from docx import Document
from docx.shared import Pt
from xhtml2pdf import pisa

# -----------------------------------------------------------------------------
# 動態添加路徑：解決深層目錄 crew.py 模組導入問題
# -----------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
CREWS_DIR = BASE_DIR / "src" / "international_trade_legal_document_automation" / "crews"
SRC_DIR = BASE_DIR / "src"

if str(CREWS_DIR) not in sys.path:
    sys.path.insert(0, str(CREWS_DIR))
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

try:
    from crew import run_flow
except ImportError:
    from international_trade_legal_document_automation.crews.crew import run_flow

# 金鑰注入
if "OPENROUTER_API_KEY" in st.secrets:
    os.environ["OPENROUTER_API_KEY"] = st.secrets["OPENROUTER_API_KEY"]

st.set_page_config(page_title="國際貿易法律文件 AI 自動生成系統", page_icon="⚖️", layout="wide")

# -----------------------------------------------------------------------------
# 高級 Markdown 轉 Word / PDF 工具函數
# -----------------------------------------------------------------------------
def md_to_docx(md_text: str) -> bytes:
    doc = Document()
    style = doc.styles['Normal']
    style.font.name = 'Arial'
    style.font.size = Pt(10)

    lines = md_text.split('\n')
    in_table = False
    table_data = []

    def flush_table(data):
        if not data:
            return
        clean_rows = []
        for r in data:
            cells = [c.strip() for c in r.split('|')[1:-1]]
            if cells and not all(re.match(r'^-+$', c.replace(':', '')) for c in cells if c):
                clean_rows.append(cells)
        
        if not clean_rows:
            return

        cols_count = max(len(r) for r in clean_rows)
        t = doc.add_table(rows=len(clean_rows), cols=cols_count)
        t.style = 'Table Grid'
        for r_idx, row in enumerate(clean_rows):
            for c_idx, val in enumerate(row):
                if c_idx < cols_count:
                    cell = t.cell(r_idx, c_idx)
                    cell.text = val
                    if r_idx == 0:
                        for p in cell.paragraphs:
                            for run in p.runs:
                                run.bold = True

    for line in lines:
        line_str = line.strip()
        
        if line_str.startswith('|') and line_str.endswith('|'):
            in_table = True
            table_data.append(line_str)
            continue
        else:
            if in_table:
                flush_table(table_data)
                table_data = []
                in_table = False

        if not line_str:
            doc.add_paragraph('')
            continue

        if line_str.startswith('# '):
            doc.add_heading(line_str[2:], level=1)
        elif line_str.startswith('## '):
            doc.add_heading(line_str[3:], level=2)
        elif line_str.startswith('### '):
            doc.add_heading(line_str[4:], level=3)
        elif line_str in ['---', '***']:
            p = doc.add_paragraph()
            p.add_run('─' * 50)
        elif line_str.startswith('- ') or line_str.startswith('* '):
            p = doc.add_paragraph(style='List Bullet')
            _add_formatted_text(p, line_str[2:])
        elif re.match(r'^\d+\. ', line_str):
            p = doc.add_paragraph(style='List Number')
            _add_formatted_text(p, re.sub(r'^\d+\. ', '', line_str))
        else:
            p = doc.add_paragraph()
            _add_formatted_text(p, line_str)

    if in_table:
        flush_table(table_data)

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.getvalue()

def _add_formatted_text(paragraph, text):
    parts = re.split(r'(\*\*[^*]+\*\*)', text)
    for part in parts:
        if part.startswith('**') and part.endswith('**'):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        else:
            paragraph.add_run(part)

def md_to_pdf(md_text: str) -> bytes:
    html_content = markdown.markdown(md_text, extensions=['tables', 'fenced_code'])
    styled_html = f"""
    <html>
    <head>
    <meta charset="utf-8">
    <style>
        body {{ font-family: Helvetica, Arial, sans-serif; font-size: 10pt; line-height: 1.4; margin: 20px; }}
        h1 {{ color: #1a365d; font-size: 16pt; border-bottom: 1px solid #ccc; }}
        h2 {{ color: #2b6cb0; font-size: 13pt; margin-top: 15px; }}
        h3 {{ color: #2d3748; font-size: 11pt; }}
        table {{ border-collapse: collapse; width: 100%; margin: 10px 0; }}
        th, td {{ border: 1px solid #dddddd; text-align: left; padding: 6px; font-size: 9pt; }}
        th {{ background-color: #f2f2f2; }}
    </style>
    </head>
    <body>
        {html_content}
    </body>
    </html>
    """
    buf = io.BytesIO()
    pisa.CreatePDF(styled_html, dest=buf)
    buf.seek(0)
    return buf.getvalue()

def show_download_buttons(md_text: str, filename_prefix: str = "trade_document"):
    col1, col2, col3 = st.columns(3)
    with col1:
        st.download_button("⬇️ 下載 Markdown (.md)", data=md_text.encode('utf-8'), file_name=f"{filename_prefix}.md", mime="text/markdown")
    with col2:
        docx_bytes = md_to_docx(md_text)
        st.download_button("⬇️ 下載 Word (.docx)", data=docx_bytes, file_name=f"{filename_prefix}.docx", mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    with col3:
        pdf_bytes = md_to_pdf(md_text)
        st.download_button("⬇️ 下載 PDF (.pdf)", data=pdf_bytes, file_name=f"{filename_prefix}.pdf", mime="application/pdf")

# -----------------------------------------------------------------------------
# Streamlit 表單 UI 介面（含完整詳細輸入提示 Tooltips）
# -----------------------------------------------------------------------------
st.title("⚖️ 國際貿易法律文件 AI 自動生成系統")
st.markdown("填寫下方交易資訊，系統將自動調用 CrewAI + OpenRouter (Gemini 3.5 Flash-Lite) 生成完全無佔位符且具備雙語對照的正式文件、風險建議及進口商（買家）信用風險評估報告。")

DOC_TYPES_MAP = {
    "Sales Contract (銷售合約)": "Sales Contract",
    "Commercial Invoice (商業發票)": "Commercial Invoice",
    "Packing List (裝箱單)": "Packing List",
    "Certificate of Origin (產地證明書)": "Certificate of Origin",
    "LC Application (信用狀申請書)": "LC Application",
    "Bill of Lading (提單)": "Bill of Lading",
    "Inspection Certificate (檢驗證書)": "Inspection Certificate",
    "Other (其他)": "Other"
}

with st.form("trade_form"):
    st.header("1. 基本合約資訊與文件類型")
    c1, c2, c3, c4 = st.columns(4)
    selected_doc_label = c1.selectbox(
        "文件類型*", 
        list(DOC_TYPES_MAP.keys()),
        help="Select the type of trade document to generate. Enter exactly one of: Sales Contract | Commercial Invoice | Packing List | Certificate of Origin | LC Application | Bill of Lading | Inspection Certificate | Other"
    )
    document_type = DOC_TYPES_MAP[selected_doc_label]
    
    contract_no = c2.text_input(
        "合約編號*", 
        "GeoTextile-VIP1230-2026", 
        placeholder="例如: GeoTextile-VIP1230-2026",
        help="Contract or reference number. Example: GeoTextile-VIP1230-2026 | SC-2026-001"
    )
    contract_date = c3.text_input(
        "簽署日期*", 
        "2026-10-08", 
        placeholder="格式: YYYY-MM-DD",
        help="Contract signing date. Format: YYYY-MM-DD. Example: 2026-10-08"
    )
    effective_date = c4.text_input(
        "生效日期*", 
        "2026-10-08", 
        placeholder="格式: YYYY-MM-DD",
        help="Contract effective date. Format: YYYY-MM-DD. Example: 2026-10-08"
    )

    c5, c6 = st.columns(2)
    target_import_country = c5.text_input(
        "目標進口國*", 
        "United States", 
        placeholder="例如: United States",
        help="Country where goods will be imported. Examples: United States | Germany | Japan | Australia | United Kingdom | France | Canada"
    )
    hs_code = c6.text_input(
        "HS Code*", 
        "5603.93.00", 
        placeholder="例如: 5603.93.00",
        help="Harmonized System Code for customs classification. Examples: 8471.30 | 6203.42 | 9403.20 | 8516.60 (enter full HS code including dots)"
    )

    st.header("2. 出口商 (Exporter / Seller) 資料")
    e1, e2 = st.columns(2)
    exporter_company_name = e1.text_input(
        "出口商公司名稱*", 
        "Plantech Industries PTE Ltd", 
        placeholder="例如: Plantech Industries PTE Ltd",
        help="Full legal registered company name of exporter. Example: ABC Manufacturing Ltd. | Plantech Industries PTE Ltd"
    )
    exporter_address = e2.text_input(
        "出口商地址*", 
        "10 Anson Road #26-04, International Plaza, Singapore", 
        placeholder="例如: 10 Anson Road...",
        help="Full registered address including street, city, country. Example: 123 Industrial Road, Shenzhen, Guangdong, China 518000"
    )
    e3, e4 = st.columns(2)
    exporter_reg_no = e3.text_input(
        "出口商註冊號", 
        "201812345M", 
        placeholder="例如: 201812345M",
        help="Company registration or business license number. Example: 91440300MA5DXXXX00 | 201812345M"
    )
    exporter_tax_id = e4.text_input(
        "出口商稅號", 
        "GST-987654321", 
        placeholder="例如: GST-987654321",
        help="Tax identification / VAT / GST number. Example: 91440300MA5DXXXX00 | GB123456789 | GST-987654321"
    )
    e5, e6, e7 = st.columns(3)
    exporter_contact_title = e5.text_input(
        "出口商聯絡人職稱", 
        "Sales Director", 
        placeholder="例如: Sales Director",
        help="Contact person title and full name. Example: Mr. John Smith | Ms. Mary Chan | Sales Director"
    )
    exporter_contact_name = e6.text_input(
        "出口商聯絡人姓名", 
        "John Doe", 
        placeholder="例如: John Doe",
        help="Contact person name. Example: John Smith | David Wong"
    )
    exporter_phone = e7.text_input(
        "出口商電話", 
        "+65 6123 4567", 
        placeholder="例如: +65 6123 4567",
        help="Contact phone with country code. Example: +86-755-12345678 | +852-21234567 | +1-213-5551234"
    )
    e8, e9, e10 = st.columns(3)
    exporter_email = e8.text_input(
        "出口商 Email", 
        "export@plantech.com", 
        placeholder="例如: export@plantech.com",
        help="Contact email address. Example: john.smith@abcmfg.com | export@plantech.com"
    )
    exporter_auth_rep = e9.text_input(
        "出口授權代表姓名", 
        "Johnson", 
        placeholder="例如: Johnson",
        help="Full name of authorized signatory. Example: John Smith | Johnson"
    )
    exporter_auth_rep_title = e10.text_input(
        "出口授權代表職稱", 
        "CEO", 
        placeholder="例如: CEO",
        help="Title of authorized signatory. Example: General Manager | Director | CEO"
    )

    st.header("3. 進口商 (Importer / Buyer) 資料")
    i1, i2 = st.columns(2)
    importer_company_name = i1.text_input(
        "進口商公司名稱*", 
        "American Hospitality Properties REIT, Inc.", 
        placeholder="例如: American Hospitality Properties REIT, Inc.",
        help="Full legal registered company name of importer. Example: XYZ Trading Inc. | American Hospitality Properties REIT, Inc."
    )
    importer_address = i2.text_input(
        "進口商地址*", 
        "14643 Dallas Parkway, Suite 970, Dallas, TX 75254, United States", 
        placeholder="例如: 14643 Dallas Parkway...",
        help="Full registered address including street, city, country. Example: 456 Commerce Street, Los Angeles, CA 90001, USA"
    )
    i3, i4 = st.columns(2)
    importer_reg_no = i3.text_input(
        "進口商註冊號", 
        "7010469", 
        placeholder="例如: 7010469",
        help="Company registration or importer identification number. Example: US-EIN-12-3456789 | DE-HRB-123456 | 7010469"
    )
    importer_tax_id = i4.text_input(
        "進口商稅號", 
        "83-2386947", 
        placeholder="例如: 83-2386947",
        help="Tax identification / VAT/GST / importer number. Example: 12-3456789 | DE123456789 | AU12345678 | 83-2386947"
    )
    i5, i6, i7 = st.columns(3)
    importer_contact_title = i5.text_input(
        "進口商聯絡人職稱", 
        "Procurement Manager", 
        placeholder="例如: Procurement Manager",
        help="Contact person title and full name. Example: Mr. Robert Lee | Ms. Sarah Johnson | Purchasing Manager"
    )
    importer_contact_name = i6.text_input(
        "進口商聯絡人姓名", 
        "Robert Lee", 
        placeholder="例如: Robert Lee",
        help="Contact person name. Example: Robert Lee | Tom Brown"
    )
    importer_phone = i7.text_input(
        "進口商電話", 
        "+1-214-7502967", 
        placeholder="例如: +1-214-7502967",
        help="Contact phone with country code. Example: +1-213-5559876 | +49-30-12345678"
    )
    i8, i9, i10 = st.columns(3)
    importer_email = i8.text_input(
        "進口商 Email", 
        "john.dave@phoenixamericanhospitality.com", 
        placeholder="例如: john.dave@...",
        help="Contact email address. Example: robert.lee@xyztrading.com"
    )
    importer_auth_rep = i9.text_input(
        "進口授權代表姓名", 
        "Joe Reardon", 
        placeholder="例如: Joe Reardon",
        help="Full name of authorized signatory. Example: Robert Lee | Joe Reardon"
    )
    importer_auth_rep_title = i10.text_input(
        "進口授權代表職稱", 
        "Director", 
        placeholder="例如: Director",
        help="Title of authorized signatory. Example: President | Purchasing Manager | Director"
    )

    st.header("4. 商品細節")
    p1, p2, p3 = st.columns(3)
    product_name = p1.text_input(
        "商品名稱*", 
        "GeoTextile VIP1230", 
        placeholder="例如: GeoTextile VIP1230",
        help="Full product name and model/type. Example: Wireless Bluetooth Headphones Model BT-500 | GeoTextile VIP1230"
    )
    product_qty = p2.number_input(
        "數量*", 
        value=100000,
        help="Quantity and unit of measure. Example: 500 PCS | 1000 UNITS | 200 SETS | 50 CARTONS (Enter integer number)"
    )
    currency = p3.selectbox(
        "幣別*", 
        ["USD", "EUR", "GBP", "JPY", "AUD", "CAD", "CNY", "HKD", "SGD"],
        help="Transaction currency. Enter exactly: USD | EUR | GBP | JPY | AUD | CAD | CNY | HKD | SGD"
    )
    p4, p5 = st.columns(2)
    unit_price = p4.number_input(
        "單價*", 
        value=2.50,
        help="Unit price (numbers only, currency stated separately). Example: 45.00 | 128.50 | 350.00"
    )
    total_price = p5.number_input(
        "總價*", 
        value=250000.0,
        help="Total contract price (numbers only, currency stated separately). Example: 22500.00 | 64250.00 | 250000.00"
    )
    product_description = st.text_area(
        "商品描述*", 
        "200-meter, 70 g/m², black, nonwoven geotextile jumbo rolls, packed ten (10) rolls per carton.", 
        placeholder="例如: 200-meter nonwoven geotextile rolls",
        help="Detailed product description for customs and commercial documents. Example: Wireless stereo headphones with active noise cancellation, Bluetooth 5.0"
    )
    product_specs = st.text_input(
        "產品規格", 
        "Width: 2m; Length: 200m; Density: 70g/m²; Color: Black", 
        placeholder="例如: Width: 2m; Length: 200m",
        help="Technical specifications, materials, dimensions, grade. Example: Material: ABS plastic + aluminum; Weight: 280g; Color: Black"
    )
    product_packaging = st.text_input(
        "包裝方式", 
        "10 rolls per export-standard carton, 10,000 cartons total", 
        placeholder="例如: 10 rolls per export carton",
        help="Packaging details. Example: 10 PCS per carton, export standard carton 40x30x25cm, total 50 cartons"
    )

    st.header("5. 運輸與支付條件")
    t1, t2, t3 = st.columns(3)
    place_of_production = t1.text_input(
        "生產地/裝運港*", 
        "Hai Phong Port, Vietnam", 
        placeholder="例如: Hai Phong Port, Vietnam",
        help="Country or city where goods are manufactured. Examples: CHINA | VIETNAM | TAIWAN | HONG KONG | THAILAND | MALAYSIA"
    )
    port_of_discharge = t2.text_input(
        "卸貨港/目的港*", 
        "Port of Los Angeles, USA", 
        placeholder="例如: Port of Los Angeles, USA",
        help="Port where goods will be unloaded at destination. Examples: Los Angeles | Hamburg | Yokohama | Rotterdam | Sydney | New York"
    )
    incoterm = t3.text_input(
        "Incoterms 條款*", 
        "FOB Hai Phong Port Incoterms 2020", 
        placeholder="例如: FOB Hai Phong Port Incoterms 2020",
        help="Incoterm rule, version and named place. Example: FOB Shenzhen Incoterms 2020 | CIF Los Angeles Incoterms 2020"
    )
    t4, t5 = st.columns(2)
    production_date = t4.text_input(
        "預計生產日", 
        "2026-11-01", 
        placeholder="格式: YYYY-MM-DD",
        help="Estimated production completion date. Format: YYYY-MM-DD or YYYY-MM. Example: 2025-05-31 | 2026-11-01"
    )
    delivery_date = t5.text_input(
        "預計裝運/交貨日", 
        "2026-12-01", 
        placeholder="格式: YYYY-MM-DD",
        help="Estimated delivery or shipment date. Format: YYYY-MM-DD or YYYY-MM. Example: 2025-06-30 | 2026-12-01"
    )
    m1, m2 = st.columns(2)
    payment_method = m1.text_input(
        "付款方式*", 
        "T/T 30% deposit, 70% before shipment", 
        placeholder="例如: T/T 30% deposit",
        help="Payment method and terms. Example: T/T 30% deposit, 70% before shipment | Irrevocable LC at sight"
    )
    payment_timing = m2.text_input(
        "付款時機", 
        "30% Deposit upon signing, 70% T/T before shipment", 
        placeholder="例如: 30% Deposit upon signing",
        help="Payment schedule and due dates. Example: 30% deposit within 7 days of contract signing, 70% balance before shipment"
    )
    bank_details = st.text_input(
        "銀行帳戶資料", 
        "DBS Bank Singapore, A/C: 123-456789-0, SWIFT: DBSSSGSG", 
        placeholder="例如: DBS Bank Singapore...",
        help="Beneficiary bank name, account number, SWIFT code. Example: Bank of China, Shenzhen Branch; A/C: 1234567890; SWIFT: BKCHCNBJ"
    )
    w1, w2, w3 = st.columns(3)
    warranty_period = w1.text_input(
        "保固期", 
        "12 months from delivery date", 
        placeholder="例如: 12 months",
        help="Product warranty period. Example: 12 months from date of delivery | 2 years from date of manufacture"
    )
    governing_law = w2.text_input(
        "準據法", 
        "Laws of Hong Kong", 
        placeholder="例如: Laws of Hong Kong",
        help="Governing law for the contract. Example: Laws of Hong Kong | Laws of England and Wales"
    )
    dispute_resolution = w3.text_input(
        "爭議解決機制", 
        "Arbitration under HKIAC Administered Arbitration Rules", 
        placeholder="例如: HKIAC Arbitration",
        help="Dispute resolution method, institution and seat. Example: Arbitration under HKIAC Rules, seat Hong Kong"
    )
    partial_shipment = st.selectbox(
        "是否允許分批裝運/轉運", 
        ["Allowed", "Not Allowed"], 
        help="Whether partial shipment and transshipment are permitted. Example: Partial shipment allowed, transshipment not allowed"
    )

    submitted = st.form_submit_button("🚀 開始生成法律文件與信用風險報告", type="primary")

# -----------------------------------------------------------------------------
# 執行 CrewAI 生成與展示
# -----------------------------------------------------------------------------
if submitted:
    inputs = {
        "document_type": document_type,
        "contract_no": contract_no,
        "contract_date": str(contract_date),
        "effective_date": str(effective_date),
        "target_import_country": target_import_country,
        "hs_code": hs_code,
        "place_of_production": place_of_production,
        "port_of_discharge": port_of_discharge,
        "exporter_company_name": exporter_company_name,
        "exporter_address": exporter_address,
        "exporter_reg_no": exporter_reg_no,
        "exporter_tax_id": exporter_tax_id,
        "exporter_contact_title": exporter_contact_title,
        "exporter_contact_name": exporter_contact_name,
        "exporter_phone": exporter_phone,
        "exporter_email": exporter_email,
        "exporter_auth_rep": exporter_auth_rep,
        "exporter_auth_rep_title": exporter_auth_rep_title,
        "importer_company_name": importer_company_name,
        "importer_address": importer_address,
        "importer_reg_no": importer_reg_no,
        "importer_tax_id": importer_tax_id,
        "importer_contact_title": importer_contact_title,
        "importer_contact_name": importer_contact_name,
        "importer_phone": importer_phone,
        "importer_email": importer_email,
        "importer_auth_rep": importer_auth_rep,
        "importer_auth_rep_title": importer_auth_rep_title,
        "product_name": product_name,
        "product_description": product_description,
        "product_qty": str(product_qty),
        "unit_price": str(unit_price),
        "total_price": str(total_price),
        "currency": currency,
        "product_specs": product_specs,
        "product_packaging": product_packaging,
        "incoterm": incoterm,
        "payment_method": payment_method,
        "payment_timing": payment_timing,
        "bank_details": bank_details,
        "warranty_period": warranty_period,
        "governing_law": governing_law,
        "dispute_resolution": dispute_resolution,
        "partial_shipment": partial_shipment,
        "delivery_date": str(delivery_date),
        "production_date": str(production_date),
    }

    with st.spinner("OpenRouter (Gemini 3.5 Flash-Lite) 正在進行關務法規搜查、進口商 (買家) 信用盡職調查，並編撰全雙語法律文件與風險報告..."):
        try:
            result_text = run_flow(inputs)
            st.session_state.result = result_text
            st.success("文件與買家信用風險報告生成成功！已自動合併為一份全中英雙語對照文件。")
        except Exception as e:
            st.error(f"生成過程發生錯誤: {str(e)}")

if "result" in st.session_state and st.session_state.result:
    st.markdown("---")
    st.subheader("📄 生成文件預覽 (含合約正文 + 風險建議 + 進口商信用風險評估)")
    st.markdown(st.session_state.result)

    st.markdown("---")
    st.subheader("📥 下載完整文件")
    show_download_buttons(
        md_text=st.session_state.result,
        filename_prefix=f"{contract_no}_Complete_Report"
    )
>>>>>>> 7c05ee26adfa9885b41888753f68c791b2fc59efimport os
import sys
import io
import re
from pathlib import Path
import markdown
import streamlit as st
from docx import Document
from docx.shared import Pt
from xhtml2pdf import pisa

# -----------------------------------------------------------------------------
# 動態添加路徑：解決深層目錄 crew.py 模組導入問題
# -----------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
CREWS_DIR = BASE_DIR / "src" / "international_trade_legal_document_automation" / "crews"
SRC_DIR = BASE_DIR / "src"

for p in (CREWS_DIR, SRC_DIR):
    if p.exists() and str(p) not in sys.path:
        sys.path.insert(0, str(p))

try:
    from crew import run_flow
except ImportError:
    from international_trade_legal_document_automation.crews.crew import run_flow

# 金鑰注入（優先從 Streamlit Secrets 讀取，其次環境變數）
openrouter_api_key = st.secrets.get("OPENROUTER_API_KEY") or os.getenv("OPENROUTER_API_KEY")
if openrouter_api_key:
    os.environ["OPENROUTER_API_KEY"] = openrouter_api_key
    os.environ["OPENAI_API_KEY"] = openrouter_api_key
    os.environ["OPENAI_API_BASE"] = "https://openrouter.ai/api/v1"

st.set_page_config(
    page_title="國際貿易法律文件 AI 自動生成系統",
    page_icon="⚖️",
    layout="wide",
)

if not openrouter_api_key:
    st.error("⚠️ 未設定 OPENROUTER_API_KEY，請至 Streamlit App Settings -> Secrets 設定後再重新啟動。")
    st.stop()

# -----------------------------------------------------------------------------
# 高級 Markdown 轉 Word / PDF 工具函數
# -----------------------------------------------------------------------------
def md_to_docx(md_text: str) -> bytes:
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Arial"
    style.font.size = Pt(10)

    lines = md_text.split("\n")
    in_table = False
    table_data = []

    def flush_table(data):
        if not data:
            return
        clean_rows = []
        for r in data:
            cells = [c.strip() for c in r.split("|")[1:-1]]
            if cells and not all(re.match(r"^-+$", c.replace(":", "")) for c in cells if c):
                clean_rows.append(cells)

        if not clean_rows:
            return

        cols_count = max(len(r) for r in clean_rows)
        t = doc.add_table(rows=len(clean_rows), cols=cols_count)
        t.style = "Table Grid"
        for r_idx, row in enumerate(clean_rows):
            for c_idx, val in enumerate(row):
                if c_idx < cols_count:
                    cell = t.cell(r_idx, c_idx)
                    cell.text = val
                    if r_idx == 0:
                        for p in cell.paragraphs:
                            for run in p.runs:
                                run.bold = True

    for line in lines:
        line_str = line.strip()

        if line_str.startswith("|") and line_str.endswith("|"):
            in_table = True
            table_data.append(line_str)
            continue
        if in_table:
            flush_table(table_data)
            table_data = []
            in_table = False

        if not line_str:
            doc.add_paragraph("")
            continue

        if line_str.startswith("# "):
            doc.add_heading(line_str[2:], level=1)
        elif line_str.startswith("## "):
            doc.add_heading(line_str[3:], level=2)
        elif line_str.startswith("### "):
            doc.add_heading(line_str[4:], level=3)
        elif line_str in ["---", "***"]:
            p = doc.add_paragraph()
            p.add_run("─" * 50)
        elif line_str.startswith("- ") or line_str.startswith("* "):
            p = doc.add_paragraph(style="List Bullet")
            _add_formatted_text(p, line_str[2:])
        elif re.match(r"^\d+\. ", line_str):
            p = doc.add_paragraph(style="List Number")
            _add_formatted_text(p, re.sub(r"^\d+\. ", "", line_str))
        else:
            p = doc.add_paragraph()
            _add_formatted_text(p, line_str)

    if in_table:
        flush_table(table_data)

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.getvalue()


def _add_formatted_text(paragraph, text):
    parts = re.split(r"(\*\*[^*]+\*\*)", text)
    for part in parts:
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        else:
            paragraph.add_run(part)


def md_to_pdf(md_text: str) -> bytes:
    html_content = markdown.markdown(md_text, extensions=["tables", "fenced_code"])
    styled_html = f"""
    <html>
    <head>
    <meta charset="utf-8">
    <style>
        body {{ font-family: Helvetica, Arial, sans-serif; font-size: 10pt; line-height: 1.4; margin: 20px; }}
        h1 {{ color: #1a365d; font-size: 16pt; border-bottom: 1px solid #ccc; }}
        h2 {{ color: #2b6cb0; font-size: 13pt; margin-top: 15px; }}
        h3 {{ color: #2d3748; font-size: 11pt; }}
        table {{ border-collapse: collapse; width: 100%; margin: 10px 0; }}
        th, td {{ border: 1px solid #dddddd; text-align: left; padding: 6px; font-size: 9pt; }}
        th {{ background-color: #f2f2f2; }}
    </style>
    </head>
    <body>
        {html_content}
    </body>
    </html>
    """
    buf = io.BytesIO()
    pisa.CreatePDF(styled_html, dest=buf)
    buf.seek(0)
    return buf.getvalue()


def show_download_buttons(md_text: str, filename_prefix: str = "trade_document"):
    col1, col2, col3 = st.columns(3)
    with col1:
        st.download_button(
            "⬇️ 下載 Markdown (.md)",
            data=md_text.encode("utf-8"),
            file_name=f"{filename_prefix}.md",
            mime="text/markdown",
        )
    with col2:
        docx_bytes = md_to_docx(md_text)
        st.download_button(
            "⬇️ 下載 Word (.docx)",
            data=docx_bytes,
            file_name=f"{filename_prefix}.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
    with col3:
        pdf_bytes = md_to_pdf(md_text)
        st.download_button(
            "⬇️ 下載 PDF (.pdf)",
            data=pdf_bytes,
            file_name=f"{filename_prefix}.pdf",
            mime="application/pdf",
        )


# -----------------------------------------------------------------------------
# Streamlit 表單 UI 介面（含完整詳細輸入提示 Tooltips）
# -----------------------------------------------------------------------------
st.title("⚖️ 國際貿易法律文件 AI 自動生成系統")
st.markdown(
    "填寫下方交易資訊，系統將自動調用 CrewAI + OpenRouter (Gemini 3.5 Flash-Lite) "
    "生成完全無佔位符且具備雙語對照的正式文件、風險建議及進口商（買家）信用風險評估報告。"
)

DOC_TYPES_MAP = {
    "Sales Contract (銷售合約)": "Sales Contract",
    "Commercial Invoice (商業發票)": "Commercial Invoice",
    "Packing List (裝箱單)": "Packing List",
    "Certificate of Origin (產地證明書)": "Certificate of Origin",
    "LC Application (信用狀申請書)": "LC Application",
    "Bill of Lading (提單)": "Bill of Lading",
    "Inspection Certificate (檢驗證書)": "Inspection Certificate",
    "Other (其他)": "Other",
}

with st.form("trade_form"):
    st.header("1. 基本合約資訊與文件類型")
    c1, c2, c3, c4 = st.columns(4)
    selected_doc_label = c1.selectbox(
        "文件類型*",
        list(DOC_TYPES_MAP.keys()),
        help=(
            "Select the type of trade document to generate. Enter exactly one of: "
            "Sales Contract | Commercial Invoice | Packing List | Certificate of Origin | "
            "LC Application | Bill of Lading | Inspection Certificate | Other"
        ),
    )
    document_type = DOC_TYPES_MAP[selected_doc_label]

    contract_no = c2.text_input(
        "合約編號*",
        "GeoTextile-VIP1230-2026",
        placeholder="例如: GeoTextile-VIP1230-2026",
        help="Contract or reference number. Example: GeoTextile-VIP1230-2026 | SC-2026-001",
    )
    contract_date = c3.text_input(
        "簽署日期*",
        "2026-10-08",
        placeholder="格式: YYYY-MM-DD",
        help="Contract signing date. Format: YYYY-MM-DD. Example: 2026-10-08",
    )
    effective_date = c4.text_input(
        "生效日期*",
        "2026-10-08",
        placeholder="格式: YYYY-MM-DD",
        help="Contract effective date. Format: YYYY-MM-DD. Example: 2026-10-08",
    )

    c5, c6 = st.columns(2)
    target_import_country = c5.text_input(
        "目標進口國*",
        "United States",
        placeholder="例如: United States",
        help="Country where goods will be imported. Examples: United States | Germany | Japan | Australia | United Kingdom | France | Canada",
    )
    hs_code = c6.text_input(
        "HS Code*",
        "5603.93.00",
        placeholder="例如: 5603.93.00",
        help="Harmonized System Code for customs classification. Examples: 8471.30 | 6203.42 | 9403.20 | 8516.60",
    )

    st.header("2. 出口商 (Exporter / Seller) 資料")
    e1, e2 = st.columns(2)
    exporter_company_name = e1.text_input(
        "出口商公司名稱*",
        "Plantech Industries PTE Ltd",
        placeholder="例如: Plantech Industries PTE Ltd",
        help="Full legal registered company name of exporter.",
    )
    exporter_address = e2.text_input(
        "出口商地址*",
        "10 Anson Road #26-04, International Plaza, Singapore",
        placeholder="例如: 10 Anson Road...",
        help="Full registered address including street, city, country.",
    )
    e3, e4 = st.columns(2)
    exporter_reg_no = e3.text_input(
        "出口商註冊號",
        "201812345M",
        placeholder="例如: 201812345M",
        help="Company registration or business license number.",
    )
    exporter_tax_id = e4.text_input(
        "出口商稅號",
        "GST-987654321",
        placeholder="例如: GST-987654321",
        help="Tax identification / VAT / GST number.",
    )
    e5, e6, e7 = st.columns(3)
    exporter_contact_title = e5.text_input("出口商聯絡人職稱", "Sales Director", placeholder="例如: Sales Director")
    exporter_contact_name = e6.text_input("出口商聯絡人姓名", "John Doe", placeholder="例如: John Doe")
    exporter_phone = e7.text_input("出口商電話", "+65 6123 4567", placeholder="例如: +65 6123 4567")
    e8, e9, e10 = st.columns(3)
    exporter_email = e8.text_input("出口商 Email", "export@plantech.com", placeholder="例如: export@plantech.com")
    exporter_auth_rep = e9.text_input("出口授權代表姓名", "Johnson", placeholder="例如: Johnson")
    exporter_auth_rep_title = e10.text_input("出口授權代表職稱", "CEO", placeholder="例如: CEO")

    st.header("3. 進口商 (Importer / Buyer) 資料")
    i1, i2 = st.columns(2)
    importer_company_name = i1.text_input(
        "進口商公司名稱*",
        "American Hospitality Properties REIT, Inc.",
        placeholder="例如: American Hospitality Properties REIT, Inc.",
    )
    importer_address = i2.text_input(
        "進口商地址*",
        "14643 Dallas Parkway, Suite 970, Dallas, TX 75254, United States",
        placeholder="例如: 14643 Dallas Parkway...",
    )
    i3, i4 = st.columns(2)
    importer_reg_no = i3.text_input("進口商註冊號", "7010469", placeholder="例如: 7010469")
    importer_tax_id = i4.text_input("進口商稅號", "83-2386947", placeholder="例如: 83-2386947")
    i5, i6, i7 = st.columns(3)
    importer_contact_title = i5.text_input("進口商聯絡人職稱", "Procurement Manager", placeholder="例如: Procurement Manager")
    importer_contact_name = i6.text_input("進口商聯絡人姓名", "Robert Lee", placeholder="例如: Robert Lee")
    importer_phone = i7.text_input("進口商電話", "+1-214-7502967", placeholder="例如: +1-214-7502967")
    i8, i9, i10 = st.columns(3)
    importer_email = i8.text_input("進口商 Email", "john.dave@phoenixamericanhospitality.com", placeholder="例如: john.dave@...")
    importer_auth_rep = i9.text_input("進口授權代表姓名", "Joe Reardon", placeholder="例如: Joe Reardon")
    importer_auth_rep_title = i10.text_input("進口授權代表職稱", "Director", placeholder="例如: Director")

    st.header("4. 商品細節")
    p1, p2, p3 = st.columns(3)
    product_name = p1.text_input("商品名稱*", "GeoTextile VIP1230", placeholder="例如: GeoTextile VIP1230")
    product_qty = p2.number_input("數量*", value=100000)
    currency = p3.selectbox("幣別*", ["USD", "EUR", "GBP", "JPY", "AUD", "CAD", "CNY", "HKD", "SGD"])
    p4, p5 = st.columns(2)
    unit_price = p4.number_input("單價*", value=2.50)
    total_price = p5.number_input("總價*", value=250000.0)
    product_description = st.text_area(
        "商品描述*",
        "200-meter, 70 g/m², black, nonwoven geotextile jumbo rolls, packed ten (10) rolls per carton.",
        placeholder="例如: 200-meter nonwoven geotextile rolls",
    )
    product_specs = st.text_input(
        "產品規格",
        "Width: 2m; Length: 200m; Density: 70g/m²; Color: Black",
        placeholder="例如: Width: 2m; Length: 200m",
    )
    product_packaging = st.text_input(
        "包裝方式",
        "10 rolls per export-standard carton, 10,000 cartons total",
        placeholder="例如: 10 rolls per export carton",
    )

    st.header("5. 運輸與支付條件")
    t1, t2, t3 = st.columns(3)
    place_of_production = t1.text_input("生產地/裝運港*", "Hai Phong Port, Vietnam", placeholder="例如: Hai Phong Port, Vietnam")
    port_of_discharge = t2.text_input("卸貨港/目的港*", "Port of Los Angeles, USA", placeholder="例如: Port of Los Angeles, USA")
    incoterm = t3.text_input("Incoterms 條款*", "FOB Hai Phong Port Incoterms 2020", placeholder="例如: FOB Hai Phong Port Incoterms 2020")
    t4, t5 = st.columns(2)
    production_date = t4.text_input("預計生產日", "2026-11-01", placeholder="格式: YYYY-MM-DD")
    delivery_date = t5.text_input("預計裝運/交貨日", "2026-12-01", placeholder="格式: YYYY-MM-DD")
    m1, m2 = st.columns(2)
    payment_method = m1.text_input("付款方式*", "T/T 30% deposit, 70% before shipment", placeholder="例如: T/T 30% deposit")
    payment_timing = m2.text_input("付款時機", "30% Deposit upon signing, 70% T/T before shipment", placeholder="例如: 30% Deposit upon signing")
    bank_details = st.text_input(
        "銀行帳戶資料",
        "DBS Bank Singapore, A/C: 123-456789-0, SWIFT: DBSSSGSG",
        placeholder="例如: DBS Bank Singapore...",
    )
    w1, w2, w3 = st.columns(3)
    warranty_period = w1.text_input("保固期", "12 months from delivery date", placeholder="例如: 12 months")
    governing_law = w2.text_input("準據法", "Laws of Hong Kong", placeholder="例如: Laws of Hong Kong")
    dispute_resolution = w3.text_input(
        "爭議解決機制",
        "Arbitration under HKIAC Administered Arbitration Rules",
        placeholder="例如: HKIAC Arbitration",
    )
    partial_shipment = st.selectbox("是否允許分批裝運/轉運", ["Allowed", "Not Allowed"])

    submitted = st.form_submit_button("🚀 開始生成法律文件與信用風險報告", type="primary")

# -----------------------------------------------------------------------------
# 執行 CrewAI 生成與展示
# -----------------------------------------------------------------------------
if submitted:
    inputs = {
        "document_type": document_type,
        "contract_no": contract_no,
        "contract_date": str(contract_date),
        "effective_date": str(effective_date),
        "target_import_country": target_import_country,
        "hs_code": hs_code,
        "place_of_production": place_of_production,
        "port_of_discharge": port_of_discharge,
        "exporter_company_name": exporter_company_name,
        "exporter_address": exporter_address,
        "exporter_reg_no": exporter_reg_no,
        "exporter_tax_id": exporter_tax_id,
        "exporter_contact_title": exporter_contact_title,
        "exporter_contact_name": exporter_contact_name,
        "exporter_phone": exporter_phone,
        "exporter_email": exporter_email,
        "exporter_auth_rep": exporter_auth_rep,
        "exporter_auth_rep_title": exporter_auth_rep_title,
        "importer_company_name": importer_company_name,
        "importer_address": importer_address,
        "importer_reg_no": importer_reg_no,
        "importer_tax_id": importer_tax_id,
        "importer_contact_title": importer_contact_title,
        "importer_contact_name": importer_contact_name,
        "importer_phone": importer_phone,
        "importer_email": importer_email,
        "importer_auth_rep": importer_auth_rep,
        "importer_auth_rep_title": importer_auth_rep_title,
        "product_name": product_name,
        "product_description": product_description,
        "product_qty": str(product_qty),
        "unit_price": str(unit_price),
        "total_price": str(total_price),
        "currency": currency,
        "product_specs": product_specs,
        "product_packaging": product_packaging,
        "incoterm": incoterm,
        "payment_method": payment_method,
        "payment_timing": payment_timing,
        "bank_details": bank_details,
        "warranty_period": warranty_period,
        "governing_law": governing_law,
        "dispute_resolution": dispute_resolution,
        "partial_shipment": partial_shipment,
        "delivery_date": str(delivery_date),
        "production_date": str(production_date),
    }

    with st.spinner(
        "OpenRouter (Gemini 3.5 Flash-Lite) 正在進行關務法規搜查、進口商 (買家) 信用盡職調查，"
        "並編撰全雙語法律文件與風險報告..."
    ):
        try:
            result_text = run_flow(inputs)
            st.session_state.result = result_text
            st.success("文件與買家信用風險報告生成成功！已自動合併為一份全中英雙語對照文件。")
        except Exception as e:
            st.error(f"生成過程發生錯誤: {str(e)}")

if "result" in st.session_state and st.session_state.result:
    st.markdown("---")
    st.subheader("📄 生成文件預覽 (含合約正文 + 風險建議 + 進口商信用風險評估)")
    st.markdown(st.session_state.result)

    st.markdown("---")
    st.subheader("📥 下載完整文件")
    show_download_buttons(
        md_text=st.session_state.result,
        filename_prefix=f"{contract_no}_Complete_Report",
    )

