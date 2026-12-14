# -*- coding: utf-8 -*-
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------
# 頁面基本設定
# ---------------------------------------------------------
st.set_page_config(
    page_title="咖啡連鎖門市營運決策與大數據期末報告",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 資料夾設定（優先讀取 C:\coffee_project，若與 app.py 同目錄也可自動讀取）
DEFAULT_DATA_DIR = r"C:\coffee_project"
LOCAL_DIR = os.path.dirname(os.path.abspath(__file__))

def resolve_data_dir():
    if os.path.exists(DEFAULT_DATA_DIR) and any(f.endswith(".csv") for f in os.listdir(DEFAULT_DATA_DIR)):
        return DEFAULT_DATA_DIR
    return LOCAL_DIR

DATA_DIR = resolve_data_dir()

@st.cache_data
def load_csv(filename, folder=DATA_DIR, index_col=None):
    path = os.path.join(folder, filename)
    if not os.path.exists(path):
        # 備援：檢查 C:\output
        alt_path = os.path.join(r"C:\output", filename)
        if os.path.exists(alt_path):
            path = alt_path
        else:
            return None
    for enc in ["utf-8-sig", "utf-8", "cp950"]:
        try:
            return pd.read_csv(path, encoding=enc, index_col=index_col)
        except Exception:
            continue
    return None

# ---------------------------------------------------------
# 側邊欄導覽（對應期末報告 10 分鐘簡報架構）
# ---------------------------------------------------------
with st.sidebar:
    st.title("☕ 營運決策與大數據")
    st.caption("期末小組報告互動簡報系統")
    st.divider()
    page = st.radio(
        "簡報章節導覽",
        [
            "1. 資料分析過程介紹",
            "2. 資料分析結果展示",
            "3. 具體營運建議",
            "4. 小組分工與簡報時程",
        ],
    )
    st.divider()
    st.markdown(f"**資料讀取路徑：**\n`{DATA_DIR}`")
    st.info("💡 簡報提示：每組報告約 10 分鐘，可依側邊欄順序切換章節並直接互動篩選圖表。")

# ---------------------------------------------------------
# 第一章：資料分析過程介紹（著重於面臨問題與解決方案）
# ---------------------------------------------------------
if page == "1. 資料分析過程介紹":
    st.title("1️⃣ 資料分析過程介紹：問題與解決方案")
    st.markdown("本專案整合交易明細、顧客會員、世代定義、門市規模與商品主檔，建立完整的咖啡連鎖店營運診斷流程。")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("核心交易明細", "~50,000 筆", "sales receipts.csv")
    col2.metric("註冊會員主檔", "2,000+ 人", "customer.csv")
    col3.metric("主力營業門市", "3, 5, 8 號店", "sales_outlet.csv")
    col4.metric("分析維度構面", "6 大構面", "客群/坪效/商品/購物籃/時段/損耗")

    st.divider()
    st.subheader("🛠️ 分析流程與面臨問題之解決方案")

    problems_data = [
        {
            "分析階段": "1. 多表關聯與非會員保留",
            "面臨問題": "交易明細包含大量未綁定會員之散客，若直接 Inner Join 會遺失過半營收紀錄；且需同時串接顧客出生年對應世代。",
            "解決方案": "採用 Left Join 以 sales receipts 為主表保留全體交易，透過 isin(member_ids) 區分「已綁定會員」與「未綁定／非會員」，並以 birth_year 串接 generations 表。",
        },
        {
            "分析階段": "2. 欄位型態與缺失值清洗",
            "面臨問題": "門市代號 home_store 預設為數字易被誤判為連續數值；部分商品促銷旗標 promo_item_yn 或杯型規格分散在名稱文字中。",
            "解決方案": "將門市代號統一轉為字串類別；撰寫規則解析器從商品名稱與單位自動萃取大杯 (Lg) 與一般杯 (Rg)，並由 product.csv 補齊促銷旗標。",
        },
        {
            "分析階段": "3. 門市坪效與目標口徑對齊",
            "面臨問題": "各門市營業面積（平方英尺）與商圈特性不同，單看總營收無法衡量空間營運效率，且需與業績目標表比對達成率。",
            "解決方案": "串接 sales_outlet.csv 與 sales targets.csv，建立「每平方英尺營收（坪效）」、「平均每單金額」與「目標達成率 (%)」標準化指標。",
        },
        {
            "分析階段": "4. 從探索分析到互動簡報部署",
            "面臨問題": "原始 Jupyter / Spyder 腳本產出大量靜態圖表，簡報時不易即時切換維度與檢視明細數據。",
            "解決方案": "將核心統計結果匯出為結構化 CSV 摘要檔，並以 Streamlit + Plotly 建置可即時互動、篩選與展示的網頁報告系統。",
        },
    ]
    st.dataframe(pd.DataFrame(problems_data), use_container_width=True, hide_index=True)

    st.subheader("🔄 資料管線架構（Data Pipeline）")
    st.markdown(
        """
        1. **原始資料層**：讀取 `sales receipts.csv`、`customer.csv`、`generations.csv`、`sales_outlet.csv`、`product.csv`、`pastry inventory.csv`、`sales targets.csv`。
        2. **清洗與特徵工程層**：計算基準日（2019-04-30）顧客年齡與 10 年年齡層、標記會員狀態、萃取杯型（Lg/Rg）、拆解交易小時與星期節奏。
        3. **聚合輸出層**：匯出各構面彙總表至 `C:\coffee_project\`（`summary_*.csv`、`01_*.csv` ~ `06b_*.csv`）。
        4. **視覺化簡報層**：由 Streamlit 動態載入摘要表並繪製互動式圖表。
        """
    )

# ---------------------------------------------------------
# 第二章：資料分析結果展示
# ---------------------------------------------------------
elif page == "2. 資料分析結果展示":
    st.title("2️⃣ 資料分析結果展示")

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "👥 顧客與會員結構",
        "🏪 門市規模與坪效",
        "☕ 品類與熱銷排行",
        "🧺 購物籃與杯型偏好",
        "⏰ 營運時間節奏",
        "🎯 促銷、報廢與目標達成",
    ])

    # --- Tab 1: 顧客與會員結構 ---
    with tab1:
        st.subheader("會員 vs. 非會員貢獻與客群結構")
        df_mem_ratio = load_csv("summary_member_ratio.csv")
        df_age = load_csv("summary_age_sales.csv")
        df_gen = load_csv("summary_generation_sales.csv")
        df_pivot_sa = load_csv("pivot_store_age_sales.csv")

        c1, c2 = st.columns(2)
        with c1:
            if df_mem_ratio is not None:
                st.markdown("**會員綁定狀態消費佔比**")
                st.dataframe(df_mem_ratio, use_container_width=True, hide_index=True)
                id_col = df_mem_ratio.columns[0]
                if "金額佔比(%)" in df_mem_ratio.columns:
                    fig = px.pie(
                        df_mem_ratio,
                        names=id_col,
                        values="金額佔比(%)",
                        title="總銷售金額佔比（會員 vs. 非會員）",
                        hole=0.4,
                        color_discrete_sequence=["#2A9D8F", "#E9C46A"],
                    )
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("尚未偵測到 `summary_member_ratio.csv`，請確認已匯出至資料夾。")

        with c2:
            if df_gen is not None:
                st.markdown("**各世代消費表現**")
                st.dataframe(df_gen, use_container_width=True, hide_index=True)
                gen_col = df_gen.columns[0]
                if "總消費金額" in df_gen.columns:
                    fig = px.bar(
                        df_gen,
                        x=gen_col,
                        y="總消費金額",
                        text_auto=".2s",
                        title="各世代總消費金額分布",
                        color="平均客單價" if "平均客單價" in df_gen.columns else None,
                        color_continuous_scale="Teal",
                    )
                    st.plotly_chart(fig, use_container_width=True)

        c3, c4 = st.columns(2)
        with c3:
            if df_age is not None:
                st.markdown("**各年齡層（10年區隔）消費表現**")
                age_col = df_age.columns[0]
                fig = px.bar(
                    df_age,
                    x=age_col,
                    y="總消費金額",
                    title="各年齡層總消費金額",
                    color_discrete_sequence=["#4C72B0"],
                )
                st.plotly_chart(fig, use_container_width=True)
        with c4:
            if df_pivot_sa is not None:
                st.markdown("**主力門市（3, 5, 8）× 年齡層消費結構**")
                idx_col = df_pivot_sa.columns[0]
                melted = df_pivot_sa.melt(id_vars=[idx_col], var_name="門市代號", value_name="總消費金額")
                fig = px.bar(
                    melted,
                    x=idx_col,
                    y="總消費金額",
                    color="門市代號",
                    barmode="stack",
                    title="主力門市各年齡層消費金額堆疊圖",
                )
                st.plotly_chart(fig, use_container_width=True)

    # --- Tab 2: 門市規模與坪效 ---
    with tab2:
        st.subheader("各營業門市面積、商圈與坪效表現")
        df_store = load_csv("summary_store_size_sales.csv")
        if df_store is not None:
            st.dataframe(df_store, use_container_width=True, hide_index=True)
            c1, c2 = st.columns(2)
            df_store["門市標籤"] = (
                "門市 " + df_store["sales_outlet_id"].astype(str) + " (" + df_store["Neighorhood"].astype(str) + ")"
            )
            with c1:
                fig1 = px.bar(
                    df_store,
                    x="門市標籤",
                    y="總銷售金額",
                    text_auto=".2s",
                    title="各營業門市總銷售金額",
                    color="store_square_feet",
                    color_continuous_scale="Blues",
                )
                st.plotly_chart(fig1, use_container_width=True)
            with c2:
                fig2 = px.bar(
                    df_store,
                    x="門市標籤",
                    y="每平方英尺營收",
                    text_auto=".2f",
                    title="各營業門市「每平方英尺營收（坪效）」",
                    color_discrete_sequence=["#2A9D8F"],
                )
                st.plotly_chart(fig2, use_container_width=True)
        else:
            st.warning("找不到 `summary_store_size_sales.csv`。")

    # --- Tab 3: 品類與熱銷排行 ---
    with tab3:
        st.subheader("商品品類貢獻與 TOP 10 熱銷榜單")
        df_cat = load_csv("01_category_structure.csv")
        df_top_rev = load_csv("02_top10_revenue.csv")
        df_top_qty = load_csv("02_top10_quantity.csv")

        if df_cat is not None:
            cat_col = df_cat.columns[0]
            c1, c2 = st.columns([1.2, 1])
            with c1:
                st.dataframe(df_cat, use_container_width=True, hide_index=True)
            with c2:
                fig = go.Figure(data=[
                    go.Bar(name="營收佔比(%)", x=df_cat[cat_col], y=df_cat["營收佔比(%)"], marker_color="#2A9D8F"),
                    go.Bar(name="銷量佔比(%)", x=df_cat[cat_col], y=df_cat["銷量佔比(%)"], marker_color="#4C72B0"),
                ])
                fig.update_layout(barmode="group", title="各品類營收佔比 vs. 銷量佔比（%）")
                st.plotly_chart(fig, use_container_width=True)

        c3, c4 = st.columns(2)
        with c3:
            st.markdown("**🏆 營收冠軍 TOP 10（高貢獻單品）**")
            if df_top_rev is not None:
                st.dataframe(df_top_rev, use_container_width=True, hide_index=True)
        with c4:
            st.markdown("**🔥 銷量冠軍 TOP 10（高週轉單品）**")
            if df_top_qty is not None:
                st.dataframe(df_top_qty, use_container_width=True, hide_index=True)

    # --- Tab 4: 購物籃與杯型偏好 ---
    with tab4:
        st.subheader("跨品類購物籃關聯分析 & 杯型（Lg vs. Rg）點單偏好")
        df_basket = load_csv("03_basket_category_pairs.csv")
        df_cup = load_csv("04_cup_preference_summary.csv")
        df_cup_cat = load_csv("04_cup_by_category_pct.csv")

        if df_basket is not None:
            st.markdown("**🧺 跨品類購物籃組合關聯（支持度、條件機率與提升度 Lift）**")
            st.dataframe(df_basket.head(10), use_container_width=True, hide_index=True)

        c1, c2 = st.columns(2)
        with c1:
            if df_cup is not None:
                st.markdown("**🥤 杯型整體點單偏好**")
                st.dataframe(df_cup, use_container_width=True, hide_index=True)
                cup_col = df_cup.columns[0]
                if "營收佔比(%)" in df_cup.columns:
                    fig = px.pie(
                        df_cup,
                        names=cup_col,
                        values="營收佔比(%)",
                        title="各杯型營收佔比",
                        color_discrete_sequence=["#2A9D8F", "#4C72B0", "#BDBDBD"],
                    )
                    st.plotly_chart(fig, use_container_width=True)
        with c2:
            if df_cup_cat is not None:
                st.markdown("**📊 各品類杯型銷量佔比（%）**")
                idx_c = df_cup_cat.columns[0]
                melted_cup = df_cup_cat.melt(id_vars=[idx_c], var_name="杯型", value_name="銷量佔比(%)")
                fig = px.bar(
                    melted_cup,
                    x="銷量佔比(%)",
                    y=idx_c,
                    color="杯型",
                    orientation="h",
                    barmode="stack",
                    title="各品類大杯 (Lg) vs. 一般杯 (Rg) 結構",
                    color_discrete_sequence=["#2A9D8F", "#4C72B0", "#BDBDBD"],
                )
                st.plotly_chart(fig, use_container_width=True)

    # --- Tab 5: 營運時間節奏 ---
    with tab5:
        st.subheader("小時營運尖峰與星期平假日節奏")
        df_hour = load_csv("05a_hourly_rhythm.csv")
        df_week = load_csv("05b_weekly_rhythm.csv")

        c1, c2 = st.columns(2)
        with c1:
            if df_hour is not None:
                h_col = df_hour.columns[0]
                fig = px.bar(
                    df_hour,
                    x=h_col,
                    y="營收",
                    title="全館各小時（Hour）營收節奏",
                    color="訂單數" if "訂單數" in df_hour.columns else None,
                    color_continuous_scale="OrRd",
                )
                st.plotly_chart(fig, use_container_width=True)
                st.info("📌 觀察重點：上午 7:00–10:00 為早安通勤核心尖峰；另僅 5 號門市在凌晨 1:00–5:00 出現交易紀錄。")
        with c2:
            if df_week is not None:
                w_col = df_week.columns[0]
                fig = px.bar(
                    df_week,
                    x=w_col,
                    y="營收",
                    color="day_type" if "day_type" in df_week.columns else None,
                    title="各星期（平日 vs. 週末）營收節奏",
                    color_discrete_map={"平日": "#4C72B0", "週末": "#E76F51"},
                )
                st.plotly_chart(fig, use_container_width=True)
                st.dataframe(df_week, use_container_width=True, hide_index=True)

    # --- Tab 6: 促銷、報廢與目標達成 ---
    with tab6:
        st.subheader("促銷旗標貢獻、糕點報廢損耗與門市目標達成率")
        df_promo = load_csv("06a_promo_structure.csv")
        df_promo_cat = load_csv("06b_promo_by_category_pct.csv")
        df_target = load_csv("summary_sales_target_achievement.csv")

        # 內建從 Console 驗證之糕點報廢率前 5 高基準（若資料夾有匯出對應檔也會優先讀取）
        df_waste = load_csv("summary_pastry_waste.csv")
        if df_waste is None:
            df_waste = pd.DataFrame([
                {"product_id": 72, "start_of_day": 2976, "quantity_sold": 840, "waste": 2140, "整體報廢率(%)": 71.91},
                {"product_id": 73, "start_of_day": 1080, "quantity_sold": 480, "waste": 600, "整體報廢率(%)": 55.56},
                {"product_id": 70, "start_of_day": 1098, "quantity_sold": 502, "waste": 596, "整體報廢率(%)": 54.28},
                {"product_id": 71, "start_of_day": 1098, "quantity_sold": 519, "waste": 579, "整體報廢率(%)": 52.73},
                {"product_id": 69, "start_of_day": 1134, "quantity_sold": 513, "waste": 585, "整體報廢率(%)": 51.59},
            ])

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**🎯 各門市業績目標達成率比對**")
            if df_target is not None:
                st.dataframe(df_target, use_container_width=True, hide_index=True)
                fig = px.bar(
                    df_target,
                    x=df_target["門市代號"].astype(str),
                    y="目標達成率(%)",
                    color="達成狀態",
                    text_auto=".2f",
                    title="各門市目標達成率（%）",
                    color_discrete_map={"已達標": "#2A9D8F", "未達標": "#E76F51"},
                )
                fig.add_hline(y=100, line_dash="dash", line_color="red", annotation_text="100% 達標線")
                st.plotly_chart(fig, use_container_width=True)

        with c2:
            st.markdown("**🥐 糕點品項報廢率排行（損耗痛點）**")
            st.dataframe(df_waste, use_container_width=True, hide_index=True)
            fig_w = px.bar(
                df_waste.head(10),
                x=df_waste.head(10)["product_id"].astype(str),
                y="整體報廢率(%)",
                text_auto=".2f",
                title="高報廢率糕點品項（Product ID）",
                color_discrete_sequence=["#E76F51"],
            )
            st.plotly_chart(fig_w, use_container_width=True)

        if df_promo is not None:
            st.markdown("**🏷️ 促銷品項（promo_item_yn）整體銷售結構**")
            st.dataframe(df_promo, use_container_width=True, hide_index=True)

# ---------------------------------------------------------
# 第三章：具體營運建議
# ---------------------------------------------------------
elif page == "3. 具體營運建議":
    st.title("3️⃣ 數據驅動之具體營運建議")
    st.markdown("根據上述六大維度分析結果，針對**損耗控制、業績達標、客單提升與時段排班**提出四項可落地執行的行動方案：")

    recs = [
        {
            "優先級": "🔴 P0 最高優先（止血降損）",
            "策略主題": "糕點動態備貨機制與「晚間惜食組合」促銷",
            "數據依據": "糕點品項報廢率普遍偏高，前五大品項報廢率皆超過 51%（最高 Product 72 達 71.91%，期初備貨 2,976 份僅售出 840 份）。",
            "具體執行方案": "1. 依「門市 × 星期」歷史銷量下修期初備貨量 25%–35%，改採上午與午後兩批次補貨。\n2. 針對下午 16:00 後未售出糕點，推出「購買任一大杯咖啡 + 糕點現折 / 半價」組合，利用購物籃共現效應消化庫存。",
            "預期效益": "預估可降低 20%–30% 糕點報廢成本，同時拉高多品類併買訂單比例。",
        },
        {
            "優先級": "🟠 P1 重點追趕（營收達標）",
            "策略主題": "門市 3 與門市 5 業績補強與坪效優化",
            "數據依據": "目前僅門市 8 達成業績目標（102.12%，超額 $1,649.60）；門市 3（97.20%，差額 -$2,222.99）與門市 5（94.03%，差額 -$4,878.11）尚未達標。",
            "具體執行方案": "1. 門市 3 距離達標僅差約 2.8%，可針對其主力年齡層於晨間通勤時段推「快速取餐加購」衝刺客單價。\n2. 門市 5 檢視空間坪效與熱銷單品陳列，將高貢獻 TOP 10 飲品置於點餐視覺焦點。",
            "預期效益": "推動三家主力門市全數跨越 100% 業績達標線。",
        },
        {
            "優先級": "🟡 P2 客單成長（會員與升杯）",
            "策略主題": "未綁定散客入會引導與「大杯 (Lg) 升級」話術",
            "數據依據": "未綁定／非會員仍佔相當比例交易明細，且部分品類（如茶飲與特調）大杯 (Lg) 滲透率仍有成長空間。",
            "具體執行方案": "1. 結帳掃碼即贈「首次綁定升杯券」，將一次性散客轉化為可追蹤之會員資產。\n2. 點餐時預設推薦大杯 (Lg) 規格（加價幅度小、毛利貢獻高）。",
            "預期效益": "提升會員回購頻率與平均每單金額（AOV）。",
        },
        {
            "優先級": "🟢 P3 營運精實（排班優化）",
            "策略主題": "門市 5 凌晨時段（1:00–5:00）營運模式檢討",
            "數據依據": "時段節奏分析顯示，僅 5 號門市在凌晨 1:00–5:00 出現零星交易紀錄，其餘門市集中於日間至晚間時段。",
            "具體執行方案": "1. 盤點門市 5 凌晨時段實際營收是否足以覆蓋大夜人力與水電成本。\n2. 若屬夜班剛性需求，改採「精簡菜單（僅供應高毛利現煮咖啡與常溫品）」並縮減為單人值班；若效益不符則調整營業時間。",
            "預期效益": "優化門市人力工時配置，提高單小時產出效率。",
        },
    ]

    for r in recs:
        with st.expander(f"{r['優先級']} ｜ {r['策略主題']}", expanded=True):
            c1, c2 = st.columns([1, 1.4])
            with c1:
                st.markdown(f"**📊 數據依據：**\n{r['數據依據']}")
                st.success(f"**📈 預期效益：** {r['預期效益']}")
            with c2:
                st.markdown(f"**🚀 具體執行方案：**\n{r['具體執行方案']}")

# ---------------------------------------------------------
# 第四章：小組分工與簡報時程
# ---------------------------------------------------------
elif page == "4. 小組分工與簡報時程":
    st.title("4️⃣ 小組分工與 10 分鐘簡報規劃")
    st.markdown("以下為本組期末專題分工表與報告時間分配（請於繳交前填入實際組員姓名與學號）：")

    team_df = pd.DataFrame([
        {
            "組別角色": "組長 / 專案統籌",
            "組員姓名與學號": "（請填入姓名 / 學號）",
            "負責工作項目": "資料架構設計、多表關聯清洗（顧客/世代/門市）、報告開場與營運建議總結",
            "簡報負責段落": "第 1 部分 & 第 3 部分（約 3.5 分鐘）",
        },
        {
            "組別角色": "組員 A / 客群與門市分析",
            "組員姓名與學號": "（請填入姓名 / 學號）",
            "負責工作項目": "會員 vs. 非會員消費分析、年齡層與世代結構、門市面積坪效與目標達成率",
            "簡報負責段落": "第 2 部分前半（約 2.5 分鐘）",
        },
        {
            "組別角色": "組員 B / 商品與購物籃分析",
            "組員姓名與學號": "（請填入姓名 / 學號）",
            "負責工作項目": "品類貢獻度、TOP 10 營收/銷量榜單、購物籃 Lift 關聯規則、杯型 (Lg/Rg) 偏好",
            "簡報負責段落": "第 2 部分中段（約 2 分鐘）",
        },
        {
            "組別角色": "組員 C / 時段與網站整合",
            "組員姓名與學號": "（請填入姓名 / 學號）",
            "負責工作項目": "小時與星期營運節奏、促銷與糕點報廢率分析、Streamlit 互動網站建置與打包",
            "簡報負責段落": "第 2 部分後半 & 第 4 部分（約 2 分鐘）",
        },
    ])
    st.dataframe(team_df, use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("⏱️ 10 分鐘小組報告時間配速表")
    timeline_df = pd.DataFrame([
        {"時間區間": "00:00 – 01:30 (1.5 分鐘)", "報告章節": "1. 資料分析過程介紹", "展示重點": "說明 6 張資料表整合邏輯、非會員保留與清洗解決方案"},
        {"時間區間": "01:30 – 07:00 (5.5 分鐘)", "報告章節": "2. 資料分析結果展示", "展示重點": "切換 6 大分頁展示客群、坪效、熱銷商品、購物籃、尖峰時段與報廢/達標率"},
        {"時間區間": "07:00 – 09:15 (2.25 分鐘)", "報告章節": "3. 具體營運建議", "展示重點": "聚焦糕點 71.9% 報廢率改善、門市 3 & 5 追趕目標、散客轉化與升杯策略"},
        {"時間區間": "09:15 – 10:00 (0.75 分鐘)", "報告章節": "4. 小組分工與結語", "展示重點": "說明團隊協作分工與系統架構"},
    ])
    st.table(timeline_df)
