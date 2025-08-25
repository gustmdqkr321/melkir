# app_gradio.py — Melkir's Lab (Gradio, 완전 랜덤/시드 불가)
# 실행: pip install -r requirements.txt && python app_gradio.py
# 또는: gradio app_gradio.py

import gradio as gr
import secrets, random
from typing import List, Tuple, Dict

# -------- 데이터 --------
GRADE_THRESHOLDS = {1:50,2:190,3:240,4:330,5:380,6:430,7:470,8:520,9:570,10:610,11:620,12:660,13:710,14:750,15:760,16:800,17:810,18:850,19:900,20:950,21:1000}
CATEGORY_PROBS = {
    1:{"희귀":98.0,"전설":2.0,"세나":0.0,"구세나":0.0}, 2:{"희귀":87.0,"전설":10.0,"세나":3.0,"구세나":0.0},
    3:{"희귀":83.0,"전설":13.0,"세나":4.0,"구세나":0.0}, 4:{"희귀":76.8,"전설":17.4,"세나":5.8,"구세나":0.0},
    5:{"희귀":72.8,"전설":20.4,"세나":6.8,"구세나":0.0}, 6:{"희귀":0.0,"전설":74.925,"세나":24.5,"구세나":0.575},
    7:{"희귀":0.0,"전설":68.825,"세나":30.5,"구세나":0.675}, 8:{"희귀":0.0,"전설":61.2,"세나":38.0,"구세나":0.8},
    9:{"희귀":0.0,"전설":53.575,"세나":45.5,"구세나":0.925}, 10:{"희귀":0.0,"전설":47.475,"세나":51.5,"구세나":1.025},
    11:{"희귀":0.0,"전설":45.95,"세나":53.0,"구세나":1.05}, 12:{"희귀":0.0,"전설":39.85,"세나":59.0,"구세나":1.15},
    13:{"희귀":0.0,"전설":32.225,"세나":66.5,"구세나":1.275}, 14:{"희귀":0.0,"전설":26.125,"세나":72.5,"구세나":1.375},
    15:{"희귀":0.0,"전설":24.6,"세나":74.0,"구세나":1.4}, 16:{"희귀":0.0,"전설":18.5,"세나":80.0,"구세나":1.5},
    17:{"희귀":0.0,"전설":0.0,"세나":98.475,"구세나":1.525}, 18:{"희귀":0.0,"전설":0.0,"세나":98.375,"구세나":1.625},
    19:{"희귀":0.0,"전설":0.0,"세나":98.25,"구세나":1.75}, 20:{"희귀":0.0,"전설":0.0,"세나":98.125,"구세나":1.875},
    21:{"희귀":0.0,"전설":0.0,"세나":98.0,"구세나":2.0},
}
SLOT_PROBS = {
    1:[35.0,27.5,17.5,12.5,7.5], 2:[30.0,25.0,20.0,15.0,10.0], 3:[25.0,24.0,22.0,17.0,12.0],
    4:[26.0,20.0,19.0,18.0,17.0], 5:[20.0,20.0,20.0,20.0,20.0], 6:[53.99,17.16,14.3,11.44,3.11],
    7:[52.17,17.64,14.7,11.76,3.73], 8:[49.89,18.24,15.2,12.16,4.51], 9:[47.61,18.84,15.7,12.56,5.29],
    10:[45.78,19.32,16.1,12.88,5.92], 11:[45.33,19.44,16.2,12.96,6.07], 12:[43.5,19.92,16.6,13.28,6.7],
    13:[41.22,20.52,17.1,13.68,7.48], 14:[39.4,21.0,17.5,14.0,8.1], 15:[38.94,21.12,17.6,14.08,8.26],
    16:[37.12,21.6,18.0,14.4,8.88], 17:[36.66,21.72,18.1,14.48,9.04], 18:[34.84,22.2,18.5,14.8,9.66],
    19:[32.56,22.8,19.0,15.2,10.44], 20:[30.28,23.4,19.5,15.6,11.22], 21:[28.0,24.0,20.0,16.0,12.0],
}
SEVEN_KNIGHTS = ["비스킷","플라튼","콜트","린","카르마","멜키르","연희","태오","바네사","스파이크","제이브","레이첼","아일린","델론즈","크리스","루디","실베스타","에이스"]
LEGEND = ["타카","파스칼","아라곤","엘리스","발리스타","챈슬러","룩","지크","세인","에스파다","니아","루리","벨리카","리나","비담","유신","녹스"]
RARE_4 = ["레이","진","캐티","블랙로즈","아수라","노호","클로에","메이","세라","제인","유이","실비아","루시","빅토리아","카론","조커","카린","에반","쥬피","스니퍼","소이","풍연","헤브니아","헬레니아","아리엘","리","사라","라니아","클레오","베인","레오","유리","라쿤","호킨"]
OLD_SEVEN = [f"(구)세나 {i}" for i in range(1,4)]
MATERIAL_WEIGHTS = {"lea":10,"rare":10,"희귀":10,"legend":150,"전설":150,"seven":200,"세나":200}
RARITY_SCORE = {"희귀":0,"전설":1,"세나":2,"구세나":3}

# -------- 로직 --------
def score_to_grade(score:int)->int:
    g=1
    for gg,thr in sorted(GRADE_THRESHOLDS.items(), key=lambda x:x[1]):
        if score>=thr: g=gg
        else: break
    return g

def materials_to_score(kv:Dict[str,int])->int:
    return sum(MATERIAL_WEIGHTS[k]*int(v) for k,v in kv.items() if k in MATERIAL_WEIGHTS)

def wchoice(items, rng:random.Random):
    labels, weights = zip(*items)
    r = rng.uniform(0, sum(weights))
    upto = 0.0
    for lab,w in zip(labels,weights):
        upto += w
        if r <= upto: return lab
    return labels[-1]

def pick_name(cat:str, rng:random.Random)->str:
    if cat=="세나": return rng.choice(SEVEN_KNIGHTS)
    if cat=="전설": return rng.choice(LEGEND)
    if cat=="희귀": return rng.choice(RARE_4)
    if cat=="구세나": return rng.choice(OLD_SEVEN)
    raise ValueError("unknown category")

def pick_five(grade:int, rng:random.Random)->List[Tuple[str,str]]:
    base = CATEGORY_PROBS[grade].copy()
    out=[]; old=False
    for _ in range(5):
        probs = base.copy()
        if old: probs["구세나"]=0.0
        items = [(c,p) for c,p in probs.items() if p>0]
        cat = wchoice(items, rng)
        name = pick_name(cat, rng)
        out.append((cat,name))
        if cat=="구세나": old=True
    return out

def assign_slots_low_to_high(picks:List[Tuple[str,str]], rng:random.Random):
    return sorted(picks, key=lambda it:(RARITY_SCORE[it[0]], rng.random()))

def calc_grade(mode, rare, hg, legend, jnsl, seven, srn, lea, score_input, grade_input):
    if mode=="재료로 점수 계산":
        mats = {"rare":rare,"희귀":hg,"legend":legend,"전설":jnsl,"seven":seven,"세나":srn,"lea":lea}
        score = materials_to_score(mats)
        grade = score_to_grade(score)
        info = f"점수={score} → 등급={grade}"
    elif mode=="점수 직접 입력":
        grade = score_to_grade(int(score_input))
        info = f"점수={int(score_input)} → 등급={grade}"
    else:
        grade = int(grade_input)
        info = f"등급={grade}"
    return grade, info

# -------- Gradio 이벤트 핸들러 --------
def roll(mode, rare, hg, legend, jnsl, seven, srn, lea, score_input, grade_input, _dummy_state):
    # 매 호출마다 독립 난수원 (시드 없음, secrets)
    rng = random.Random(secrets.randbits(128))
    grade, info = calc_grade(mode, rare, hg, legend, jnsl, seven, srn, lea, score_input, grade_input)

    raw = pick_five(grade, rng)
    slots = assign_slots_low_to_high(raw, rng)
    probs = SLOT_PROBS[grade]

    cat_probs = CATEGORY_PROBS[grade]
    cat_info = {k: f"{v}%" for k,v in cat_probs.items()}
    raw_txt = " / ".join([f"{c}:{n}" for c,n in raw])

    table = []
    for i,(c,n) in enumerate(slots, start=1):
        table.append([i, c, n, probs[i-1], ""])  # 마지막 칼럼은 당첨 표시용

    # state로 slots, grade 보관
    state = {"slots": slots, "grade": grade}
    return info, cat_info, raw_txt, table, state, gr.update(value="")  # pick 결과 메시지 초기화

def pick(state):
    if not state or "slots" not in state:
        return gr.Error("먼저 '슬롯 채우기'를 눌러주세요."), None
    rng = random.Random(secrets.randbits(128))
    grade = state["grade"]
    slots = state["slots"]
    final_slot = wchoice(list(enumerate(SLOT_PROBS[grade], start=1)), rng)

    # 표 다시 만들고 당첨표시
    table = []
    for i,(c,n) in enumerate(slots, start=1):
        mark = "⇦ 당첨" if i==final_slot else ""
        table.append([i, c, n, SLOT_PROBS[grade][i-1], mark])

    msg = f"🎉 최종 당첨: {final_slot}번 슬롯 → {slots[final_slot-1][0]}:{slots[final_slot-1][1]}"
    return table, msg

with gr.Blocks(title="멜키르의 실험실 (Gradio)") as demo:
    gr.Markdown("## 🧪 멜키르의 실험실 — 텍스트 시뮬레이터 (Gradio, 완전 랜덤)")
    with gr.Row():
        with gr.Column(scale=1):
            mode = gr.Radio(["재료로 점수 계산","점수 직접 입력","등급 직접 지정"], value="재료로 점수 계산", label="등급 결정 방식")

            with gr.Accordion("재료 입력", open=True):
                with gr.Row():
                    rare  = gr.Number(value=0, precision=0, label="rare")
                    hg    = gr.Number(value=0, precision=0, label="희귀")
                with gr.Row():
                    legend= gr.Number(value=0, precision=0, label="legend(전설)")
                    jnsl  = gr.Number(value=0, precision=0, label="전설")
                with gr.Row():
                    seven = gr.Number(value=0, precision=0, label="seven(세나)")
                    srn   = gr.Number(value=0, precision=0, label="세나")
                lea = gr.Number(value=0, precision=0, label="레아(선택)")

            score_input = gr.Number(value=660, precision=0, label="점수 입력")
            grade_input = gr.Number(value=12, precision=0, label="등급 직접 지정(1~21)")

            roll_btn = gr.Button("🎲 슬롯 채우기 (Roll)", variant="primary")
            pick_btn = gr.Button("✅ 최종 추첨 (Pick)")

            state = gr.State({})

        with gr.Column(scale=2):
            grade_info = gr.Markdown()
            cat_probs_box = gr.JSON(label="카테고리 확률")
            raw_box = gr.Textbox(label="원시 5명(뽑기 결과)", interactive=False)
            table = gr.Dataframe(headers=["슬롯","카테고리","이름","해당 슬롯 확률(%)","결과"],
                                 row_count=5, col_count=(5,"fixed"), wrap=True, interactive=False)
            pick_msg = gr.Markdown()

    roll_btn.click(
        roll,
        inputs=[mode, rare, hg, legend, jnsl, seven, srn, lea, score_input, grade_input, state],
        outputs=[grade_info, cat_probs_box, raw_box, table, state, pick_msg]
    )
    pick_btn.click(
        pick,
        inputs=[state],
        outputs=[table, pick_msg]
    )

if __name__ == "__main__":
    demo.launch()
