# app.py — Melkir's Lab 시뮬레이터 (완전 랜덤 / 시드 불가)
# 실행: pip install streamlit && streamlit run app.py

import secrets
from typing import List, Tuple, Dict
import streamlit as st
import random

# -----------------------------
# 데이터 (공홈 가이드 기준)
# -----------------------------
GRADE_THRESHOLDS = {
    1: 50,  2: 190, 3: 240, 4: 330, 5: 380,
    6: 430, 7: 470, 8: 520, 9: 570, 10: 610,
    11: 620, 12: 660, 13: 710, 14: 750, 15: 760,
    16: 800, 17: 810, 18: 850, 19: 900, 20: 950, 21: 1000,
}

CATEGORY_PROBS = {
    1: {"희귀": 98.0, "전설": 2.0, "세나": 0.0, "구세나": 0.0},
    2: {"희귀": 87.0, "전설": 10.0, "세나": 3.0, "구세나": 0.0},
    3: {"희귀": 83.0, "전설": 13.0, "세나": 4.0, "구세나": 0.0},
    4: {"희귀": 76.8, "전설": 17.4, "세나": 5.8, "구세나": 0.0},
    5: {"희귀": 72.8, "전설": 20.4, "세나": 6.8, "구세나": 0.0},
    6: {"희귀": 0.0, "전설": 74.925, "세나": 24.5, "구세나": 0.575},
    7: {"희귀": 0.0, "전설": 68.825, "세나": 30.5, "구세나": 0.675},
    8: {"희귀": 0.0, "전설": 61.2, "세나": 38.0, "구세나": 0.8},
    9: {"희귀": 0.0, "전설": 53.575, "세나": 45.5, "구세나": 0.925},
    10: {"희귀": 0.0, "전설": 47.475, "세나": 51.5, "구세나": 1.025},
    11: {"희귀": 0.0, "전설": 45.95, "세나": 53.0, "구세나": 1.05},
    12: {"희귀": 0.0, "전설": 39.85, "세나": 59.0, "구세나": 1.15},
    13: {"희귀": 0.0, "전설": 32.225, "세나": 66.5, "구세나": 1.275},
    14: {"희귀": 0.0, "전설": 26.125, "세나": 72.5, "구세나": 1.375},
    15: {"희귀": 0.0, "전설": 24.6, "세나": 74.0, "구세나": 1.4},
    16: {"희귀": 0.0, "전설": 18.5, "세나": 80.0, "구세나": 1.5},
    17: {"희귀": 0.0, "전설": 0.0, "세나": 98.475, "구세나": 1.525},
    18: {"희귀": 0.0, "전설": 0.0, "세나": 98.375, "구세나": 1.625},
    19: {"희귀": 0.0, "전설": 0.0, "세나": 98.25, "구세나": 1.75},
    20: {"희귀": 0.0, "전설": 0.0, "세나": 98.125, "구세나": 1.875},
    21: {"희귀": 0.0, "전설": 0.0, "세나": 98.0, "구세나": 2.0},
}

SLOT_PROBS = {
    1:  [35.0, 27.5, 17.5, 12.5, 7.5],
    2:  [30.0, 25.0, 20.0, 15.0, 10.0],
    3:  [25.0, 24.0, 22.0, 17.0, 12.0],
    4:  [26.0, 20.0, 19.0, 18.0, 17.0],
    5:  [20.0, 20.0, 20.0, 20.0, 20.0],
    6:  [53.99, 17.16, 14.3, 11.44, 3.11],
    7:  [52.17, 17.64, 14.7, 11.76, 3.73],
    8:  [49.89, 18.24, 15.2, 12.16, 4.51],
    9:  [47.61, 18.84, 15.7, 12.56, 5.29],
    10: [45.78, 19.32, 16.1, 12.88, 5.92],
    11: [45.33, 19.44, 16.2, 12.96, 6.07],
    12: [43.5,  19.92, 16.6, 13.28, 6.7],
    13: [41.22, 20.52, 17.1, 13.68, 7.48],
    14: [39.4,  21.0,  17.5, 14.0,  8.1],
    15: [38.94, 21.12, 17.6, 14.08, 8.26],
    16: [37.12, 21.6,  18.0, 14.4,  8.88],
    17: [36.66, 21.72, 18.1, 14.48, 9.04],
    18: [34.84, 22.2,  18.5, 14.8,  9.66],
    19: [32.56, 22.8,  19.0, 15.2,  10.44],
    20: [30.28, 23.4,  19.5, 15.6,  11.22],
    21: [28.0,  24.0,  20.0, 16.0,  12.0],
}

SEVEN_KNIGHTS = ["비스킷","플라튼","콜트","린","카르마","멜키르","연희","태오","바네사","스파이크","제이브","레이첼","아일린","델론즈","크리스","루디","실베스타","에이스"]
LEGEND = ["타카","파스칼","아라곤","엘리스","발리스타","챈슬러","룩","지크","세인","에스파다","니아","루리","벨리카","리나","비담","유신","녹스"]
RARE_4 = ["레이","진","캐티","블랙로즈","아수라","노호","클로에","메이","세라","제인","유이","실비아","루시","빅토리아","카론","조커","카린","에반","쥬피","스니퍼","소이","풍연","헤브니아","헬레니아","아리엘","리","사라","라니아","클레오","베인","레오","유리","라쿤","호킨"]
OLD_SEVEN = ["파이", "쥬리", "로지"]

MATERIAL_WEIGHTS = {"희귀":10, "짭스":150, "찐스":200}
RARITY_SCORE = {"희귀": 0, "전설": 1, "세나": 2, "구세나": 3}

# -----------------------------
# 유틸 함수 (전부 rng 주입형으로 변경)
# -----------------------------
def score_to_grade(score: int) -> int:
    grade = 1
    for g, thr in sorted(GRADE_THRESHOLDS.items(), key=lambda x: x[1]):
        if score >= thr:
            grade = g
        else:
            break
    return grade

def materials_to_score(kv: Dict[str, int]) -> int:
    return sum(MATERIAL_WEIGHTS[k] * int(v) for k, v in kv.items() if k in MATERIAL_WEIGHTS)

def weighted_choice(items, rng: random.Random):
    labels, weights = zip(*items)
    total = sum(weights)
    r = rng.uniform(0, total)
    upto = 0.0
    for label, w in zip(labels, weights):
        upto += w
        if r <= upto:
            return label
    return labels[-1]

def pick_hero_from_category(category: str, rng: random.Random) -> str:
    if category == "세나":
        return rng.choice(SEVEN_KNIGHTS)
    if category == "전설":
        return rng.choice(LEGEND)
    if category == "희귀":
        return rng.choice(RARE_4)
    if category == "구세나":
        return rng.choice(OLD_SEVEN)
    raise ValueError("Unknown category")

def pick_five_heroes(grade: int, rng: random.Random) -> List[Tuple[str, str]]:
    base = CATEGORY_PROBS[grade].copy()
    picks: List[Tuple[str, str]] = []
    old_seen = False
    for _ in range(5):
        probs = base.copy()
        if old_seen:
            probs["구세나"] = 0.0
        items = [(cat, p) for cat, p in probs.items() if p > 0]
        cat = weighted_choice(items, rng)
        hero = pick_hero_from_category(cat, rng)
        picks.append((cat, hero))
        if cat == "구세나":
            old_seen = True
    return picks

def assign_slots_low_to_high(picks: List[Tuple[str, str]], rng: random.Random) -> List[Tuple[str, str]]:
    return sorted(picks, key=lambda it: (RARITY_SCORE[it[0]], rng.random()))

def choose_final_from_slots(grade: int, rng: random.Random) -> int:
    items = list(enumerate(SLOT_PROBS[grade], start=1))
    return weighted_choice(items, rng)

# -----------------------------
# Streamlit UI
# -----------------------------
st.set_page_config(page_title="멜키르의 실험실 시뮬레이터", layout="wide")
st.title("테스트")

with st.sidebar:
    st.header("입력 옵션")
    mode = st.radio("등급 결정 방식", ["재료로 점수 계산", "점수 직접 입력", "등급 직접 지정"], index=0)

    materials = {}
    if mode == "재료로 점수 계산":
        st.caption("찐스 200, 짭스 150, 희귀 10")
        cols = st.columns(3)
        with cols[0]:
            materials["희귀"]  = st.number_input("희귀", 0, 999, 0, step=1)
        with cols[1]:
            materials["짭스"] = st.number_input("짭스", 0, 999, 0, step=1)
        with cols[2]:
            materials["찐스"]   = st.number_input("찐스", 0, 999, 0, step=1)
        

        score = materials_to_score(materials)
        grade = score_to_grade(score)
        st.markdown(f"**점수 = {score} → 등급 = {grade}**")

    elif mode == "점수 직접 입력":
        score = st.number_input("점수 입력", 0, 5000, 660, step=10)
        grade = score_to_grade(score)
        st.markdown(f"**등급 = {grade}**")
    else:
        grade = st.number_input("등급 직접 지정 (1~21)", 1, 21, 12, step=1)

    st.divider()
    st.subheader("슬롯 확률 (현재 등급 기준)")
    st.write({f"{i+1}번": p for i, p in enumerate(SLOT_PROBS[int(grade)])})

# 세션 상태
if "slots" not in st.session_state:
    st.session_state.slots = None
if "raw" not in st.session_state:
    st.session_state.raw = None
if "final_pick" not in st.session_state:
    st.session_state.final_pick = None
if "grade" not in st.session_state:
    st.session_state.grade = int(grade)

# 버튼 액션 (매번 secrets 기반 독립 RNG 사용)
colA, colB, colC = st.columns([1,1,2])
with colA:
    if st.button("🎲 슬롯 채우기 (Roll)", use_container_width=True):
        rng = random.Random(secrets.randbits(128))
        st.session_state.raw = pick_five_heroes(int(grade), rng)
        st.session_state.slots = assign_slots_low_to_high(st.session_state.raw, rng)
        st.session_state.final_pick = None
        st.session_state.grade = int(grade)

with colB:
    if st.button("✅ 최종 추첨 (Pick)", use_container_width=True, disabled=st.session_state.slots is None):
        rng = random.Random(secrets.randbits(128))
        final_slot = choose_final_from_slots(st.session_state.grade, rng)
        st.session_state.final_pick = final_slot  # 1~5

st.divider()

# 결과 표시
st.subheader("현재 등급/카테고리 확률")
cat_probs = CATEGORY_PROBS[int(grade)]
st.write({k: f"{v}%" for k, v in cat_probs.items()})

if st.session_state.raw:
    st.subheader("원시 5명 (뽑기 결과)")
    st.write(" / ".join([f"{c}:{n}" for c, n in st.session_state.raw]))

if st.session_state.slots:
    st.subheader("슬롯 구성 (낮은 등급 → 1번, 높은 등급 → 5번)")
    rows = []
    for i, (c, n) in enumerate(st.session_state.slots, start=1):
        rows.append({
            "슬롯": i,
            "카테고리": c,
            "이름": n,
            "해당 슬롯 확률(%)": SLOT_PROBS[st.session_state.grade][i-1],
            "설명": "⇦ 당첨" if (st.session_state.final_pick == i) else ""
        })
    st.dataframe(rows, hide_index=True, use_container_width=True)

if st.session_state.final_pick:
    i = st.session_state.final_pick
    c, n = st.session_state.slots[i-1]
    st.success(f"🎉 최종 당첨: {i}번 슬롯 → {c}:{n}")
