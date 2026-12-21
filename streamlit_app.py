import json
import math
import uuid
from datetime import datetime, timezone
from html import escape
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components


st.set_page_config(
    page_title="한붓 탐험대",
    page_icon="🖌️",
    layout="wide",
)

PUZZLE_STORE = Path(__file__).parent / "data" / "custom_puzzles.json"
ONE_STROKE_CANVAS = components.declare_component(
    "one_stroke_canvas",
    path=str(Path(__file__).parent / "one_stroke_component"),
)


STAGES = [
    {
        "id": "1-1",
        "level": "새싹",
        "number": 1,
        "icon": "🐟",
        "title": "물고기와 꼬리",
        "difficulty": "쉬움",
        "description": "물고기의 몸통과 꼬리 모양을 한 번에 그려요.",
        "hint": "꼬리와 몸통이 만나는 점에서 길이 네 방향으로 이어져요.",
        "nodes": {
            "A": (120, 180),
            "B": (240, 80),
            "C": (390, 180),
            "D": (240, 280),
            "E": (55, 90),
            "F": (55, 270),
        },
        "edges": [
            ("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"),
            ("A", "E"), ("E", "F"), ("F", "A"),
        ],
    },
    {
        "id": "1-2",
        "level": "새싹",
        "number": 2,
        "icon": "🦋",
        "title": "날개 활짝 나비",
        "difficulty": "보통",
        "description": "양쪽 날개와 아래쪽 몸통을 모두 지나가 보세요.",
        "hint": "나비의 세 부분이 가운데 점에서 만나요. 각 부분은 작은 고리예요.",
        "nodes": {
            "A": (250, 170),
            "B": (105, 80),
            "C": (75, 235),
            "D": (395, 80),
            "E": (425, 235),
            "F": (205, 295),
            "G": (295, 295),
            "H": (250, 355),
        },
        "edges": [
            ("A", "B"), ("B", "C"), ("C", "A"),
            ("A", "D"), ("D", "E"), ("E", "A"),
            ("A", "F"), ("F", "H"), ("H", "G"), ("G", "A"),
        ],
    },
    {
        "id": "2-1",
        "level": "도전",
        "number": 3,
        "icon": "🏠",
        "title": "지붕과 교차로",
        "difficulty": "보통",
        "description": "집 모양 안에 교차하는 길 두 개가 더 생겼어요.",
        "hint": "추가된 대각선 때문에 홀수 개의 선이 만나는 점이 달라졌어요.",
        "nodes": {
            "A": (100, 300),
            "B": (400, 300),
            "C": (400, 170),
            "D": (100, 170),
            "E": (250, 65),
        },
        "edges": [
            ("A", "B"),
            ("B", "C"),
            ("C", "D"),
            ("D", "A"),
            ("D", "E"),
            ("E", "C"),
            ("A", "C"),
            ("B", "D"),
        ],
    },
    {
        "id": "2-2",
        "level": "도전",
        "number": 4,
        "icon": "☂️",
        "title": "빗속의 우산",
        "difficulty": "도전",
        "description": "우산 천의 곡선부터 손잡이 끝까지 따라가요.",
        "hint": "우산 천은 한 바퀴 이어져 있어요. 손잡이는 천 가운데에서 시작해요.",
        "nodes": {
            "A": (70, 170),
            "B": (120, 95),
            "C": (250, 60),
            "D": (380, 95),
            "E": (430, 170),
            "F": (370, 145),
            "G": (310, 170),
            "H": (250, 145),
            "I": (190, 170),
            "J": (130, 145),
            "K": (250, 275),
            "L": (250, 340),
            "M": (300, 325),
        },
        "edges": [
            ("A", "B"), ("B", "C"), ("C", "D"), ("D", "E"),
            ("E", "F"), ("F", "G"), ("G", "H"), ("H", "I"),
            ("I", "J"), ("J", "A"),
            ("H", "K"), ("K", "L"), ("L", "M"),
        ],
    },
    {
        "id": "3-1",
        "level": "달인",
        "number": 5,
        "icon": "🐱",
        "title": "고양이 얼굴과 미소",
        "difficulty": "달인",
        "description": "뾰족한 귀와 얼굴 윤곽, 입선을 한 붓으로 완성해요.",
        "hint": "얼굴 윤곽은 한 바퀴 도는 길이고, 미소 선은 양쪽 볼을 이어요.",
        "nodes": {
            "A": (110, 285),
            "B": (70, 205),
            "C": (80, 75),
            "D": (175, 135),
            "E": (250, 100),
            "F": (325, 135),
            "G": (420, 75),
            "H": (430, 205),
            "I": (390, 285),
            "J": (250, 340),
            "K": (165, 220),
            "L": (205, 250),
            "M": (250, 260),
            "N": (295, 250),
            "O": (335, 220),
        },
        "edges": [
            ("A", "B"), ("B", "C"), ("C", "D"), ("D", "E"),
            ("E", "F"), ("F", "G"), ("G", "H"), ("H", "I"),
            ("I", "J"), ("J", "A"),
            ("B", "K"), ("K", "L"), ("L", "M"),
            ("M", "N"), ("N", "O"), ("O", "H"),
        ],
    },
    {
        "id": "3-2",
        "level": "달인",
        "number": 6,
        "icon": "🧩",
        "title": "대장 격자 미로",
        "difficulty": "도전",
        "description": "열두 개의 점과 스무 개의 길이 있는 마지막 도전이에요.",
        "hint": "격자 바깥쪽 점 중 홀수 차수인 곳을 찾고, 긴 대각선도 살펴보세요.",
        "nodes": {
            "A": (55, 65),
            "B": (185, 65),
            "C": (315, 65),
            "D": (445, 65),
            "E": (55, 180),
            "F": (185, 180),
            "G": (315, 180),
            "H": (445, 180),
            "I": (55, 295),
            "J": (185, 295),
            "K": (315, 295),
            "L": (445, 295),
        },
        "edges": [
            ("A", "B"), ("B", "C"), ("C", "D"),
            ("E", "F"), ("F", "G"), ("G", "H"),
            ("I", "J"), ("J", "K"), ("K", "L"),
            ("A", "E"), ("E", "I"),
            ("B", "F"), ("F", "J"),
            ("C", "G"), ("G", "K"),
            ("D", "H"), ("H", "L"),
            ("B", "J"), ("C", "K"), ("E", "H"),
        ],
    },
]

LEVELS = [
    ("새싹", "한붓그리기의 첫걸음", "물고기와 나비를 먹물 선으로 그려요.", "🌱"),
    ("도전", "생각을 모아 도전!", "집과 우산의 여러 길을 차근차근 찾아요.", "🎋"),
    ("달인", "먹물 달인 코스", "고양이 얼굴과 마지막 격자 미로에 도전해요.", "🏮"),
]


def validate_custom_puzzle(payload):
    if not isinstance(payload, dict):
        raise ValueError("그림 정보를 읽을 수 없어요. 다시 만들어 주세요.")

    name = payload.get("name")
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 40:
        raise ValueError("그림 이름은 1자 이상 40자 이하로 입력해 주세요.")

    raw_nodes = payload.get("nodes")
    raw_edges = payload.get("edges")
    if not isinstance(raw_nodes, list) or not 2 <= len(raw_nodes) <= 12:
        raise ValueError("점은 2개 이상 12개 이하로 만들어 주세요.")
    if not isinstance(raw_edges, list) or not 1 <= len(raw_edges) <= 66:
        raise ValueError("선이 있는 그림을 완성해 주세요.")

    nodes = []
    node_ids = set()
    for item in raw_nodes:
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            raise ValueError("점의 위치 정보가 올바르지 않아요.")
        node_id, position = item
        if not isinstance(node_id, str) or not node_id or len(node_id) > 16 or node_id in node_ids:
            raise ValueError("점 이름이 올바르지 않거나 중복되었어요.")
        if not isinstance(position, (list, tuple)) or len(position) != 2:
            raise ValueError("점의 위치 정보가 올바르지 않아요.")
        x, y = position
        if (
            isinstance(x, bool)
            or isinstance(y, bool)
            or not isinstance(x, (int, float))
            or not isinstance(y, (int, float))
        ):
            raise ValueError("점이 그림판 밖에 있어요. 점 위치를 확인해 주세요.")
        try:
            x = float(x)
            y = float(y)
        except OverflowError as error:
            raise ValueError("점이 그림판 밖에 있어요. 점 위치를 확인해 주세요.") from error
        if not math.isfinite(x) or not math.isfinite(y) or not 0 <= x <= 500 or not 0 <= y <= 380:
            raise ValueError("점이 그림판 밖에 있어요. 점 위치를 확인해 주세요.")
        node_ids.add(node_id)
        nodes.append([node_id, [round(x, 2), round(y, 2)]])

    edges = []
    edge_keys = set()
    degree = {node_id: 0 for node_id in node_ids}
    adjacent = {node_id: set() for node_id in node_ids}
    for edge in raw_edges:
        if not isinstance(edge, (list, tuple)) or len(edge) != 2:
            raise ValueError("선 정보가 올바르지 않아요.")
        left, right = edge
        if (
            not isinstance(left, str)
            or not isinstance(right, str)
            or left not in node_ids
            or right not in node_ids
            or left == right
        ):
            raise ValueError("선은 서로 다른 점 두 개를 연결해야 해요.")
        edge_key = frozenset((left, right))
        if edge_key in edge_keys:
            raise ValueError("같은 두 점을 잇는 선이 중복되었어요.")
        edge_keys.add(edge_key)
        edges.append([left, right])
        degree[left] += 1
        degree[right] += 1
        adjacent[left].add(right)
        adjacent[right].add(left)

    active = {node_id for node_id, count in degree.items() if count}
    reached = set()
    if active:
        pending = [next(iter(active))]
        while pending:
            node_id = pending.pop()
            if node_id in reached:
                continue
            reached.add(node_id)
            pending.extend(adjacent[node_id] - reached)
    if active != node_ids or reached != active:
        raise ValueError("모든 점을 선으로 이어 주세요.")
    odd_count = sum(count % 2 for count in degree.values())
    if odd_count not in (0, 2):
        raise ValueError("홀수 개의 선이 만나는 점이 0개 또는 2개가 되도록 고쳐 주세요.")

    return {"name": name.strip(), "nodes": nodes, "edges": edges}


def load_custom_puzzles():
    if not PUZZLE_STORE.exists():
        return []
    try:
        puzzles = json.loads(PUZZLE_STORE.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError("저장된 그림 파일의 형식이 올바르지 않아요.") from error
    if not isinstance(puzzles, list):
        raise ValueError("저장된 그림 파일의 형식이 올바르지 않아요.")

    validated = []
    for puzzle in puzzles:
        data = validate_custom_puzzle(puzzle)
        puzzle_id = puzzle.get("id")
        saved_at = puzzle.get("saved_at")
        if not isinstance(puzzle_id, str) or not isinstance(saved_at, str):
            raise ValueError("저장된 그림에 필요한 정보가 없어요.")
        validated.append({**data, "id": puzzle_id, "saved_at": saved_at})
    return validated


def save_custom_puzzle(payload):
    puzzle = validate_custom_puzzle(payload)
    puzzles = load_custom_puzzles()
    puzzle.update(
        id=uuid.uuid4().hex,
        saved_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )
    puzzles.append(puzzle)

    temporary_path = PUZZLE_STORE.with_name(f".{PUZZLE_STORE.name}.{uuid.uuid4().hex}.tmp")
    try:
        temporary_path.write_text(
            json.dumps(puzzles, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        temporary_path.replace(PUZZLE_STORE)
    finally:
        temporary_path.unlink(missing_ok=True)
    return puzzle


st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&family=Nanum+Brush+Script&display=swap');
    :root { --ink: #25231f; --paper: #f5f0e5; --vermillion: #a63d2f; --gold: #c99a45; }
    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(ellipse at 92% 18%, rgba(30,27,22,.12), transparent 26%),
            radial-gradient(ellipse at 7% 76%, rgba(30,27,22,.1), transparent 22%),
            radial-gradient(circle at 13% 17%, rgba(37,35,31,.09) 0 2px, transparent 3px),
            radial-gradient(circle at 18% 21%, rgba(37,35,31,.06) 0 4px, transparent 5px),
            radial-gradient(circle at 86% 76%, rgba(37,35,31,.08) 0 3px, transparent 4px),
            repeating-linear-gradient(135deg, transparent 0 118px, rgba(37,35,31,.025) 119px 120px, transparent 121px 230px),
            radial-gradient(ellipse at 10% 12%, rgba(166,61,47,.07), transparent 25%),
            #f5f0e5;
        color: var(--ink);
        font-family: 'Gowun Batang', 'Gungsuh', '궁서', serif;
    }
    [data-testid="stAppViewContainer"]::before {
        content: "";
        position: fixed;
        z-index: 0;
        pointer-events: none;
        width: min(78vw, 1000px);
        height: 190px;
        top: 24vh;
        right: -170px;
        transform: rotate(-34deg);
        opacity: .3;
        clip-path: polygon(0 36%, 16% 3%, 21% 28%, 100% 42%, 100% 58%, 21% 72%, 16% 97%, 0 64%);
        background:
            repeating-linear-gradient(90deg, transparent 0 5px, rgba(255,255,255,.16) 6px, transparent 7px 10px),
            linear-gradient(90deg, #13120f 0 15%, #28231c 16% 19%, #a67b48 20% 22%, #684928 23% 25%, #c39454 27% 96%, #704922 98%);
        filter: drop-shadow(0 18px 15px rgba(37,35,31,.22));
    }
    [data-testid="stAppViewContainer"]::after {
        content: "";
        position: fixed;
        z-index: 0;
        inset: 0;
        pointer-events: none;
        opacity: .55;
        background:
            url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1200 800'%3E%3Cpath d='M520 545 C480 585 445 625 390 650 C330 678 280 690 225 735 C205 752 190 770 175 790 C220 755 262 750 308 732 C390 700 445 654 490 615 C520 588 545 565 565 535 C548 540 536 543 520 545Z' fill='%23171410' opacity='.42'/%3E%3Cpath d='M215 735 C200 753 190 773 180 795 M240 740 C228 758 216 779 210 798' fill='none' stroke='%23171410' stroke-width='5' stroke-linecap='round' opacity='.24'/%3E%3C/svg%3E") center / 100% 100% no-repeat,
            radial-gradient(ellipse at 48% 51%, rgba(18,17,14,.18) 0 1%, transparent 1.8%),
            radial-gradient(ellipse at 44% 47%, rgba(18,17,14,.17) 0 .45%, transparent .8%),
            radial-gradient(ellipse at 53% 55%, rgba(18,17,14,.15) 0 .65%, transparent 1%),
            radial-gradient(ellipse at 46% 57%, rgba(18,17,14,.12) 0 .3%, transparent .7%),
            radial-gradient(ellipse at 91% 36%, rgba(18,17,14,.12) 0 .8%, transparent 1.6%),
            radial-gradient(ellipse at 8% 59%, rgba(18,17,14,.1) 0 .7%, transparent 1.5%);
    }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stMain"] { background: transparent; position: relative; z-index: 1; }
    [data-testid="stSidebar"] { background: #e9e0cf; }
    h1, h2, h3 { font-family: 'Nanum Brush Script', 'Gungsuh', '궁서', serif !important; color: #25231f; }
    [data-testid="stButton"] > button {
        border: 1px solid #39352f;
        border-radius: 8px;
        background: #292722;
        color: #fffaf0;
        font-family: 'Gowun Batang', 'Gungsuh', '궁서', serif;
        transition: .15s ease;
    }
    [data-testid="stButton"] > button:hover {
        border-color: #a63d2f;
        background: #a63d2f;
        color: white;
    }
    [data-testid="stButton"] > button:disabled {
        background: #c9c1b2;
        color: #716b60;
    }
    .masthead {
        display:flex; align-items:center; gap:14px; padding: 8px 0 18px;
        border-bottom: 1px solid rgba(37,35,31,.2); margin-bottom: 26px;
    }
    .seal {
        display:flex; align-items:center; justify-content:center; width:48px; height:48px;
        color:#fff9ed; background:#a63d2f; border-radius:50%; font-size:25px;
        box-shadow: inset 0 0 0 3px rgba(255,255,255,.25);
    }
    .brand { font-family:'Nanum Brush Script', 'Gungsuh', '궁서', serif; font-size:34px; font-weight:700; letter-spacing:2px; }
    .brand-sub { color:#746d61; font-size:13px; letter-spacing:1px; }
    .ink-card {
        border:1px solid rgba(37,35,31,.16); border-radius:12px; padding:20px;
        background:rgba(255,252,245,.72); box-shadow:0 5px 16px rgba(48,39,26,.05);
        min-height:130px;
    }
    .paper-frame {
        background:rgba(255,252,245,.82); border:1px solid #d9cfbb;
        border-radius:14px; padding:16px; box-shadow:0 8px 24px rgba(48,39,26,.08);
    }
    .brush-line { height:5px; max-width:110px; background:#25231f; border-radius:50%; transform:rotate(-2deg); margin:10px 0 22px; }
    .small-note { color:#746d61; font-size:14px; }
    </style>
    """,
    unsafe_allow_html=True,
)


def go_to(page):
    st.session_state["page"] = page


def interactive_experience(mode, initial_stage_id=None, puzzle=None, key="one_stroke_canvas"):
    template = r"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&family=Nanum+Brush+Script&display=swap" rel="stylesheet">
<style>
* { box-sizing: border-box; }
body { margin: 0; padding: 8px; background: transparent; color: #292722; font: 16px 'Gowun Batang', serif; }
.panel { padding: 20px; border: 1px solid #d9cfbb; border-radius: 16px; background: rgba(255,252,245,.94); box-shadow: 0 8px 24px rgba(48,39,26,.1); }
h1 { margin: 0 0 5px; font: 38px 'Nanum Brush Script', 'Gungsuh', serif; }
.intro, .help { margin: 5px 0 14px; color: #71695d; }
.board { overflow: hidden; border: 1px solid #e0d7c7; border-radius: 12px; background: #fffdf7; }
svg { display: block; width: 100%; aspect-ratio: 500 / 380; touch-action: none; user-select: none; }
.edge { stroke: #b8b1a3; stroke-width: 5; stroke-linecap: round; pointer-events: none; }
.edge.done { stroke: #292722; stroke-width: 8; }
.edge.done + .edge-accent { stroke: #a63d2f; }
.edge-accent { stroke: transparent; stroke-width: 2; stroke-linecap: round; pointer-events: none; }
.node { cursor: grab; }
.node:active { cursor: grabbing; }
.node circle { fill: #292722; stroke: #fffdf7; stroke-width: 3; }
.node.current circle { fill: #a63d2f; }
.node.start-option circle { stroke: #d29d47; stroke-width: 5; }
.node text { fill: #fffaf0; font: 13px sans-serif; text-anchor: middle; dominant-baseline: central; pointer-events: none; }
.preview { stroke: #a63d2f; stroke-width: 4; stroke-dasharray: 8 7; stroke-linecap: round; pointer-events: none; }
.status { min-height: 28px; margin: 12px 0 6px; font-weight: bold; }
.summary { min-height: 27px; padding: 9px 12px; border-radius: 8px; background: #f0eadc; }
.toolbar, .actions { display: flex; flex-wrap: wrap; gap: 9px; margin-top: 12px; }
button { padding: 10px 15px; border: 1px solid #39352f; border-radius: 8px; background: #292722; color: #fffaf0; font: 15px 'Gowun Batang', serif; cursor: pointer; }
button:hover { background: #a63d2f; border-color: #a63d2f; }
button:disabled { background: #c9c1b2; color: #716b60; border-color: #c9c1b2; cursor: not-allowed; }
button.active { background: #a63d2f; border-color: #a63d2f; }
label { display: block; margin: 15px 0 6px; font-weight: bold; }
input { width: min(100%, 420px); padding: 10px 12px; border: 1px solid #c9c1b2; border-radius: 8px; background: #fffdf7; color: #292722; font: 16px 'Gowun Batang', serif; }
.complete { margin-top: 12px; padding: 13px; border-radius: 9px; background: #e7f2e4; color: #2e6331; font-weight: bold; }
.hidden { display: none; }
.tool-help { margin: 8px 0 4px; color: #71695d; }
@media (max-width: 560px) { .panel { padding: 12px; } h1 { font-size: 32px; } button { padding: 9px 11px; } }
</style>
</head>
<body>
<main id="app"></main>
<script>
const APP_MODE = __MODE__;
const STAGES = __STAGES__;
const INITIAL_STAGE_ID = __INITIAL_STAGE_ID__;
const app = document.getElementById("app");
let stageIndex = Math.max(0, STAGES.findIndex(stage => stage.id === INITIAL_STAGE_ID));
let currentStage = STAGES[stageIndex];
let customGame = APP_MODE === "saved";
let path = [];
let usedEdges = [];
let gameNotice = "";
let builderNotice = "";
let puzzleName = "";
let tool = "add";
let builderNodes = [
  {id: "1", x: 130, y: 105},
  {id: "2", x: 370, y: 105},
  {id: "3", x: 130, y: 275},
  {id: "4", x: 370, y: 275}
];
let builderEdges = [];
let nextNodeId = 5;

function esc(value) {
  return String(value).replace(/[&<>"']/g, char => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[char]);
}

function graphInfo(nodes, edges) {
  const degree = new Map(nodes.map(node => [String(node.id), 0]));
  const adjacent = new Map(nodes.map(node => [String(node.id), new Set()]));
  for (const [left, right] of edges) {
    if (!degree.has(String(left)) || !degree.has(String(right))) continue;
    degree.set(String(left), degree.get(String(left)) + 1);
    degree.set(String(right), degree.get(String(right)) + 1);
    adjacent.get(String(left)).add(String(right));
    adjacent.get(String(right)).add(String(left));
  }
  const active = [...degree.keys()].filter(node => degree.get(node) > 0);
  const odd = [...degree.keys()].filter(node => degree.get(node) % 2 === 1);
  const reached = new Set();
  if (active.length) {
    const queue = [active[0]];
    while (queue.length) {
      const current = queue.pop();
      if (reached.has(current)) continue;
      reached.add(current);
      for (const next of adjacent.get(current)) queue.push(next);
    }
  }
  const connected = active.length === nodes.length && active.length > 0 && active.every(node => reached.has(node));
  return {degree, odd, active, connected, possible: connected && (odd.length === 0 || odd.length === 2)};
}

function svgStart() {
  return '<svg id="board" viewBox="0 0 500 380" aria-label="한붓그리기 판">' +
    '<rect width="500" height="380" rx="12" fill="#fffdf7"/>';
}

function graphMarkup(nodes, edges, options = {}) {
  let markup = svgStart();
  const visited = options.visited || [];
  edges.forEach(([leftId, rightId], index) => {
    const left = nodes.find(node => String(node.id) === String(leftId));
    const right = nodes.find(node => String(node.id) === String(rightId));
    if (!left || !right) return;
    const done = visited.includes(index);
    markup += `<line data-edge="${index}" class="edge${done ? " done" : ""}" x1="${left.x}" y1="${left.y}" x2="${right.x}" y2="${right.y}"/>`;
    markup += `<line class="edge-accent" x1="${left.x}" y1="${left.y}" x2="${right.x}" y2="${right.y}"/>`;
  });
  for (const node of nodes) {
    const id = String(node.id);
    const classes = ["node"];
    if (options.current === id) classes.push("current");
    if (options.starts && options.starts.includes(id)) classes.push("start-option");
    markup += `<g class="${classes.join(" ")}" data-id="${esc(id)}" transform="translate(${node.x} ${node.y})"><circle r="15"/><text y="1">${esc(id)}</text></g>`;
  }
  return markup + '<line id="preview" class="preview" visibility="hidden"/></svg>';
}

function toSvgPoint(svg, event) {
  const point = svg.createSVGPoint();
  point.x = event.clientX;
  point.y = event.clientY;
  return point.matrixTransform(svg.getScreenCTM().inverse());
}

function nearestNode(nodes, point, limit = 25) {
  let closest = null;
  let best = limit;
  for (const node of nodes) {
    const distance = Math.hypot(node.x - point.x, node.y - point.y);
    if (distance < best) {
      best = distance;
      closest = node;
    }
  }
  return closest;
}

function showGame() {
  const nodes = currentStage.nodes;
  const edges = currentStage.edges;
  const info = graphInfo(nodes.map(([id, pos]) => ({id, x: pos[0], y: pos[1]})), edges);
  const starts = info.odd.length === 2 ? info.odd : info.active;
  const done = usedEdges.length === edges.length;
  const title = `${currentStage.icon || "✨"} ${currentStage.number ? `${currentStage.number}단계 · ` : ""}${esc(currentStage.title)}`;
  app.innerHTML = `<section class="panel">
    <h1>${title}</h1>
    <p class="intro">${esc(currentStage.description || "붓을 떼지 않고 모든 선을 한 번씩만 지나가 보세요.")}</p>
    <p class="help">점을 누른 채 다음 점까지 끌어 선을 그어요. 같은 선은 다시 지나갈 수 없어요.</p>
    <div class="board">${graphMarkup(nodes.map(([id, pos]) => ({id, x: pos[0], y: pos[1]})), edges, {visited: usedEdges, current: path[path.length - 1], starts: path.length ? [] : starts})}</div>
    <div id="game-status" class="status">${done ? "완성! 붓을 떼지 않고 모든 선을 그렸어요! 🎉" : gameNotice || (path.length ? `현재 붓끝: ${esc(path[path.length - 1])} · ${usedEdges.length}/${edges.length}개 선` : "노란 테두리 점 중 하나를 골라 드래그를 시작해요.")}</div>
    <div class="actions">
      <button id="undo" ${usedEdges.length ? "" : "disabled"}>↶ 한 걸음 되돌리기</button>
      <button id="restart">처음부터 다시</button>
    </div>
    <div id="finish" class="${done ? "complete" : "hidden"}"></div>
  </section>`;

  const finish = document.getElementById("finish");
  if (done) {
    if (customGame) {
      finish.innerHTML = '멋져요! 내가 만든 그림을 완성했어요! 🎉 <button id="back-builder">그림 더 꾸미기</button>';
      document.getElementById("back-builder").addEventListener("click", () => {
        showBuilder();
      });
    } else if (stageIndex < STAGES.length - 1) {
      finish.innerHTML = '멋져요! 다음 그림도 도전해 볼까요? <button id="next-stage">다음 단계 풀러 가기 →</button>';
      document.getElementById("next-stage").addEventListener("click", () => {
        stageIndex += 1;
        currentStage = STAGES[stageIndex];
        path = [];
        usedEdges = [];
        gameNotice = "";
        showGame();
      });
    } else {
      finish.textContent = "대단해요! 모든 단계를 완성했어요! 🏆";
    }
  }

  const svg = document.getElementById("board");
  let dragFrom = null;
  const preview = document.getElementById("preview");
  svg.addEventListener("pointerdown", event => {
    const nodeElement = event.target.closest(".node");
    if (!nodeElement || done) return;
    const id = nodeElement.dataset.id;
    if (!path.length) {
      if (!starts.includes(id)) {
        document.getElementById("game-status").textContent = "노란 테두리가 있는 점에서 시작해 보세요.";
        return;
      }
      path = [id];
    } else if (path[path.length - 1] !== id) {
      document.getElementById("game-status").textContent = `붓끝이 있는 ${path[path.length - 1]} 점에서 이어서 그려요.`;
      return;
    }
    dragFrom = id;
    svg.setPointerCapture(event.pointerId);
    const from = nodes.find(node => String(node[0]) === id)[1];
    preview.setAttribute("x1", from[0]);
    preview.setAttribute("y1", from[1]);
    preview.setAttribute("x2", from[0]);
    preview.setAttribute("y2", from[1]);
    preview.setAttribute("visibility", "visible");
    event.preventDefault();
  });
  svg.addEventListener("pointermove", event => {
    if (!dragFrom) return;
    const point = toSvgPoint(svg, event);
    preview.setAttribute("x2", point.x);
    preview.setAttribute("y2", point.y);
  });
  svg.addEventListener("pointerup", event => {
    if (!dragFrom) return;
    const from = dragFrom;
    dragFrom = null;
    preview.setAttribute("visibility", "hidden");
    const point = toSvgPoint(svg, event);
    const target = nearestNode(nodes.map(([id, pos]) => ({id, x: pos[0], y: pos[1]})), point, 25);
    const edgeIndex = target && edges.findIndex((edge, index) =>
      !usedEdges.includes(index) &&
      ((String(edge[0]) === from && String(edge[1]) === String(target.id)) ||
       (String(edge[1]) === from && String(edge[0]) === String(target.id)))
    );
    if (target && target.id !== from && edgeIndex >= 0) {
      path.push(String(target.id));
      usedEdges.push(edgeIndex);
      gameNotice = "";
    } else {
      gameNotice = "아직 그리지 않은 선을 따라 다른 점으로 끌어 보세요.";
    }
    showGame();
  });
  document.getElementById("undo").addEventListener("click", () => {
    if (usedEdges.length) {
      usedEdges.pop();
      path.pop();
      gameNotice = "";
      showGame();
    }
  });
  document.getElementById("restart").addEventListener("click", () => {
    path = [];
    usedEdges = [];
    gameNotice = "";
    showGame();
  });
}

function syncBuilderSvg(svg) {
  for (const node of builderNodes) {
    const element = svg.querySelector(`.node[data-id="${node.id}"]`);
    if (element) element.setAttribute("transform", `translate(${node.x} ${node.y})`);
  }
  builderEdges.forEach(([leftId, rightId], index) => {
    const left = builderNodes.find(node => node.id === leftId);
    const right = builderNodes.find(node => node.id === rightId);
    const line = svg.querySelector(`line[data-edge="${index}"]`);
    if (left && right && line) {
      line.setAttribute("x1", left.x);
      line.setAttribute("y1", left.y);
      line.setAttribute("x2", right.x);
      line.setAttribute("y2", right.y);
    }
  });
}

function showBuilder() {
  app.innerHTML = `<section class="panel">
    <h1>✨ 나만의 한붓그리기 만들기</h1>
    <p class="intro">점을 옮기고 선을 직접 이어 원하는 그림을 만들어 보세요.</p>
    <div class="toolbar">
      <button class="tool${tool === "add" ? " active" : ""}" data-tool="add">＋ 점 추가</button>
      <button class="tool${tool === "move" ? " active" : ""}" data-tool="move">↔ 점 옮기기</button>
      <button class="tool${tool === "connect" ? " active" : ""}" data-tool="connect">🖌️ 선 잇기</button>
      <button id="undo-edge" ${builderEdges.length ? "" : "disabled"}>↶ 선 되돌리기</button>
      <button id="clear-edges" ${builderEdges.length ? "" : "disabled"}>선 모두 지우기</button>
    </div>
    <p id="tool-help" class="tool-help">빈 곳을 눌러 점을 추가해요. 점은 최대 12개까지 만들 수 있어요.</p>
    <div class="board">${graphMarkup(builderNodes, builderEdges)}</div>
    <p id="builder-notice" class="status">${esc(builderNotice)}</p>
    <p id="builder-summary" class="summary"></p>
    <label for="puzzle-name">그림 이름</label>
    <input id="puzzle-name" maxlength="40" placeholder="예: 우리 집 강아지" value="${esc(puzzleName)}">
    <button id="complete-save" ${builderInfo().possible ? "" : "disabled"}>완료하고 저장하기</button>
  </section>`;

  const svg = document.getElementById("board");
  const help = document.getElementById("tool-help");
  const helpText = {
    add: "빈 곳을 눌러 점을 추가해요. 점은 최대 12개까지 만들 수 있어요.",
    move: "점 위에서 누른 채 끌면 원하는 위치로 옮길 수 있어요.",
    connect: "한 점에서 다른 점까지 누른 채 끌어 선을 이어요."
  };
  for (const button of document.querySelectorAll(".tool")) {
    button.addEventListener("click", () => {
      tool = button.dataset.tool;
      document.querySelectorAll(".tool").forEach(item => item.classList.toggle("active", item === button));
      help.textContent = helpText[tool];
    });
  }

  let movingNode = null;
  let linkingNode = null;
  const preview = document.getElementById("preview");
  svg.addEventListener("pointerdown", event => {
    const nodeElement = event.target.closest(".node");
    if (tool === "add" && !nodeElement && builderNodes.length < 12) {
      const point = toSvgPoint(svg, event);
      builderNodes.push({id: String(nextNodeId++), x: Math.max(25, Math.min(475, point.x)), y: Math.max(25, Math.min(355, point.y))});
      builderNotice = "";
      showBuilder();
      return;
    }
    if (tool === "add" && !nodeElement) {
      builderNotice = "점은 최대 12개까지 만들 수 있어요.";
      showBuilder();
      return;
    }
    if (!nodeElement) return;
    if (tool === "move") {
      movingNode = builderNodes.find(node => node.id === nodeElement.dataset.id);
      if (movingNode) svg.setPointerCapture(event.pointerId);
    } else if (tool === "connect") {
      linkingNode = nodeElement.dataset.id;
      const start = builderNodes.find(node => node.id === linkingNode);
      preview.setAttribute("x1", start.x);
      preview.setAttribute("y1", start.y);
      preview.setAttribute("x2", start.x);
      preview.setAttribute("y2", start.y);
      preview.setAttribute("visibility", "visible");
      svg.setPointerCapture(event.pointerId);
    }
    event.preventDefault();
  });
  svg.addEventListener("pointermove", event => {
    const point = toSvgPoint(svg, event);
    if (movingNode) {
      movingNode.x = Math.max(25, Math.min(475, point.x));
      movingNode.y = Math.max(25, Math.min(355, point.y));
      syncBuilderSvg(svg);
    }
    if (linkingNode) {
      preview.setAttribute("x2", point.x);
      preview.setAttribute("y2", point.y);
    }
  });
  svg.addEventListener("pointerup", event => {
    if (movingNode) {
      movingNode = null;
      builderNotice = "";
      updateBuilderSummary();
    }
    if (linkingNode) {
      const point = toSvgPoint(svg, event);
      const target = nearestNode(builderNodes, point, 25);
      const from = linkingNode;
      linkingNode = null;
      preview.setAttribute("visibility", "hidden");
      if (target && target.id !== from) {
        const duplicate = builderEdges.some(edge =>
          (edge[0] === from && edge[1] === target.id) || (edge[1] === from && edge[0] === target.id)
        );
        if (duplicate) builderNotice = "이미 이어진 점이에요. 다른 점을 골라 주세요.";
        else {
          builderEdges.push([from, target.id]);
          builderNotice = "";
        }
        showBuilder();
      } else {
        builderNotice = "다른 점까지 끌어 선을 이어 주세요.";
        document.getElementById("builder-notice").textContent = builderNotice;
        updateBuilderSummary();
      }
    }
  });
  svg.addEventListener("pointercancel", () => {
    movingNode = null;
    linkingNode = null;
    preview.setAttribute("visibility", "hidden");
  });

  document.getElementById("undo-edge").addEventListener("click", () => {
    builderEdges.pop();
    showBuilder();
  });
  document.getElementById("clear-edges").addEventListener("click", () => {
    builderEdges = [];
    showBuilder();
  });
  document.getElementById("puzzle-name").addEventListener("input", event => {
    puzzleName = event.target.value;
    updateBuilderSummary();
  });
  document.getElementById("complete-save").addEventListener("click", () => {
    const info = builderInfo();
    const name = document.getElementById("puzzle-name").value.trim();
    if (!info.possible || !name) return;
    window.parent.postMessage({
      type: "one-stroke:save",
      puzzle: {
        name,
        nodes: builderNodes.map(node => [node.id, [node.x, node.y]]),
        edges: builderEdges.map(edge => [...edge])
      }
    }, "*");
  });
  updateBuilderSummary();
}

function builderInfo() {
  return graphInfo(builderNodes, builderEdges);
}

function updateBuilderSummary() {
  const summary = document.getElementById("builder-summary");
  const completeButton = document.getElementById("complete-save");
  const nameInput = document.getElementById("puzzle-name");
  if (!summary || !completeButton || !nameInput) return;
  const info = builderInfo();
  completeButton.disabled = !info.possible || !nameInput.value.trim();
  if (!builderEdges.length) {
    summary.textContent = "점을 연결하면 한붓으로 그릴 수 있는지 알려드려요.";
  } else if (!info.connected) {
    summary.textContent = "선으로 만든 부분들이 떨어져 있어요. 모두 이어 주세요.";
  } else if (info.possible) {
    summary.textContent = `한붓 가능! 홀수 점 ${info.odd.length}개 · 선 ${builderEdges.length}개`;
  } else {
    summary.textContent = `아직 어려워요. 홀수 점이 ${info.odd.length}개예요. 0개 또는 2개가 되도록 바꿔 보세요.`;
  }
}

if (APP_MODE === "builder") showBuilder();
else showGame();
</script>
</body>
</html>"""
    stage_data = [
        {
            **stage,
            "nodes": [[node, list(point)] for node, point in stage["nodes"].items()],
        }
        for stage in STAGES
    ]
    if puzzle:
        stage_data.append(
            {
                "id": puzzle["id"],
                "icon": "✨",
                "number": None,
                "title": puzzle["name"],
                "description": "내가 저장한 그림이에요. 붓을 떼지 않고 완성해 보세요.",
                "hint": "처음 점을 잘 고르고, 이미 그은 선은 다시 지나가지 않아요.",
                "nodes": puzzle["nodes"],
                "edges": puzzle["edges"],
            }
        )
        initial_stage_id = puzzle["id"]

    page_html = (
        template
        .replace("__MODE__", json.dumps(mode))
        .replace("__STAGES__", json.dumps(stage_data, ensure_ascii=False))
        .replace("__INITIAL_STAGE_ID__", json.dumps(initial_stage_id))
    )
    return ONE_STROKE_CANVAS(html=page_html, key=key, default=None)


def header(page):
    left, right = st.columns([5, 1])
    with left:
        st.markdown(
            '<div class="masthead"><div class="seal">🖌️</div>'
            '<div><div class="brand">한붓 탐험대</div>'
            '<div class="brand-sub">붓끝으로 이어 가는 재미있는 수학</div></div></div>',
            unsafe_allow_html=True,
        )
    with right:
        if page != "home" and st.button("🏠 처음으로", key="home_button"):
            go_to("home")
            st.rerun()


def home_page():
    st.markdown("# 한 번도 떼지 않고, 모두 그려 볼까?")
    st.markdown(
        '<div class="brush-line"></div><p class="small-note">'
        "붓을 종이에서 떼지 않고, 같은 선은 두 번 지나지 않는 한붓그리기!"
        " 네 가지 탐험 중 하나를 골라 시작해요.</p>",
        unsafe_allow_html=True,
    )
    choices = [
        ("🧩", "난이도별 한붓그리기 하러 가기", "쉬운 그림부터 어려운 그림까지 단계별로 도전해요.", "levels"),
        ("📜", "한붓그리기 원리 알아보기", "어떤 그림을 한 번에 그릴 수 있는지 비밀을 찾아요.", "learn"),
        ("✨", "나만의 한붓그리기 만들어보기", "점을 잇고 선을 그어 나만의 문제를 만들어요.", "builder"),
        ("📚", "내가 만든 한붓그리기 하러 가기", "저장한 그림을 다시 열어 직접 풀어봐요.", "saved"),
    ]
    columns = st.columns(2)
    for index, (icon, title, description, page) in enumerate(choices):
        column = columns[index % len(columns)]
        with column:
            st.markdown(
                f'<div class="ink-card"><div style="font-size:30px">{icon}</div>'
                f'<h3>{title}</h3><p>{description}</p></div>',
                unsafe_allow_html=True,
            )
            if st.button("여기로 가기 →", key=f"home_{page}", width="stretch"):
                go_to(page)
                st.rerun()
    st.markdown("")
    st.info("한붓그리기는 놀이처럼 즐기며 짝수와 홀수, 길 찾기를 배우는 수학 퍼즐이에요.")


def levels_page():
    st.title("단계별 한붓그리기")
    st.caption("각 그림의 선을 한 번씩만 지나가며 완성해 보세요.")
    for level_name, subtitle, description, icon in LEVELS:
        st.markdown(f"## {icon} {level_name} · {subtitle}")
        st.markdown(f'<p class="small-note">{description}</p>', unsafe_allow_html=True)
        stages = [stage for stage in STAGES if stage["level"] == level_name]
        columns = st.columns(2)
        for column, stage in zip(columns, stages):
            with column:
                st.markdown(
                    f'<div class="ink-card"><b>{stage["icon"]} {stage["number"]}단계 · {stage["title"]}</b>'
                    f'<p>{stage["description"]}</p><small>난이도: {stage["difficulty"]}</small></div>',
                    unsafe_allow_html=True,
                )
                if st.button(
                    f'{stage["number"]}단계 도전하기 →',
                    key=f'open_stage_{stage["id"]}',
                    width="stretch",
                ):
                    st.session_state["current_stage"] = stage["id"]
                    st.session_state.pop("selected_puzzle", None)
                    go_to("play")
                    st.rerun()


def learn_page():
    st.title("한붓그리기의 비밀")
    st.markdown(
        "한붓그리기는 **붓을 떼지 않고**, 그림의 **같은 선을 두 번 지나지 않으면서** "
        "모든 선을 그리는 놀이예요."
    )
    st.markdown("## 점에서 만나는 선의 수를 세어 봐요")
    st.markdown(
        "선이 만나는 점을 **꼭짓점**, 그 점에 이어진 선의 개수를 **차수**라고 해요. "
        "꼭짓점마다 차수가 짝수인지 홀수인지 살펴보면 한붓그리기 가능성을 알 수 있어요."
    )
    st.markdown(
        """
        <div class="ink-card">
        <h3>기억할 규칙</h3>
        <p>🟢 홀수 차수인 점이 <b>0개</b>라면: 어디서 시작해도 출발점으로 돌아올 수 있어요.</p>
        <p>🟠 홀수 차수인 점이 <b>2개</b>라면: 한 홀수 점에서 시작해 다른 홀수 점에서 끝나요.</p>
        <p>🔴 홀수 차수인 점이 <b>그 밖의 개수</b>라면: 모든 선을 한 번씩 그릴 수 없어요.</p>
        <p>선들이 서로 이어져 있는지도 확인해야 해요.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("")
    left, right = st.columns(2)
    with left:
        st.markdown("### 🧠 왜 그럴까요?")
        st.write(
            "시작점과 끝점이 아닌 곳은 들어온 만큼 다시 나가야 해요. "
            "그래서 그 점에 붙은 선은 짝수 개여야 하지요. "
            "시작점과 끝점만 홀수 개의 선을 가질 수 있어요."
        )
    with right:
        st.markdown("### 🔍 그림을 볼 때 순서")
        st.write(
            "1. 선이 만나는 점마다 선의 개수를 세어요.\n"
            "2. 홀수 개의 선이 붙은 점을 찾아요.\n"
            "3. 홀수 점이 0개 또는 2개이고, 그림이 이어져 있는지 확인해요."
        )
    if st.button("배운 원리로 퍼즐 풀기 →", key="learn_to_levels"):
        go_to("levels")
        st.rerun()


def builder_page():
    st.title("나만의 한붓그리기 만들기")
    st.caption("점을 추가하고 자리를 옮긴 뒤, 마우스로 선을 이어 그림을 완성해 보세요.")
    result = interactive_experience("builder", key="builder_component")
    if result is not None:
        try:
            puzzle = save_custom_puzzle(result)
        except ValueError as error:
            st.error(str(error))
            return
        st.session_state["saved_puzzle_notice"] = puzzle["name"]
        go_to("saved")
        st.rerun()


def saved_page():
    st.title("내가 만든 한붓그리기")
    st.caption("완성 버튼을 눌러 저장한 그림은 이 저장소에 보관돼요.")
    try:
        puzzles = load_custom_puzzles()
    except ValueError as error:
        st.error(str(error))
        return

    notice = st.session_state.pop("saved_puzzle_notice", None)
    if notice:
        st.success(f"'{notice}' 그림을 저장했어요!")
    if not puzzles:
        st.info("아직 저장한 그림이 없어요. 먼저 나만의 그림을 만들어 보세요.")
        if st.button("그림 만들러 가기 →", key="saved_to_builder"):
            go_to("builder")
            st.rerun()
        return

    columns = st.columns(2)
    for index, puzzle in enumerate(puzzles):
        with columns[index % len(columns)]:
            st.markdown(
                f'<div class="ink-card"><b>✨ {escape(puzzle["name"])}</b>'
                f'<p>점 {len(puzzle["nodes"])}개 · 선 {len(puzzle["edges"])}개</p>'
                    f'<small>저장 시각: {escape(puzzle["saved_at"])}</small></div>',
                unsafe_allow_html=True,
            )
            if st.button(
                f'{puzzle["name"]} 풀러 가기 →',
                key=f'play_saved_{puzzle["id"]}',
                width="stretch",
            ):
                st.session_state["selected_puzzle"] = puzzle
                go_to("play")
                st.rerun()
    if st.button("새 그림 만들기 →", key="saved_new_builder"):
        go_to("builder")
        st.rerun()


def play_page():
    puzzle = st.session_state.get("selected_puzzle")
    if puzzle:
        interactive_experience(
            "saved",
            puzzle=puzzle,
            key=f'saved_canvas_{puzzle["id"]}',
        )
        return

    stage_id = st.session_state.get("current_stage", STAGES[0]["id"])
    interactive_experience("stage", stage_id)


if "page" not in st.session_state:
    st.session_state["page"] = "home"

current_page = st.session_state["page"]
header(current_page)

if current_page == "home":
    home_page()
elif current_page == "levels":
    levels_page()
elif current_page == "learn":
    learn_page()
elif current_page == "builder":
    builder_page()
elif current_page == "play":
    play_page()
elif current_page == "saved":
    saved_page()
else:
    go_to("home")
    st.rerun()
