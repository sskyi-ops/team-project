import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
import plotly.express as px

# 1. 페이지 기본 설정
st.set_page_config(
    page_title="부산 공영주차장 정기권 비교 & 탐색",
    caption="담당: 이현수(행정학과)",
    page_icon="🅿️",
    layout="wide"
)


# 2. 기본 샘플 데이터 (CSV 업로드 전 미리보기용)
def get_sample_data():
    data = [
        {"주차장명": "부산역 선상주차장", "자치구": "동구", "급지": "1급지", "주차구획수": 340, "월정기권_주간": 150000, "월정기권_전일": 200000,
         "운영구분": "노외", "위도": 35.1152, "경도": 129.0422, "비고": "KTX 이용객 및 상업지역 인접"},
        {"주차장명": "서면복개천 공영주차장", "자치구": "부산진구", "급지": "1급지", "주차구획수": 210, "월정기권_주간": 140000, "월정기권_전일": 180000,
         "운영구분": "노상", "위도": 35.1558, "경도": 129.0595, "비고": "서면 중심상권, 대기 인원 많음"},
        {"주차장명": "부산대역 남측 공영주차장", "자치구": "금정구", "급지": "2급지", "주차구획수": 120, "월정기권_주간": 80000, "월정기권_전일": 110000,
         "운영구분": "노외", "위도": 35.2296, "경도": 129.0893, "비고": "지하철 1호선 환승 연계 가능"},
        {"주차장명": "장전역 공영주차장", "자치구": "금정구", "급지": "3급지", "주차구획수": 85, "월정기권_주간": 60000, "월정기권_전일": 80000, "운영구분": "노외",
         "위도": 35.2381, "경도": 129.0881, "비고": "주거지 및 역세권 인접"},
        {"주차장명": "해운대광장 공영주차장", "자치구": "해운대구", "급지": "1급지", "주차구획수": 195, "월정기권_주간": 130000, "월정기권_전일": 170000,
         "운영구분": "노외", "위도": 35.1601, "경도": 129.1603, "비고": "해수욕장 인접, 성수기 제한 가능"},
        {"주차장명": "센텀시티역 공영주차장", "자치구": "해운대구", "급지": "2급지", "주차구획수": 260, "월정기권_주간": 100000, "월정기권_전일": 130000,
         "운영구분": "노외", "위도": 35.1689, "경도": 129.1317, "비고": "직장인 통근 수요 높음"},
        {"주차장명": "남포동 자갈치 공영주차장", "자치구": "중구", "급지": "1급지", "주차구획수": 310, "월정기권_주간": 140000, "월정기권_전일": 190000,
         "운영구분": "노외", "위도": 35.0968, "경도": 129.0305, "비고": "시장 및 관광지 인접"},
        {"주차장명": "구포역 공영주차장", "자치구": "북구", "급지": "3급지", "주차구획수": 150, "월정기권_주간": 55000, "월정기권_전일": 75000, "운영구분": "노외",
         "위도": 35.2056, "경도": 128.9972, "비고": "기차·지하철 환승 유리"},
        {"주차장명": "덕천역 공영주차장", "자치구": "북구", "급지": "2급지", "주차구획수": 110, "월정기권_주간": 85000, "월정기권_전일": 115000, "운영구분": "노외",
         "위도": 35.2102, "경도": 129.0056, "비고": "북구 주요 환승 거점"},
        {"주차장명": "광안리해변 공영주차장", "자치구": "수영구", "급지": "2급지", "주차구획수": 140, "월정기권_주간": 90000, "월정기권_전일": 120000,
         "운영구분": "노상", "위도": 35.1532, "경도": 129.1186, "비고": "주말 혼잡도 높음"}
    ]
    return pd.DataFrame(data)


# 3. 공공데이터포털 CSV 파일 자동 전처리 함수
@st.cache_data
def process_uploaded_csv(uploaded_file):
    # 인코딩 자동 판별 (cp949 -> utf-8 -> euc-kr 순)
    for enc in ["cp949", "utf-8", "euc-kr"]:
        try:
            uploaded_file.seek(0)
            raw_df = pd.read_csv(uploaded_file, encoding=enc)
            break
        except Exception:
            continue
    else:
        st.error("CSV 파일 인코딩을 읽을 수 없습니다. UTF-8 또는 CP949 형식인지 확인해주세요.")
        return pd.DataFrame()

    df = raw_df.copy()
    cols = df.columns.tolist()

    # 유사 컬럼명 자동 탐색 도우미
    def find_col(keywords):
        for kw in keywords:
            for c in cols:
                if kw in c.replace(" ", ""):
                    return c
        return None

    name_col = find_col(["주차장명", "시설명", "명칭"])
    addr_col = find_col(["도로명주소", "지번주소", "소재지", "주소"])
    gu_col = find_col(["자치구", "구군", "시군구"])
    grade_col = find_col(["급지"])
    cap_col = find_col(["구획수", "주차면수", "면수"])
    type_col = find_col(["주차장유형", "주차장구분", "운영구분", "유형"])
    lat_col = find_col(["위도", "LAT"])
    lon_col = find_col(["경도", "LON", "LNG"])
    note_col = find_col(["특기사항", "비고", "관리기관"])

    # 정기권 요금 컬럼 찾기
    full_pass_col = find_col(["전일", "월정기권요금", "월정기권", "정기권"])
    day_pass_col = find_col(["주간"])

    clean_df = pd.DataFrame()
    clean_df["주차장명"] = df[name_col] if name_col else [f"공영주차장_{i + 1}" for i in range(len(df))]

    # 자치구 추출 (컬럼 없으면 주소에서 두 번째 단어 추출)
    if gu_col:
        clean_df["자치구"] = df[gu_col].fillna("기타").astype(str)
    elif addr_col:
        clean_df["자치구"] = df[addr_col].fillna("").astype(str).apply(
            lambda x: x.split()[1] if len(x.split()) > 1 and x.split()[1].endswith(("구", "군")) else "기타"
        )
    else:
        clean_df["자치구"] = "부산전체"

    # 급지 정제
    if grade_col:
        clean_df["급지"] = df[grade_col].fillna("미지정").astype(str).apply(
            lambda x: f"{x}급지" if x.isdigit() else x
        )
    else:
        clean_df["급지"] = "미지정"

    # 주차구획수 정제
    if cap_col:
        clean_df["주차구획수"] = pd.to_numeric(df[cap_col], errors="coerce").fillna(0).astype(int)
    else:
        clean_df["주차구획수"] = 0

    # 운영구분 정제 (노상/노외/부설 등)
    if type_col:
        clean_df["운영구분"] = df[type_col].fillna("기타").astype(str)
    else:
        clean_df["운영구분"] = "공영"

    # 정기권 요금 정제 (문자나 쉼표 제거 후 숫자 변환)
    def to_price(series):
        return pd.to_numeric(
            series.astype(str).str.replace(",", "").str.replace("원", "").str.strip(),
            errors="coerce"
        ).fillna(0).astype(int)

    if full_pass_col:
        clean_df["월정기권_전일"] = to_price(df[full_pass_col])
    else:
        clean_df["월정기권_전일"] = 0

    if day_pass_col:
        clean_df["월정기권_주간"] = to_price(df[day_pass_col])
    else:
        # 주간 정기권 컬럼이 따로 없는 경우 전일 요금의 약 75% 또는 동일 금액으로 대체
        clean_df["월정기권_주간"] = clean_df["월정기권_전일"]

    # 위도/경도 정제
    clean_df["위도"] = pd.to_numeric(df[lat_col], errors="coerce") if lat_col else None
    clean_df["경도"] = pd.to_numeric(df[lon_col], errors="coerce") if lon_col else None
    clean_df["비고"] = df[note_col].fillna("-").astype(str) if note_col else (
        df[addr_col].fillna("-") if addr_col else "-")

    # 부산 지역 데이터 필터링 (주소 컬럼이 있을 경우)
    if addr_col:
        busan_mask = df[addr_col].astype(str).str.contains("부산", na=False)
        if busan_mask.sum() > 0:
            clean_df = clean_df[busan_mask]

    # 좌표 결측치 제거 및 정기권 요금이 존재하는 주차장만 필터링
    clean_df = clean_df.dropna(subset=["위도", "경도"])
    clean_df = clean_df[(clean_df["월정기권_전일"] > 0) | (clean_df["월정기권_주간"] > 0)]

    return clean_df


# 4. 사이드바 상단: CSV 파일 업로더
st.sidebar.header("📂 1. 공공데이터 CSV 업로드")
uploaded_file = st.sidebar.file_uploader(
    "공공데이터포털 공영주차장 CSV 파일을 올려주세요",
    type=["csv"],
    help="부산광역시 또는 부산시설공단 공영주차장 정보 CSV 파일을 업로드하면 자동으로 분석됩니다."
)

if uploaded_file is not None:
    df = process_uploaded_csv(uploaded_file)
    if df.empty:
        st.warning("업로드한 CSV에서 유효한 부산 지역 정기권/좌표 데이터를 찾지 못해 샘플 데이터를 표시합니다.")
        df = get_sample_data()
    else:
        st.sidebar.success(f"✅ 데이터 로드 완료 ({len(df)}개소)")
else:
    df = get_sample_data()
    st.sidebar.info("현재 기본 샘플 데이터가 표시 중입니다. 위에서 CSV 파일을 업로드하면 실제 데이터로 전환됩니다.")

st.sidebar.divider()

# 5. 사이드바 하단: 운전자 맞춤 탐색 조건 필터
st.sidebar.header("🔍 2. 정기권 탐색 조건 설정")

gu_list = ["전체"] + sorted(df["자치구"].unique().tolist())
selected_gu = st.sidebar.selectbox("희망 자치구 선택", gu_list)

pass_type = st.sidebar.radio(
    "정기권 이용 시간대",
    ["월정기권_전일", "월정기권_주간"],
    format_func=lambda x: "전일 정기권 (24시간)" if x == "월정기권_전일" else "주간 정기권 (출퇴근용)"
)

# 데이터 최대/최소 요금에 맞춰 슬라이더 범위 자동 설정
min_val = int(df[pass_type].min()) if not df.empty else 0
max_val = int(df[pass_type].max()) if not df.empty else 250000
if min_val >= max_val:
    max_val = min_val + 50000

max_budget = st.sidebar.slider(
    "월 최대 희망 예산 (원)",
    min_value=min_val,
    max_value=max_val,
    value=max_val,
    step=5000,
    format="%d원"
)

selected_grade = st.sidebar.multiselect(
    "주차장 급지 (도심일수록 1급지)",
    options=sorted(df["급지"].unique()),
    default=sorted(df["급지"].unique())
)

selected_type = st.sidebar.multiselect(
    "주차장 형태",
    options=df["운영구분"].unique(),
    default=df["운영구분"].unique()
)

# 6. 조건에 따른 데이터 필터링
filtered_df = df[
    (df[pass_type] > 0) &
    (df[pass_type] <= max_budget) &
    (df["급지"].isin(selected_grade)) &
    (df["운영구분"].isin(selected_type))
    ]

if selected_gu != "전체":
    filtered_df = filtered_df[filtered_df["자치구"] == selected_gu]

# 7. 메인 화면 구성
st.title("🅿️ 부산 공영주차장 정기권 탐색 및 요금 비교")
st.markdown("좌측 사이드바에서 **공공데이터 CSV 파일을 업로드**하고 **자치구·예산·이용 시간대**를 설정하면 조건에 맞는 주차장 위치와 정기권 금액을 한눈에 비교할 수 있습니다.")

# 핵심 요약 지표 (KPI)
col_kpi1, col_kpi2, col_kpi3 = st.columns(3)
with col_kpi1:
    st.metric("조건 부합 주차장 수", f"{len(filtered_df)}개소")
with col_kpi2:
    avg_price = int(filtered_df[pass_type].mean()) if not filtered_df.empty else 0
    st.metric("평균 정기권 요금", f"{avg_price:,}원")
with col_kpi3:
    min_price = int(filtered_df[pass_type].min()) if not filtered_df.empty else 0
    st.metric("최저 정기권 요금", f"{min_price:,}원")

st.divider()

# 8. 지도(좌측) & 막대그래프(우측) 2단 레이아웃
if filtered_df.empty:
    st.warning("설정한 조건에 맞는 공영주차장이 없습니다. 예산 범위를 늘리거나 필터 조건을 완화해 보세요.")
else:
    col_map, col_chart = st.columns([1.1, 1])

    # [좌측] 조건별 공영주차장 위치 지도 (Folium)
    with col_map:
        st.subheader("📍 조건별 공영주차장 위치 지도")

        center_lat = filtered_df["위도"].mean()
        center_lon = filtered_df["경도"].mean()
        zoom_level = 13 if selected_gu != "전체" else 11

        m = folium.Map(location=[center_lat, center_lon], zoom_start=zoom_level, tiles="OpenStreetMap")

        grade_colors = {"1급지": "red", "2급지": "blue", "3급지": "green"}

        for _, row in filtered_df.iterrows():
            price_formatted = f"{row[pass_type]:,}원"
            popup_html = f"""
            <div style="width:210px; font-family:sans-serif;">
                <h4 style="margin:0 0 5px 0;">{row['주차장명']}</h4>
                <b>자치구:</b> {row['자치구']} ({row['급지']})<br>
                <b>형태:</b> {row['운영구분']} / {row['주차구획수']}면<br>
                <b>선택 정기권:</b> <span style="color:#d9534f; font-weight:bold;">{price_formatted}</span><br>
                <small style="color:gray;">{row['비고']}</small>
            </div>
            """
            folium.Marker(
                location=[row["위도"], row["경도"]],
                popup=folium.Popup(popup_html, max_width=250),
                tooltip=f"{row['주차장명']} ({price_formatted})",
                icon=folium.Icon(color=grade_colors.get(row["급지"], "cadetblue"), icon="info-sign")
            ).add_to(m)

        st_folium(m, width="100%", height=480, returned_objects=[])
        st.caption("🔴 1급지(도심/상업지) | 🔵 2급지(부도심/역세권) | 🟢 3급지(외곽/주거지)")

    # [우측] 정기권 금액 현황 막대그래프 (Plotly)
    with col_chart:
        st.subheader("📊 주차장별 월 정기권 금액 현황")

        chart_df = filtered_df.sort_values(by=pass_type, ascending=True)

        fig = px.bar(
            chart_df,
            x=pass_type,
            y="주차장명",
            orientation="h",
            color="급지",
            text=pass_type,
            color_discrete_map={"1급지": "#EF553B", "2급지": "#636EFA", "3급지": "#00CC96"},
            labels={
                pass_type: "월 정기권 금액 (원)",
                "주차장명": "",
                "급지": "급지 구분"
            },
            hover_data=["자치구", "운영구분", "주차구획수"]
        )

        fig.update_traces(texttemplate="%{text:,}원", textposition="outside")
        fig.update_layout(
            height=480,
            xaxis_title="월 정기권 요금 (원)",
            yaxis_title="",
            xaxis=dict(range=[0, chart_df[pass_type].max() * 1.25]),
            margin=dict(l=10, r=20, t=20, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig, use_container_width=True)

    # 9. 하단 상세 비교 표
    with st.expander("📋 필터링된 주차장 상세 정보 표로 보기", expanded=True):
        display_df = chart_df[["주차장명", "자치구", "급지", "운영구분", "주차구획수", "월정기권_주간", "월정기권_전일", "비고"]].copy()
        st.dataframe(
            display_df.style.format({
                "월정기권_주간": "{:,}원",
                "월정기권_전일": "{:,}원",
                "주차구획수": "{:,}면"
            }),
            use_container_width=True,
            hide_index=True
        )