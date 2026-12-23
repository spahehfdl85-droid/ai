import io
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="CELLinCELLS | Financial & Valuation Simulator", layout="wide")

st.markdown("""
<style>
.stApp { background: #FAF2F5 !important; }
.block-container { padding-top: 1rem; padding-bottom: 2rem; }
section[data-testid="stSidebar"] { background: #4A1C2F !important; border-right: 1px solid #75344E; }
section[data-testid="stSidebar"] * { color: #FFF5F8 !important; }
section[data-testid="stSidebar"] .stButton button { background: #C85A87 !important; color: #FFFFFF !important; width: 100%; border: none; border-radius: 6px; font-weight: 600; }

.hdr { background: #FFFFFF; padding: 1.1rem 1.8rem; border-radius: 10px 10px 0 0; border: 1px solid #F0D6E0; border-bottom: none; display: flex; justify-content: space-between; align-items: center; }
.hdr-left { display: flex; align-items: center; gap: 1.1rem; }
.hdr-divider { width: 1px; height: 26px; background: #E5C2D0; }

div[data-testid="stRadio"] > div[role="radiogroup"] { background: #692843 !important; padding: 0.45rem 1.2rem; border-radius: 0 0 10px 10px; display: flex; justify-content: space-around; margin-bottom: 1.1rem; }
div[data-testid="stRadio"] > div[role="radiogroup"] > label { padding: 0.45rem 1rem; border-radius: 6px; margin: 0; }
div[data-testid="stRadio"] > div[role="radiogroup"] > label:hover { background: rgba(255,255,255,0.14); }
div[data-testid="stRadio"] > div[role="radiogroup"] > label[data-checked="true"] { background: #D96B98 !important; }
div[data-testid="stRadio"] > div[role="radiogroup"] > label > div:first-child { display: none; }
div[data-testid="stRadio"] p { font-size: 0.88rem; font-weight: 600; color: #FFE8F0 !important; }
div[data-testid="stRadio"] > div[role="radiogroup"] > label[data-checked="true"] p { color: #FFFFFF !important; font-weight: 700 !important; }

.card { background: #FFFFFF; border-radius: 8px; padding: 0.95rem 1.1rem; border: 1px solid #F0D6E0; box-shadow: 0 2px 6px rgba(74,28,47,0.06); border-top: 4px solid #C85A87; }
.sec { font-size: 1.02rem; font-weight: 700; color: #4A1C2F; margin: 1.1rem 0 0.5rem 0; border-left: 4px solid #C85A87; padding-left: 0.6rem; }
</style>
""", unsafe_allow_html=True)

Q = ["26.4Q","27.1Q","27.2Q","27.3Q","27.4Q","28.1Q","28.2Q","28.3Q","28.4Q","29.1Q","29.2Q","29.3Q","29.4Q","30.1Q","30.2Q","30.3Q","30.4Q"]
BASE_VAL = 750.0
EXCEL_PATH = "셀인셀즈_자금시뮬레이션_양식.xlsx"

def kpi(t, v, s="", c="#C85A87", sc="#8C4A66"):
    return (
        f'<div class="card" style="border-top-color:{c}">'
        f'<div style="font-size:0.78rem;font-weight:600;color:#8C4A66">{t}</div>'
        f'<div style="font-size:1.35rem;font-weight:800;color:#4A1C2F;margin:0.25rem 0">{v}</div>'
        f'<div style="font-size:0.78rem;color:{sc};font-weight:600">{s}</div>'
        f'</div>'
    )

@st.cache_data
def load_xl(path: str):
    xl = pd.ExcelFile(path)
    res = {}
    for n in xl.sheet_names:
        df = xl.parse(n)
        for col in ["구분", "대분류", "항목명"]:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip()
        for q in Q:
            if q in df.columns:
                df[q] = pd.to_numeric(df[q], errors="coerce").fillna(0.0)
            else:
                df[q] = 0.0
        res[n] = df
    return res

def sum_by_type(df: pd.DataFrame, flow_type: str) -> pd.Series:
    if df.empty or "구분" not in df.columns:
        return pd.Series(0.0, index=Q)
    return df[df["구분"] == flow_type][Q].sum()

def sync_pipeline(base: pd.DataFrame, pipe: pd.DataFrame, pipeline_name: str) -> pd.DataFrame:
    out = base.copy()
    for flow_type in ["수입", "지출"]:
        mask_base = (out["구분"] == flow_type) & (out["대분류"] == pipeline_name)
        mask_pipe = (pipe["구분"] == flow_type) & (pipe["대분류"] == pipeline_name)
        matched_idx = out.index[mask_base]
        if len(matched_idx) == 1:
            out.loc[matched_idx[0], Q] = pipe.loc[mask_pipe, Q].sum().values
        elif len(matched_idx) > 1:
            out.loc[matched_idx[0], Q] = pipe.loc[mask_pipe, Q].sum().values
            out.loc[matched_idx[1:], Q] = 0.0
    return out

st.markdown(
    '<div class="hdr"><div class="hdr-left"><div style="display:flex;align-items:center;gap:0.5rem">'
    '<span style="display:inline-block;width:20px;height:20px;border-radius:50%;border:3.5px solid #9E3B64;background:#E57BA6"></span>'
    '<span style="font-size:1.45rem;font-weight:900;color:#4A1C2F;letter-spacing:-0.5px">CELLinCELLS</span></div>'
    '<div class="hdr-divider"></div><div>'
    '<div style="font-size:1.3rem;font-weight:800;color:#4A1C2F;letter-spacing:-0.02em">자금수지 및 기업가치(Valuation) 시뮬레이터</div>'
    '<div style="font-size:0.8rem;color:#8C4A66">경영기획팀 재무 모델링 대시보드 · 2026.4Q ~ 2030.4Q (자금: 백만원 / 기업가치: 억원)</div>'
    '</div></div>'
    '<div style="font-size:0.78rem;font-weight:700;background:#FFF0F5;border:1px solid #F2C2D4;color:#9E3B64;padding:0.35rem 0.85rem;border-radius:20px">Regenerative Longevity</div></div>',
    unsafe_allow_html=True,
)

page = st.radio(
    "메뉴",
    [
        "통합 시뮬레이션 대시보드",
        "Base 및 기존 파이프라인",
        "시나리오 1: 기평·IPO",
        "시나리오 2: TRTP-201 임상1상",
        "시나리오 3: TRTP-30X ECM",
        "시나리오 4: 자체 GMP",
    ],
    horizontal=True,
    label_visibility="collapsed",
)

try:
    sheets = load_xl(EXCEL_PATH)
except FileNotFoundError:
    st.error(f"엑셀 파일을 찾을 수 없습니다: `{EXCEL_PATH}`")
    st.stop()

required_sheets = ["1_Base_현금흐름", "6_기존파이프라인_상세"]
missing = [s for s in required_sheets if s not in sheets]
if missing:
    st.error(f"필수 시트가 누락되었습니다: {', '.join(missing)}")
    st.stop()

base_df = sheets["1_Base_현금흐름"].copy()
pipe_df = sheets["6_기존파이프라인_상세"].copy()

for p in ["파이프라인A", "파이프라인B"]:
    base_df = sync_pipeline(base_df, pipe_df, p)

st.sidebar.markdown(
    '<div style="padding:0.3rem 0 0.7rem 0">'
    '<div style="font-size:1.35rem;font-weight:900;letter-spacing:-0.02em;color:#FFFFFF">CELLinCELLS</div>'
    '<div style="font-size:0.78rem;color:#F5C6D8;margin-top:0.2rem">Corporate Planning & IR</div></div>',
    unsafe_allow_html=True,
)
st.sidebar.markdown("**시나리오 시뮬레이션 설정**\n---")
st.sidebar.checkbox("Base 시나리오 (기본 750억)", value=True, disabled=True)

scens = {
    "2_Scen1_IPO": st.sidebar.checkbox("시나리오 1: 기평 통과 및 IPO (+30%)"),
    "3_Scen2_골관절염IND": st.sidebar.checkbox("시나리오 2: TRTP-201 임상1상 (+30%)"),
    "4_Scen3_ECM신규": st.sidebar.checkbox("시나리오 3: TRTP-30X ECM (+30%)"),
    "5_Scen4_GMP설립": st.sidebar.checkbox("시나리오 4: 자체 GMP 설립 (+30%)"),
}

st.sidebar.markdown("---")
if st.sidebar.button("엑셀 최신 데이터 새로고침"):
    st.cache_data.clear()
    st.rerun()

tot_inc = sum_by_type(base_df, "수입")
tot_exp = sum_by_type(base_df, "지출")
active = ["Base"]
cnt = 0
lmap = {
    "2_Scen1_IPO": "Scen1(IPO)",
    "3_Scen2_골관절염IND": "Scen2(TRTP-201)",
    "4_Scen3_ECM신규": "Scen3(TRTP-30X)",
    "5_Scen4_GMP설립": "Scen4(GMP)",
}

for k, on in scens.items():
    if on:
        if k in sheets:
            tot_inc = tot_inc + sum_by_type(sheets[k], "수입")
            tot_exp = tot_exp + sum_by_type(sheets[k], "지출")
            active.append(lmap[k])
            cnt += 1
        else:
            st.warning(f"선택한 시나리오 시트 `{k}`가 엑셀에 없습니다.")

est_val = BASE_VAL * (1.3 ** cnt)
net = tot_inc - tot_exp

init_rows = base_df.loc[base_df["항목명"] == "기초가용자금", "26.4Q"]
init_c = float(init_rows.iloc[0]) if not init_rows.empty else 0.0

beg_c, end_c, cur = [], [], init_c
for q in Q:
    beg_c.append(cur)
    cur += float(net[q])
    end_c.append(cur)

summary_df = pd.DataFrame({
    "구분": ["기초", "수입", "지출", "순증감", "기말"],
    "항목명": ["기초가용자금", "총 수입 합계", "총 지출 합계", "분기 순현금흐름", "기말예상잔액"],
    **{q: [beg_c[i], tot_inc[q], tot_exp[q], net[q], end_c[i]] for i, q in enumerate(Q)}
})

if page == "통합 시뮬레이션 대시보드":
    final_c, min_c = end_c[-1], min(end_c)
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.markdown(kpi("예상 기업가치 (Valuation)", f"{est_val:,.0f} 억원", f"기초(750억) 대비 +{((est_val/BASE_VAL)-1)*100:,.0f}%", "#692843", "#C85A87"), unsafe_allow_html=True)
    c2.markdown(kpi("2030년 말 예상 잔액", f"{final_c:,.0f} 백만", f"기초 대비 {final_c-init_c:+,.0f} 백만", "#C53030" if final_c < 0 else "#C85A87", "#C53030" if final_c < 0 else "#C85A87"), unsafe_allow_html=True)
    c3.markdown(kpi("최대 자금 부족 / 최저 잔액", f"{min_c:,.0f} 백만", f"발생 시점: {Q[end_c.index(min_c)]}", "#C53030" if min_c < 0 else "#2F855A", "#C53030" if min_c < 0 else "#2F855A"), unsafe_allow_html=True)
    c4.markdown(kpi("누적 총 수입 (5개년)", f"{tot_inc.sum():,.0f} 백만", f"적용 조합: {len(active)}개", "#D96B98"), unsafe_allow_html=True)
    c5.markdown(kpi("누적 총 지출 (5개년)", f"{tot_exp.sum():,.0f} 백만", f"분기 평균 {tot_exp.mean():,.0f} 백만", "#8C4A66"), unsafe_allow_html=True)

    if min_c < 0:
        def_q = [Q[i] for i, v in enumerate(end_c) if v < 0]
        st.error(f"자금 조달 필요 경고: {def_q[0]}부터 총 {len(def_q)}개 분기에서 마이너스(-) 잔액이 발생하며, 최대 부족 자금은 {abs(min_c):,.0f} 백만원입니다.")
    else:
        st.info(f"유동성 안정: 현재 조합({' + '.join(active)}) 기준 전 분기 플러스(+) 현금을 유지하며, 예상 기업가치는 {est_val:,.0f}억 원입니다.")

    cl, cr = st.columns([2.2, 1])
    with cl:
        st.markdown('<div class="sec">분기별 현금 유출입 및 기말예상잔액 추이 (음수 구간 강조 · 백만원)</div>', unsafe_allow_html=True)
        fig = go.Figure([
            go.Bar(x=Q, y=tot_inc, name="총수입", marker_color="#E57BA6", opacity=0.88),
            go.Bar(x=Q, y=-tot_exp, name="총지출", marker_color="#E8C5D4", opacity=0.85),
            go.Scatter(
                x=Q,
                y=end_c,
                name="기말잔액",
                mode="lines+markers+text",
                text=[f"{v:,.0f}" for v in end_c],
                textposition="top center",
                textfont=dict(size=9),
                line=dict(color="#5C1D38", width=3),
                marker=dict(size=7, color=["#C53030" if v < 0 else "#C85A87" for v in end_c]),
            ),
        ])
        if min_c < 0:
            fig.add_hrect(
                y0=min(min_c * 1.2, -1000),
                y1=0,
                fillcolor="#FED7D7",
                opacity=0.45,
                line_width=0,
                annotation_text="자금 부족(Deficit) 구간",
                annotation_position="bottom left",
            )
        fig.add_hline(y=0, line_dash="solid", line_color="#C53030", line_width=1.5)
        fig.update_layout(
            barmode="relative",
            height=360,
            margin=dict(l=10, r=10, t=25, b=10),
            plot_bgcolor="white",
            hovermode="x unified",
            legend=dict(orientation="h", y=1.08, x=1, xanchor="right"),
        )
        st.plotly_chart(fig, use_container_width=True)

    with cr:
        st.markdown('<div class="sec">시나리오 단계별 기업가치 (억원)</div>', unsafe_allow_html=True)
        vals = [BASE_VAL * (1.3 ** i) for i in range(5)]
        fig_v = go.Figure(
            go.Bar(
                x=["Base", "+1개", "+2개", "+3개", "+4개"],
                y=vals,
                marker_color=["#C85A87" if i == cnt else "#F2D5E0" for i in range(5)],
                text=[f"{v:,.0f}억" for v in vals],
                textposition="outside",
            )
        )
        fig_v.update_layout(height=360, margin=dict(l=10, r=10, t=25, b=10), plot_bgcolor="white", yaxis=dict(range=[0, max(vals) * 1.22]))
        st.plotly_chart(fig_v, use_container_width=True)

    st.markdown('<div class="sec">통합 자금수지표 (시뮬레이션 반영 결과)</div>', unsafe_allow_html=True)
    st.dataframe(
        summary_df.style.format({q: "{:,.0f}" for q in Q}).map(
            lambda v: "color: #C53030; font-weight: bold;" if isinstance(v, (int, float)) and v < 0 else "",
            subset=Q,
        ),
        use_container_width=True,
        hide_index=True,
    )

    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        summary_df.to_excel(w, sheet_name="시뮬레이션_통합결과", index=False)
        base_df.to_excel(w, sheet_name="Base_현금흐름", index=False)
    st.download_button("현재 시뮬레이션 결과 엑셀 다운로드", buf.getvalue(), "셀인셀즈_시뮬레이션_결과.xlsx")

elif page == "Base 및 기존 파이프라인":
    st.markdown('<div class="sec">1. Base 시나리오 전체 현금흐름표 (백만원)</div>', unsafe_allow_html=True)
    st.dataframe(base_df.style.format({q: "{:,.0f}" for q in Q}), use_container_width=True, hide_index=True)
    st.markdown('<div class="sec">2. 기존 파이프라인(TRTP-101 등) 세부 내역 (백만원)</div>', unsafe_allow_html=True)
    st.dataframe(pipe_df.style.format({q: "{:,.0f}" for q in Q}), use_container_width=True, hide_index=True)

else:
    pmap = {
        "시나리오 1: 기평·IPO": ("2_Scen1_IPO", "시나리오 1: 기술성평가 통과 및 IPO 추진 세부 내역"),
        "시나리오 2: TRTP-201 임상1상": ("3_Scen2_골관절염IND", "시나리오 2: TRTP-201(골관절염) 임상 1상 IND 세부 내역"),
        "시나리오 3: TRTP-30X ECM": ("4_Scen3_ECM신규", "시나리오 3: TRTP-30X(줄기세포 ECM) 개발 세부 내역"),
        "시나리오 4: 자체 GMP": ("5_Scen4_GMP설립", "시나리오 4: 자체 GMP 연구소 설립 및 운영 세부 내역"),
    }
    sk, stitle = pmap[page]
    if sk not in sheets:
        st.warning(f"시트 `{sk}`를 엑셀에서 찾을 수 없습니다.")
        st.stop()
    dfs = sheets[sk]
    sinc = sum_by_type(dfs, "수입")
    sexp = sum_by_type(dfs, "지출")
    st.markdown(f'<div class="sec">{stitle} (단위: 백만원)</div>', unsafe_allow_html=True)
    k1, k2, k3 = st.columns(3)
    k1.markdown(kpi("누적 추가 수입", f"{sinc.sum():,.0f} 백만원"), unsafe_allow_html=True)
    k2.markdown(kpi("누적 추가 지출", f"{sexp.sum():,.0f} 백만원", "", "#C53030"), unsafe_allow_html=True)
    k3.markdown(kpi("단독 적용 시 가치 상승", f"+{BASE_VAL*0.3:,.0f} 억원 (+30%)", "기초 750억 기준", "#692843", "#C85A87"), unsafe_allow_html=True)
    fig_s = go.Figure([
        go.Bar(x=Q, y=sinc, name="추가 수입", marker_color="#E57BA6"),
        go.Bar(x=Q, y=-sexp, name="추가 지출", marker_color="#C53030"),
    ])
    fig_s.update_layout(barmode="relative", height=300, margin=dict(l=10, r=10, t=30, b=10), plot_bgcolor="white")
    st.plotly_chart(fig_s, use_container_width=True)
    st.dataframe(dfs.style.format({q: "{:,.0f}" for q in Q}), use_container_width=True, hide_index=True)