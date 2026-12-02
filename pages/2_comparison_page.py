import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import os

st.set_page_config(page_title="공영주차장 비교하기", page_icon="🅿️", layout="wide")

# 1. 한글 폰트 설정
font_path = 'NanumGothic.ttf'
if os.path.exists(font_path):
    font_prop = fm.FontProperties(fname=font_path)
    plt.rcParams['font.family'] = font_prop.get_name()
else:
    font_prop = None
    if os.name == 'nt':
        plt.rcParams['font.family'] = 'Malgun Gothic'
    elif os.name == 'posix':
        plt.rcParams['font.family'] = 'AppleGothic'
plt.rcParams['axes.unicode_minus'] = False

# 2. 주차장 코드별 실제 이름 고정 매핑
PARKING_NAME_MAP = {
    "A01": "해운대 재송역 인근 공영주차장 (A01)",
    "A02": "사상 구포역 인근 공영주차장 (A02)",
    "A03": "수영 망미·수영교차로 인근 공영주차장 (A03)",
    "A04": "해운대 중동역 인근 공영주차장 (A04)",
    "A05": "해운대 해운대역 인근 공영주차장 (A05)",
    "A06": "해운대 장산·좌동 인근 공영주차장 (A06)",
    "A07": "금정 노포역·종합버스터미널 공영주차장 (A07)",
    "A09": "해운대 해수욕장 인근 공영주차장 (A09)",
    "A10": "해운대 미포·달맞이길 입구 공영주차장 (A10)",
    "A11": "해운대 센텀·우동 인근 공영주차장 (A11)",
    "A12": "수영 과정교·토곡 인근 공영주차장 (A12)",
    "A13": "해운대 반여·원동역 인근 공영주차장 (A13)",
    "A14": "중구 보수동·부평깡통시장 인근 공영주차장 (A14)",
    "A15": "영도 남항·대교동 공영주차장 (A15)",
    "A16": "중구 자갈치·남포동 공영주차장 (A16)",
    "A18": "해운대 동백역·우동 공영주차장 (A18)",
    "A19": "금정 부산대역 인근 공영주차장 (A19)",
    "A20": "금정 장전역 인근 공영주차장 (A20)",
    "A21": "북구 화명역 인근 공영주차장 (A21)",
    "A22": "사상 주례역 인근 공영주차장 (A22)",
    "A24": "해운대 해리단길·우동 공영주차장 (A24)",
    "A25": "해운대 동백섬 입구 공영주차장 (A25)",
    "A26": "동래 명륜역 인근 공영주차장 (A26)",
    "A27": "금정 구서역 인근 공영주차장 (A27)",
    "A28": "서구 토성역·충무동 공영주차장 (A28)",
    "A29": "금정 장전·구서 사이 공영주차장 (A29)",
    "A32": "금정 남산역 인근 공영주차장 (A32)",
    "A33": "사하 하단역 인근 공영주차장 (A33)",
    "A34": "동래 동래역 인근 공영주차장 (A34)",
    "A35": "동래 미남역 인근 공영주차장 (A35)",
    "A40": "해운대 재송동 센텀인근 공영주차장 (A40)",
    "A41": "수영 민락수변공원 인근 공영주차장 (A41)",
    "A42": "사상 괘법르네시떼역 인근 공영주차장 (A42)",
    "A432": "연제 교대역 인근 공영주차장 (A432)",
    "A433": "북구 구포시장·덕천 인근 공영주차장 (A433)",
    "A434": "부산진 백양터널·당감 인근 공영주차장 (A434)",
    "A48": "남구 대연·경성대부경대역 인근 공영주차장 (A48)",
}

SHORT_NAME_MAP = {
    "A01": "재송역(A01)", "A02": "구포역(A02)", "A03": "망미·수영(A03)",
    "A04": "중동역(A04)", "A05": "해운대역(A05)", "A06": "장산·좌동(A06)",
    "A07": "노포역(A07)", "A09": "해운대해수욕장(A09)", "A10": "미포·달맞이(A10)",
    "A11": "센텀·우동(A11)", "A12": "과정교·토곡(A12)", "A13": "반여·원동역(A13)",
    "A14": "보수·부평시장(A14)", "A15": "영도 남항(A15)", "A16": "자갈치·남포(A16)",
    "A18": "동백역(A18)", "A19": "부산대역(A19)", "A20": "장전역(A20)",
    "A21": "화명역(A21)", "A22": "주례역(A22)", "A24": "해리단길(A24)",
    "A25": "동백섬입구(A25)", "A26": "명륜역(A26)", "A27": "구서역(A27)",
    "A28": "토성·충무동(A28)", "A29": "장전·구서(A29)", "A32": "남산역(A32)",
    "A33": "하단역(A33)", "A34": "동래역(A34)", "A35": "미남역(A35)",
    "A40": "재송 센텀(A40)", "A41": "민락수변(A41)", "A42": "괘법르네시떼(A42)",
    "A432": "교대역(A432)", "A433": "구포시장·덕천(A433)", "A434": "백양터널·당감(A434)",
    "A48": "대연·경성대(A48)",
}

def read_csv_auto(file_source):
    for enc in ['utf-8', 'cp949', 'euc-kr', 'utf-8-sig']:
        try:
            if hasattr(file_source, 'seek'):
                file_source.seek(0)
            return pd.read_csv(file_source, encoding=enc)
        except Exception:
            continue
    return None

# ✅ [공통 규칙 필수] 페이지 맨 위 제목과 담당자 표기
st.title("부산 공영주차장 정기권 금액 및 이용 건수 비교")
st.caption("담당: 손서영(일어일문학과)")

st.write("비교하고 싶은 부산 공영주차장을 **2곳 이상** 선택해주세요.")

# ✅ [공통 규칙 필수] data/ 폴더에서 데이터 읽기 (직접 CSV 업로드도 지원)
uploaded_file = st.file_uploader("📂 CSV 파일을 넣어주세요 (미업로드 시 data/ 폴더 기본 파일 자동 사용)", type=['csv'])

default_paths = [
    "data/부산시설공단_공영주차장별 정기권 이용 데이터_20261014.csv",
    "부산시설공단_공영주차장별 정기권 이용 데이터_20261014.csv",
]

df = None
if uploaded_file is not None:
    df = read_csv_auto(uploaded_file)
else:
    for path in default_paths:
        if os.path.exists(path):
            df = read_csv_auto(path)
            break

if df is not None:
    df['주차장코드'] = df['주차장코드'].astype(str).str.strip()
    df['주차장명'] = df['주차장코드'].map(lambda x: PARKING_NAME_MAP.get(x, f"부산 공영주차장 ({x})"))
    df['짧은이름'] = df['주차장코드'].map(lambda x: SHORT_NAME_MAP.get(x, x))

    st.divider()

    # 3. 이용권 종류 선택 필터 + 주차장 2곳 이상 선택
    col_filter1, col_filter2 = st.columns([1, 2])

    with col_filter1:
        selected_type = st.radio(
            "1️⃣ 정기권 이용구분 선택",
            options=["전체 (대표가)", "주간권 (O1)", "야간권 (O2)", "전일권 (O3)"],
            index=0
        )

    type_code_map = {
        "주간권 (O1)": "O1",
        "야간권 (O2)": "O2",
        "전일권 (O3)": "O3",
    }

    if selected_type in type_code_map:
        filtered_raw = df[df['이용구분'] == type_code_map[selected_type]].copy()
    else:
        filtered_raw = df.copy()

    summary_df = filtered_raw.groupby(['주차장코드', '주차장명', '짧은이름'], as_index=False).agg(
        이용건수=('번호', 'count'),
        대표정기권금액=('금액', lambda x: int(x.mode().iloc[0]))
    )

    type_price = df.groupby(['주차장명', '이용구분'])['금액'].agg(lambda x: int(x.mode().iloc[0])).unstack(fill_value=0).reset_index()
    for col_code in ['O1', 'O2', 'O3']:
        if col_code not in type_price.columns:
            type_price[col_code] = 0

    merged_df = pd.merge(summary_df, type_price, on='주차장명', how='left')

    with col_filter2:
        parking_options = merged_df['주차장명'].tolist()
        selected_parkings = st.multiselect(
            "2️⃣ 비교할 공영주차장 선택 (2곳 이상)",
            options=parking_options,
            placeholder="여기를 클릭해 주차장을 2곳 이상 선택하세요"
        )

    if len(selected_parkings) < 2:
        st.warning("⚠️ 비교를 위해 주차장을 **2곳 이상** 선택해주세요.")
    else:
        comp_df = merged_df[merged_df['주차장명'].isin(selected_parkings)].copy()

        st.divider()

        # [결과 1] 정기권 금액 비교
        st.subheader(f"💰 정기권 금액 비교 — {selected_type}")
        metric_cols = st.columns(len(comp_df))
        min_price = comp_df['대표정기권금액'].min()

        for idx, (_, row) in enumerate(comp_df.iterrows()):
            with metric_cols[idx]:
                price_val = int(row['대표정기권금액'])
                title_label = f"🏆 {row['짧은이름']} (최저가)" if price_val == min_price else row['짧은이름']
                st.metric(label=title_label, value=f"{price_val:,} 원")

        table_df = comp_df[['주차장명', '대표정기권금액', 'O1', 'O2', 'O3', '이용건수']].copy()
        table_df['대표정기권금액'] = table_df['대표정기권금액'].apply(lambda x: f"{int(x):,}원")
        table_df['O1'] = table_df['O1'].apply(lambda x: f"{int(x):,}원" if x > 0 else "-")
        table_df['O2'] = table_df['O2'].apply(lambda x: f"{int(x):,}원" if x > 0 else "-")
        table_df['O3'] = table_df['O3'].apply(lambda x: f"{int(x):,}원" if x > 0 else "-")
        table_df['이용건수'] = table_df['이용건수'].apply(lambda x: f"{int(x):,}건")
        table_df.columns = ["주차장 이름", f"선택 기준 금액({selected_type})", "주간권(O1)", "야간권(O2)", "전일권(O3)", "이용 건수"]
        st.dataframe(table_df, use_container_width=True, hide_index=True)

        st.divider()

        # [결과 2] 이용 건수 비교 (막대그래프)
        st.subheader(f"📊 이용 건수 비교 (막대그래프) — {selected_type}")

        fig, ax = plt.subplots(figsize=(9, 4.6))
        x_labels = comp_df['짧은이름'].tolist()
        y_values = comp_df['이용건수'].astype(int).tolist()

        bars = ax.bar(x_labels, y_values, color='#2563EB', width=0.45)

        for bar in bars:
            height = bar.get_height()
            ax.annotate(
                f"{int(height):,}건",
                xy=(bar.get_x() + bar.get_width() / 2, height),
                xytext=(0, 4),
                textcoords="offset points",
                ha='center',
                va='bottom',
                fontsize=10,
                fontproperties=font_prop
            )

        ax.set_title(f"선택한 주차장별 정기권 이용 건수 ({selected_type})", fontsize=13, pad=15, fontproperties=font_prop)
        ax.set_ylabel("이용 건수 (건)", fontsize=11, fontproperties=font_prop)
        max_y = max(y_values) if max(y_values) > 0 else 10
        ax.set_ylim(0, max_y * 1.2)
        ax.grid(axis='y', linestyle='--', alpha=0.4)

        if font_prop:
            plt.xticks(rotation=15, ha='right', fontproperties=font_prop)
            plt.yticks(fontproperties=font_prop)
        else:
            plt.xticks(rotation=15, ha='right')

        plt.tight_layout()
        st.pyplot(fig, clear_figure=True)

        # [결과 3] 한눈에 보는 추천 요약
        cheapest_row = comp_df.loc[comp_df['대표정기권금액'].idxmin()]
        most_used_row = comp_df.loc[comp_df['이용건수'].idxmax()]

        st.success(
            f"📌 **비교 요약 ({selected_type})**\n\n"
            f"- **가장 저렴한 주차장:** **{cheapest_row['주차장명']}** (월 {int(cheapest_row['대표정기권금액']):,}원)\n"
            f"- **이용 건수가 가장 많은 주차장:** **{most_used_row['주차장명']}** (총 {int(most_used_row['이용건수']):,}건)"
        )
else:
    st.error("⚠️ `data/부산시설공단_공영주차장별 정기권 이용 데이터_20261014.csv` 파일을 찾을 수 없습니다. `data/` 폴더에 CSV 파일을 넣거나 위 상자에서 업로드해주세요.")