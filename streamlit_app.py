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
PROGRESS_STORE = Path(__file__).parent / "data" / "achievement_progress.json"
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
        "description": "열두 개의 점과 스무 개의 길이로 이루어진 격자 도전이에요.",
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

flower_nodes = {
    f"P{index + 1}": (
        round(250 + 150 * math.cos(-math.pi / 2 + 2 * math.pi * index / 12), 2),
        round(190 + 150 * math.sin(-math.pi / 2 + 2 * math.pi * index / 12), 2),
    )
    for index in range(12)
}
flower_nodes["O"] = (250, 190)
flower_edges = [
    edge
    for index in range(6)
    for edge in (
        ("O", f"P{index * 2 + 1}"),
        (f"P{index * 2 + 1}", f"P{index * 2 + 2}"),
        (f"P{index * 2 + 2}", "O"),
    )
]
STAGES.append(
    {
        "id": "4-1",
        "level": "달인",
        "number": 7,
        "icon": "🌸",
        "title": "여섯 겹 꽃잎 먹물 문양",
        "difficulty": "매우 어려움",
        "description": "가운데 점을 공유하는 여섯 꽃잎 고리를 이어 그려요.",
        "hint": "가운데 점과 꽃잎 끝에서 만나는 선의 수를 세어 보세요.",
        "nodes": flower_nodes,
        "edges": flower_edges,
    }
)

star_nodes = {
    f"S{index + 1}": (
        round(250 + 155 * math.cos(-math.pi / 2 + 2 * math.pi * index / 8), 2),
        round(190 + 155 * math.sin(-math.pi / 2 + 2 * math.pi * index / 8), 2),
    )
    for index in range(8)
}
star_edges = [
    (f"S{index + 1}", f"S{(index + step) % 8 + 1}")
    for step in (1, 3)
    for index in range(8)
]
STAGES.append(
    {
        "id": "4-2",
        "level": "달인",
        "number": 8,
        "icon": "✳️",
        "title": "두 겹 별자리 문양",
        "difficulty": "도전",
        "description": "여덟 개의 점으로 만든 두 겹 별의 길 16개를 이어 보세요.",
        "hint": "바깥 별을 따라가고 안쪽 별의 선도 하나씩 찾아보세요. 모든 점에서 선이 네 방향으로 만나요.",
        "nodes": star_nodes,
        "edges": star_edges,
    }
)

def add_cycle_stage(stage_id, number, level, icon, title, difficulty, description, hint, nodes, cycles):
    edges = []
    seen_edges = set()
    for cycle in cycles:
        if len(cycle) < 3 or len(set(cycle)) != len(cycle):
            raise ValueError(f"{title} contains an invalid loop.")
        for index, node in enumerate(cycle):
            next_node = cycle[(index + 1) % len(cycle)]
            edge_key = frozenset((node, next_node))
            if node not in nodes or next_node not in nodes or edge_key in seen_edges:
                raise ValueError(f"{title} contains a missing point or repeated line.")
            seen_edges.add(edge_key)
            edges.append((node, next_node))

    STAGES.append(
        {
            "id": stage_id,
            "level": level,
            "number": number,
            "icon": icon,
            "title": title,
            "difficulty": difficulty,
            "description": description,
            "hint": hint,
            "nodes": nodes,
            "edges": edges,
        }
    )


add_cycle_stage(
    "5-1", 9, "고수", "⛵", "돛을 단 종이배", "도전",
    "선체와 두 장의 돛을 이어 그려 보세요.",
    "돛과 배가 만나는 점에서 다른 고리로 옮겨 갈 수 있어요.",
    {
        "A": (65, 265), "B": (130, 320), "C": (370, 320), "D": (435, 265),
        "E": (390, 285), "F": (110, 285), "G": (180, 90), "H": (180, 245),
        "I": (325, 120), "J": (325, 245), "K": (105, 175), "L": (145, 210),
    },
    [["A", "B", "C", "D", "E", "F"], ["F", "G", "H"], ["H", "I", "J", "K"], ["F", "K", "L"]],
)
add_cycle_stage(
    "5-2", 10, "고수", "🚀", "우주 로켓", "도전",
    "로켓 몸통과 양쪽 날개, 둥근 창을 지나가요.",
    "몸통과 날개, 창은 모두 한붓으로 이어지는 작은 고리예요.",
    {
        "A": (250, 45), "B": (305, 110), "C": (320, 235), "D": (290, 300),
        "E": (250, 345), "F": (210, 300), "G": (180, 235), "H": (195, 110),
        "I": (390, 285), "J": (315, 270), "K": (110, 285), "L": (185, 270),
        "M": (280, 125), "N": (250, 150),
    },
    [
        ["A", "B", "C", "D", "E", "F", "G", "H"],
        ["C", "I", "J"], ["G", "K", "L"], ["B", "M", "N"],
    ],
)
add_cycle_stage(
    "5-3", 11, "고수", "🫖", "찻주전자와 김", "도전",
    "주전자 몸통과 주둥이, 손잡이, 김을 모두 그려요.",
    "몸통의 점마다 작은 고리들이 붙어 있어요.",
    {
        "A": (180, 105), "B": (280, 105), "C": (345, 155), "D": (355, 245),
        "E": (300, 290), "F": (170, 290), "G": (115, 245), "H": (125, 155),
        "I": (355, 160), "J": (435, 120), "K": (425, 205),
        "L": (115, 165), "M": (55, 120), "N": (60, 220),
        "O": (175, 85), "P": (230, 55), "Q": (285, 85),
        "R": (210, 65), "S": (250, 30), "T": (285, 65),
    },
    [
        ["A", "B", "C", "D", "E", "F", "G", "H"],
        ["C", "I", "J", "K"], ["G", "L", "M", "N"],
        ["A", "O", "P", "Q"], ["P", "R", "S", "T"],
    ],
)
add_cycle_stage(
    "5-4", 12, "고수", "🏮", "달빛 등불", "도전",
    "등불의 테두리와 안쪽 무늬, 아래 장식을 이어 보세요.",
    "등불 테두리에서 시작해 안쪽 고리를 빠짐없이 찾아요.",
    {
        "A": (190, 75), "B": (310, 75), "C": (365, 140), "D": (365, 250),
        "E": (310, 315), "F": (190, 315), "G": (135, 250), "H": (135, 140),
        "I": (250, 35), "J": (330, 75), "K": (250, 115), "L": (170, 75),
        "M": (250, 355), "N": (220, 325), "O": (280, 325),
        "P": (135, 170), "Q": (180, 195), "R": (155, 225),
        "S": (365, 170), "T": (320, 195), "U": (345, 225),
    },
    [
        ["A", "B", "C", "D", "E", "F", "G", "H"],
        ["A", "I", "J", "K", "L"], ["E", "M", "N", "O"],
        ["H", "P", "Q", "R"], ["C", "S", "T", "U"],
    ],
)
add_cycle_stage(
    "5-5", 13, "고수", "🦉", "숲속 부엉이", "어려움",
    "부엉이 얼굴과 두 눈, 날개와 부리를 한 번에 그려요.",
    "얼굴의 여러 부분이 만나는 점에서 다른 고리로 이어 보세요.",
    {
        "A": (250, 45), "B": (335, 85), "C": (375, 175), "D": (350, 280),
        "E": (250, 330), "F": (150, 280), "G": (125, 175), "H": (165, 85),
        "I": (195, 145), "J": (225, 145), "K": (275, 145), "L": (305, 145),
        "M": (250, 185), "N": (220, 220),
        "P": (125, 200), "Q": (75, 235), "R": (150, 250),
        "S": (375, 200), "T": (350, 250), "U": (425, 235),
    },
    [
        ["A", "B", "C", "D", "E", "F", "G", "H"],
        ["B", "I", "J"], ["F", "K", "L"], ["A", "M", "N"],
        ["G", "P", "Q", "R"], ["C", "S", "T", "U"],
    ],
)
add_cycle_stage(
    "5-6", 14, "고수", "🚲", "씽씽 자전거", "어려움",
    "두 바퀴와 자전거 몸체, 안장과 손잡이를 이어 보세요.",
    "두 바퀴는 몸체를 통해 연결돼요. 선이 많은 만큼 천천히 생각해요.",
    {
        **{
            f"L{index + 1}": (
                round(130 + 55 * math.cos(-math.pi / 2 + 2 * math.pi * index / 8), 2),
                round(250 + 55 * math.sin(-math.pi / 2 + 2 * math.pi * index / 8), 2),
            )
            for index in range(8)
        },
        **{
            f"R{index + 1}": (
                round(370 + 55 * math.cos(-math.pi / 2 + 2 * math.pi * index / 8), 2),
                round(250 + 55 * math.sin(-math.pi / 2 + 2 * math.pi * index / 8), 2),
            )
            for index in range(8)
        },
        "S": (205, 145), "C": (250, 250), "H": (305, 145),
        "A": (180, 130), "B": (225, 130), "D": (280, 130), "E": (330, 130),
    },
    [
        [f"L{index + 1}" for index in range(8)],
        [f"R{index + 1}" for index in range(8)],
        ["L3", "S", "C", "H", "R7", "R5", "L5"],
        ["S", "A", "B"], ["H", "D", "E"],
    ],
)

def add_radial_stage(stage_id, number, icon, title, difficulty, description, hint, point_count, steps):
    nodes = {
        f"P{index + 1}": (
            round(250 + 150 * math.cos(-math.pi / 2 + 2 * math.pi * index / point_count), 2),
            round(190 + 150 * math.sin(-math.pi / 2 + 2 * math.pi * index / point_count), 2),
        )
        for index in range(point_count)
    }
    cycles = []
    for step in steps:
        cycle_count = math.gcd(point_count, step)
        cycle_length = point_count // cycle_count
        cycles.extend(
            [
                f"P{(start + offset * step) % point_count + 1}"
                for offset in range(cycle_length)
            ]
            for start in range(cycle_count)
        )
    add_cycle_stage(
        stage_id, number, "명인", icon, title, difficulty, description, hint, nodes, cycles
    )


def add_petal_stage(stage_id, number, title, petal_count):
    nodes = {"O": (250, 190)}
    cycles = []
    for index in range(petal_count):
        angle = -math.pi / 2 + 2 * math.pi * index / petal_count
        first_node = f"A{index + 1}"
        second_node = f"B{index + 1}"
        nodes[first_node] = (
            round(250 + 145 * math.cos(angle - 0.12), 2),
            round(190 + 145 * math.sin(angle - 0.12), 2),
        )
        nodes[second_node] = (
            round(250 + 145 * math.cos(angle + 0.12), 2),
            round(190 + 145 * math.sin(angle + 0.12), 2),
        )
        cycles.append(["O", first_node, second_node])
    add_cycle_stage(
        stage_id, number, "명인", "🌸", f"{petal_count}잎 연꽃 문양", "도전",
        f"가운데 점을 둘러싼 {petal_count}개의 꽃잎 고리를 모두 그려요.",
        "꽃잎마다 세 선으로 된 작은 고리가 있어요. 가운데 점을 여러 번 지나도 괜찮아요.",
        nodes, cycles,
    )


add_petal_stage("6-1", 15, "여섯잎 연꽃 문양", 6)
add_petal_stage("6-2", 16, "여덟잎 연꽃 문양", 8)
add_radial_stage(
    "6-3", 17, "✺", "먹물 별바퀴", "도전",
    "여덟 꼭짓점에 이어진 바깥 고리와 별 고리를 모두 지나가요.",
    "별 모양 선이 교차하는 점마다 길이 몇 개씩 만나는지 살펴보세요.",
    8, [1, 3],
)
add_radial_stage(
    "6-4", 18, "✴️", "열 꼭짓점 별", "어려움",
    "열 개의 점으로 만든 두 겹 별길을 따라가요.",
    "두 별길이 모든 꼭짓점을 지나며 서로 만나요.",
    10, [1, 3],
)
add_radial_stage(
    "6-5", 19, "🌟", "열두 꼭짓점 별자리", "어려움",
    "열두 점을 잇는 바깥 원과 안쪽 별을 한 번에 그려요.",
    "홀수 점이 있는지 먼저 찾아 시작점을 골라 보세요.",
    12, [1, 5],
)
add_radial_stage(
    "6-6", 20, "💠", "열두 갈래 수정 문양", "어려움",
    "열두 꼭짓점의 바깥 테두리와 안쪽 고리 세 개를 이어요.",
    "먼저 바깥 테두리를 따라가고, 남은 고리들을 차근차근 찾아요.",
    12, [1, 3],
)

LEVELS = [
    ("새싹", "한붓그리기의 첫걸음", "물고기와 나비를 먹물 선으로 그려요.", "🌱"),
    ("도전", "생각을 모아 도전!", "집과 우산의 여러 길을 차근차근 찾아요.", "🎋"),
    ("달인", "먹물 달인 코스", "고양이와 꽃 문양, 두 겹 별자리까지 도전해요.", "🏮"),
    ("고수", "먹물 고수 코스", "배와 로켓, 주전자와 부엉이까지 그려 봐요.", "🪷"),
    ("명인", "기하학 문양 도전", "연꽃과 별, 복잡한 대칭 문양을 완성해요.", "✨"),
]

MISSIONS = [
    {
        "name": "첫 붓길",
        "description": "단계 퍼즐 하나를 완성해요.",
        "reward": "한붓 새싹",
        "kind": "stages",
        "target": 1,
    },
    {
        "name": "원리 탐험",
        "description": "한붓그리기의 원리 화면을 살펴봐요.",
        "reward": "원리 탐구자",
        "kind": "flag",
        "field": "learned_principles",
    },
    {
        "name": "나만의 그림",
        "description": "직접 만든 퍼즐을 저장해요.",
        "reward": "창작 화가",
        "kind": "flag",
        "field": "created_custom_puzzle",
    },
    {
        "name": "다섯 그림 정복",
        "description": "단계 퍼즐 다섯 개를 완성해요.",
        "reward": "붓끝 탐험가",
        "kind": "stages",
        "target": 5,
    },
    {
        "name": "모든 단계 정복",
        "description": f"단계 퍼즐 {len(STAGES)}개를 모두 완성해요.",
        "reward": "한붓 명인",
        "kind": "stages",
        "target": len(STAGES),
    },
]


def load_progress():
    if not PROGRESS_STORE.exists():
        return {
            "completed_stage_ids": [],
            "learned_principles": False,
            "created_custom_puzzle": False,
        }
    try:
        progress = json.loads(PROGRESS_STORE.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("미션 기록 파일을 읽지 못했어요.") from error
    if not isinstance(progress, dict):
        raise ValueError("미션 기록 파일의 형식이 올바르지 않아요.")

    completed_stage_ids = progress.get("completed_stage_ids", [])
    valid_stage_ids = {stage["id"] for stage in STAGES}
    if (
        not isinstance(completed_stage_ids, list)
        or any(not isinstance(stage_id, str) or stage_id not in valid_stage_ids for stage_id in completed_stage_ids)
    ):
        raise ValueError("완료한 단계 기록의 형식이 올바르지 않아요.")

    flags = {}
    for field in ("learned_principles", "created_custom_puzzle"):
        value = progress.get(field, False)
        if type(value) is not bool:
            raise ValueError("미션 진행 기록의 형식이 올바르지 않아요.")
        flags[field] = value
    return {
        "completed_stage_ids": list(dict.fromkeys(completed_stage_ids)),
        **flags,
    }


def save_progress(progress):
    temporary_path = PROGRESS_STORE.with_name(
        f".{PROGRESS_STORE.name}.{uuid.uuid4().hex}.tmp"
    )
    try:
        PROGRESS_STORE.parent.mkdir(parents=True, exist_ok=True)
        temporary_path.write_text(
            json.dumps(progress, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        temporary_path.replace(PROGRESS_STORE)
    except OSError as error:
        raise ValueError("미션 기록을 저장하지 못했어요.") from error
    finally:
        temporary_path.unlink(missing_ok=True)


def get_mission_progress(mission, progress):
    if mission["kind"] == "stages":
        current = min(len(progress["completed_stage_ids"]), mission["target"])
        target = mission["target"]
    else:
        current = int(progress[mission["field"]])
        target = 1
    return current, target, current >= target


def get_earned_titles(progress):
    return [
        mission["reward"]
        for mission in MISSIONS
        if get_mission_progress(mission, progress)[2]
    ]


def complete_stage_mission(stage_id):
    if stage_id not in {stage["id"] for stage in STAGES}:
        raise ValueError("완료한 단계 정보를 확인할 수 없어요.")
    progress = load_progress()
    previous_titles = set(get_earned_titles(progress))
    if stage_id in progress["completed_stage_ids"]:
        return []
    progress["completed_stage_ids"].append(stage_id)
    stage_order = {stage["id"]: index for index, stage in enumerate(STAGES)}
    progress["completed_stage_ids"].sort(key=stage_order.__getitem__)
    save_progress(progress)
    return [title for title in get_earned_titles(progress) if title not in previous_titles]


def complete_flag_mission(field):
    if field not in ("learned_principles", "created_custom_puzzle"):
        raise ValueError("미션 정보를 확인할 수 없어요.")
    progress = load_progress()
    previous_titles = set(get_earned_titles(progress))
    if progress[field]:
        return []
    progress[field] = True
    save_progress(progress)
    return [title for title in get_earned_titles(progress) if title not in previous_titles]


def render_missions():
    try:
        progress = load_progress()
    except ValueError as error:
        st.error(str(error))
        return None

    completed_titles = get_earned_titles(progress)
    title_markup = (
        "".join(f'<span class="earned-title">🎖️ {escape(title)}</span>' for title in completed_titles)
        or '<span class="title-empty">아직 획득한 칭호가 없어요. 첫 미션에 도전해 보세요!</span>'
    )
    st.markdown("## 🎖️ 미션과 칭호")
    st.markdown(
        f'<div class="earned-titles"><b>획득한 칭호</b>{title_markup}</div>',
        unsafe_allow_html=True,
    )

    cards = []
    for mission in MISSIONS:
        current, target, done = get_mission_progress(mission, progress)
        percent = round(current / target * 100)
        state = "완료 ✓" if done else f"진행 중 · {current}/{target}"
        cards.append(
            f'<div class="mission-card">'
            f'<div class="mission-heading"><b>{escape(mission["name"])}</b><span>{state}</span></div>'
            f'<p>{escape(mission["description"])}</p>'
            f'<div class="mission-meter"><span style="width:{percent}%"></span></div>'
            f'<small>보상 칭호 · {escape(mission["reward"])}</small></div>'
        )
    st.markdown(
        f'<div class="mission-grid">{"".join(cards)}</div>',
        unsafe_allow_html=True,
    )
    return progress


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
    :root { --ink: #25231f; --paper: #f4f3e8; --vermillion: #a63d2f; --gold: #c99a45; }
    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(ellipse at 50% 45%, rgba(255,255,249,.58), transparent 60%),
            radial-gradient(ellipse at 92% 18%, rgba(91,79,56,.1), transparent 26%),
            radial-gradient(ellipse at 7% 76%, rgba(91,79,56,.09), transparent 22%),
            repeating-linear-gradient(2deg, transparent 0 6px, rgba(131,119,91,.045) 7px, transparent 8px 14px),
            repeating-linear-gradient(91deg, transparent 0 17px, rgba(131,119,91,.032) 18px, transparent 19px 29px),
            repeating-linear-gradient(177deg, transparent 0 41px, rgba(255,255,255,.25) 42px, transparent 44px 68px),
            radial-gradient(ellipse at 24% 62%, rgba(168,155,126,.075), transparent 19%),
            radial-gradient(ellipse at 78% 24%, rgba(168,155,126,.07), transparent 23%),
            radial-gradient(circle at 13% 17%, rgba(91,79,56,.09) 0 1px, transparent 2px),
            radial-gradient(circle at 18% 21%, rgba(91,79,56,.07) 0 3px, transparent 4px),
            radial-gradient(circle at 86% 76%, rgba(91,79,56,.08) 0 2px, transparent 3px),
            #f4f3e8;
        color: var(--ink);
        font-family: 'Gowun Batang', 'Gungsuh', '궁서', serif;
        font-weight: 500;
    }
    [data-testid="stAppViewContainer"]::before {
        content: "";
        position: fixed;
        z-index: 0;
        pointer-events: none;
        width: min(82vw, 1100px);
        height: 190px;
        top: 23vh;
        right: -210px;
        transform: rotate(-34deg);
        opacity: .42;
        clip-path: polygon(0 49%, 4% 41%, 17% 30%, 21% 15%, 27% 19%, 30% 36%, 96% 43%, 100% 47%, 100% 53%, 96% 57%, 30% 64%, 27% 81%, 21% 85%, 17% 70%, 4% 59%);
        background:
            repeating-linear-gradient(92deg, transparent 0 2px, rgba(255,245,219,.22) 3px, rgba(31,25,17,.18) 4px, transparent 6px 10px),
            radial-gradient(ellipse at 26% 50%, rgba(12,11,9,.85) 0 2%, transparent 6%),
            linear-gradient(90deg, #100f0d 0 4%, #30291f 8%, #171511 17%, #b7a177 20%, #5e513f 22%, #d5c7a6 24%, #786042 26%, #986d3c 30%, #d6b77c 37%, #7d552f 40%, #c7a36a 52%, #81572f 57%, #c49c61 73%, #77512e 78%, #c29a60 91%, #67472c 99%);
        box-shadow: inset 0 8px 12px rgba(255,246,220,.2), inset 0 -12px 16px rgba(27,20,13,.4);
        filter: drop-shadow(0 20px 17px rgba(37,35,31,.28));
    }
    [data-testid="stAppViewContainer"]::before { background-blend-mode: soft-light, multiply; }
    [data-testid="stAppViewContainer"]::after {
        content: "";
        position: fixed;
        z-index: 0;
        inset: 0;
        pointer-events: none;
        opacity: .48;
        background:
            url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxMjAwIDgwMCI+PGcgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMzQzOTJlIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiPjxnIG9wYWNpdHk9Ii41NSIgc3Ryb2tlLXdpZHRoPSI1Ij48cGF0aCBkPSJNLTMwIDk4IEMxMTAgMTIyIDIxMCAxOTAgMzQyIDIxMyBDMzkwIDIyMiA0MzUgMjIyIDQ4OCAyMTEiLz48cGF0aCBkPSJNNDQgMTE3UTE4IDc0IDUgNDFRNDEgNjEgNTQgMTE5TTg3IDEzNVE3NiA4OSA4MyA1M1ExMTEgODcgMTAxIDE0NU0xMzQgMTU2UTEyNyAxMTEgMTQ1IDc5UTE2NCAxMjIgMTQ5IDE2Nk0xODIgMTc2UTE4MiAxMzEgMjA3IDEwNVEyMTggMTQ0IDE5NSAxODRNMjM2IDE5NFEyNDEgMTUzIDI3MSAxMzFRMjc0IDE3MCAyNDkgMjAyTTI5MSAyMDdRMzA2IDE3MSAzNDAgMTU4UTMzMyAxOTIgMzA2IDIxNE0zNTEgMjE3UTM3MSAxODggNDA4IDE4MFEzOTUgMjEwIDM2NSAyMjIiLz48L2c+PGcgb3BhY2l0eT0iLjY2IiBzdHJva2Utd2lkdGg9IjgiPjxwYXRoIGQ9Ik0xMDA4IDgyNEMxMDI4IDY4OSAxMDA0IDU2NSAxMDMyIDQzN0MxMDU0IDMzNCAxMDI0IDIyMyAxMDQ1IDEwNUwxMDc2LTI0TTExMjggODMwQzExMDYgNjg2IDExMzcgNTYxIDExMTEgNDQyQzEwOTQgMzU1IDExMjMgMjU0IDExMDggMTU2TDEwODUgNDMiLz48cGF0aCBkPSJNMTAyNyA2MzhRMTA2OSA2NTEgMTExOCA2MzVNMTAyNSA0NjlRMTA2NSA0ODIgMTEyMSA0NjNNMTAzNCAzMDRRMTA3NSAzMTggMTExNSAzMDBNMTA0MyAxNTFRMTA3NyAxNjUgMTEwOSAxNTAiIHN0cm9rZS13aWR0aD0iNSIvPjxwYXRoIGQ9Ik0xMDMwIDQzM1ExMDAxIDQwMSA5NzAgMzkzUTk4NSA0MjkgMTAyOCA0NTBNMTAzMiA0MjlRMTA2OCAzODkgMTA5OCAzODFRMTA4NyA0MjEgMTAzNiA0NDlNMTExNCA0NjVRMTE1NSA0MzAgMTE4NiA0MjlRMTE2OCA0NjQgMTExOCA0ODBNMTExMiA0NTlRMTA3NSA0MzEgMTA1NiAzOThRMTA5NCA0MTMgMTEyMCA0NTJNMTA0MyAzMDZRMTAwOCAyNzMgOTc4IDI2OFE5OTUgMzA3IDEwNDAgMzIzTTEwNDcgMzAxUTEwODEgMjY1IDExMTIgMjU1UTExMDEgMjkzIDEwNTAgMzIwTTExMDcgMTUzUTExNDYgMTIyIDExNzcgMTE5UTExNTkgMTU3IDExMTEgMTY5TTExMDcgMTUxUTEwNzQgMTI2IDEwNTggOTNRMTA5NCAxMDggMTExNSAxNDUiIHN0cm9rZS13aWR0aD0iNCIvPjwvZz48ZyBvcGFjaXR5PSIuNiIgc3Ryb2tlLXdpZHRoPSI1Ij48cGF0aCBkPSJNMTE1IDgxMkMxMjkgNzEwIDE2MyA2MzAgMjA3IDU2Mk0xNTcgODA5QzE3NyA3MTMgMjA2IDY1NyAyNTYgNjAzTTE5OSA4MTRDMjIyIDczOSAyNjAgNjgxIDMxNiA2NDBNMTQ3IDc3MUMxMDUgNzE4IDcyIDY5MCAzNSA2NzlNMTgwIDcwNUMxMjcgNjU5IDk0IDYyMCA2OSA1NzlNMjI4IDc0N0MyNzkgNzExIDMyMSA2OTQgMzY1IDY5ME0yNTUgNjg4QzI5MyA2NDEgMzIyIDYwNSAzNTcgNTg0Ii8+PHBhdGggZD0iTTIwNyA1NjJDMjA1IDUyNSAyMTUgNDkzIDIzOCA0NzZNMjA3IDU2MkMyMzAgNTMxIDI1NiA1MTggMjg2IDUxOE0yMDcgNTYyQzE3NiA1MzkgMTU2IDUxMiAxNTEgNDgyTTIzOCA0NzZRMjI1IDQ1MCAyMzYgNDI5UTI1NiA0NTAgMjQ1IDQ3OE0yMzggNDc2UTI1OSA0NDkgMjgxIDQ0N1EyNzIgNDcyIDI0NSA0ODJNMjM4IDQ3NlEyMDggNDYwIDE5NyA0MzhRMjIzIDQ0MyAyNDEgNDcyTTIzOCA0NzZRMjQwIDQ0NyAyNTggNDMwUTI2NCA0NTUgMjQ1IDQ4MCIgc3Ryb2tlLXdpZHRoPSI0Ii8+PC9nPjwvZz48ZyBmaWxsPSIjMzQzOTJlIiBvcGFjaXR5PSIuNTUiPjxlbGxpcHNlIGN4PSIyMzgiIGN5PSI0NzQiIHJ4PSI4IiByeT0iMTMiLz48Y2lyY2xlIGN4PSIxMDMzIiBjeT0iNjM4IiByPSI1Ii8+PGNpcmNsZSBjeD0iMTAyNyIgY3k9IjQ2OSIgcj0iNSIvPjxjaXJjbGUgY3g9IjEwNDQiIGN5PSIzMDYiIHI9IjUiLz48Y2lyY2xlIGN4PSIxMTE1IiBjeT0iNDY1IiByPSI1Ii8+PC9nPjwvc3ZnPg==") center / cover no-repeat,
            url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 180 180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.78' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='.18'/%3E%3C/svg%3E") 0 0 / 180px 180px repeat,
            url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1200 800'%3E%3Cpath d='M520 545 C480 585 445 625 390 650 C330 678 280 690 225 735 C205 752 190 770 175 790 C220 755 262 750 308 732 C390 700 445 654 490 615 C520 588 545 565 565 535 C548 540 536 543 520 545Z' fill='%23171410' opacity='.42'/%3E%3Cpath d='M215 735 C200 753 190 773 180 795 M240 740 C228 758 216 779 210 798' fill='none' stroke='%23171410' stroke-width='5' stroke-linecap='round' opacity='.24'/%3E%3Ccircle cx='550' cy='530' r='8' fill='%23171410' opacity='.24'/%3E%3Ccircle cx='575' cy='512' r='4' fill='%23171410' opacity='.2'/%3E%3C/svg%3E") center / 100% 100% no-repeat,
            repeating-linear-gradient(178deg, transparent 0 13px, rgba(118,105,78,.04) 14px, transparent 15px 25px),
            radial-gradient(ellipse at 48% 51%, rgba(18,17,14,.18) 0 1%, transparent 1.8%),
            radial-gradient(ellipse at 44% 47%, rgba(18,17,14,.17) 0 .45%, transparent .8%),
            radial-gradient(ellipse at 53% 55%, rgba(18,17,14,.15) 0 .65%, transparent 1%),
            radial-gradient(ellipse at 46% 57%, rgba(18,17,14,.12) 0 .3%, transparent .7%),
            radial-gradient(ellipse at 91% 36%, rgba(18,17,14,.12) 0 .8%, transparent 1.6%),
            radial-gradient(ellipse at 8% 59%, rgba(18,17,14,.1) 0 .7%, transparent 1.5%);
    }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stMain"] { background: transparent; position: relative; z-index: 1; }
    [data-testid="stSidebar"] {
        background:
            repeating-linear-gradient(4deg, transparent 0 8px, rgba(111,98,72,.025) 9px, transparent 10px 18px),
            #efeee3;
    }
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
    .brand-sub { color:#625b50; font-size:14px; font-weight:700; letter-spacing:1px; }
    .st-key-seal_home button {
        display:flex; align-items:center; justify-content:center;
        width:48px; height:48px; min-height:48px; padding:0!important;
        color:#fff9ed!important; background:#a63d2f!important;
        border:3px solid rgba(255,255,255,.25)!important; border-radius:50%!important;
        font-size:25px!important; line-height:1;
    }
    .st-key-seal_home button:hover { background:#872d25!important; }
    .st-key-brand_home button {
        background:transparent!important; border:0!important; color:#25231f!important;
        font-family:'Nanum Brush Script','Gungsuh','궁서',serif!important;
        font-size:34px!important; font-weight:700!important; letter-spacing:2px;
        padding:0!important; min-height:0!important; line-height:1.2;
    }
    .st-key-brand_home button:hover { background:transparent!important; color:#a63d2f!important; }
    .header-rule { border-bottom:1px solid rgba(37,35,31,.2); margin:8px 0 26px; }
    .ink-card {
        border:1px solid rgba(37,35,31,.16); border-radius:12px; padding:20px;
        background:rgba(255,255,248,.82); box-shadow:0 5px 16px rgba(48,39,26,.06);
        min-height:130px;
    }
    .mission-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:12px; margin:12px 0 24px; }
    .mission-card { padding:14px; border:1px solid rgba(37,35,31,.16); border-radius:12px; background:rgba(255,255,248,.86); }
    .mission-heading { display:flex; justify-content:space-between; gap:8px; align-items:center; }
    .mission-heading span { color:#7a6845; font-size:13px; font-weight:700; white-space:nowrap; }
    .mission-card p { margin:8px 0; color:#514b40; font-size:14px; }
    .mission-card small { display:block; margin-top:8px; color:#625b50; font-weight:700; }
    .mission-meter { height:8px; overflow:hidden; border-radius:8px; background:#e2dece; }
    .mission-meter span { display:block; height:100%; border-radius:8px; background:#a63d2f; }
    .earned-titles { display:flex; flex-wrap:wrap; align-items:center; gap:8px; padding:12px; border-radius:10px; background:rgba(201,154,69,.13); }
    .earned-title { padding:5px 10px; border:1px solid rgba(166,61,47,.25); border-radius:18px; background:#fffaf0; color:#7b382c; font-weight:700; }
    .title-empty { color:#625b50; }
    .profile-display { padding:8px 4px; color:#25231f; font-size:17px; font-weight:700; text-align:right; }
    .profile-display .profile-title { color:#8a5422; }
    .stage-card { display:flex; align-items:center; justify-content:space-between; gap:14px; }
    .stage-card-copy { flex:1; }
    .stage-check { flex:none; color:#31734a; font-size:44px; font-weight:900; line-height:1; }
    .paper-frame {
        background:rgba(250,250,241,.88); border:1px solid #d3d1c3;
        border-radius:14px; padding:16px; box-shadow:0 8px 24px rgba(48,39,26,.08);
    }
    .brush-line { height:5px; max-width:110px; background:#25231f; border-radius:50%; transform:rotate(-2deg); margin:10px 0 22px; }
    .small-note { color:#625b50; font-size:15px; font-weight:700; }
    .lesson-grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:14px; margin:18px 0 12px; }
    .lesson-card { padding:16px; border:1px solid rgba(37,35,31,.15); border-radius:14px; background:rgba(255,255,248,.86); text-align:center; box-shadow:0 5px 16px rgba(48,39,26,.05); }
    .lesson-card h3 { margin:4px 0; font-family:'Gowun Batang','Gungsuh','궁서',serif !important; font-size:19px; font-weight:700; }
    .lesson-card p { margin:4px 0 0; color:#514b40; font-weight:700; }
    .lesson-card svg { width:100%; max-height:120px; }
    .lesson-card .lesson-line { fill:none; stroke:#292722; stroke-width:5; stroke-linecap:round; stroke-linejoin:round; }
    .lesson-card .lesson-dot { fill:#a63d2f; stroke:#fffdf7; stroke-width:2; }
    .lesson-card .lesson-count { fill:#25231f; font:700 13px 'Gowun Batang',serif; text-anchor:middle; }
    .lesson-rule { margin:14px 0; padding:12px 16px; border-left:5px solid #a63d2f; border-radius:7px; background:rgba(166,61,47,.08); font-size:17px; font-weight:700; }
    @media (max-width:720px) { .lesson-grid { grid-template-columns:1fr; } }
    [data-testid="stMarkdownContainer"], [data-testid="stCaptionContainer"], [data-testid="stAlert"] { font-weight:500; line-height:1.65; }
    [data-testid="stMarkdownContainer"] strong { font-weight:700; }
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
body { margin: 0; padding: 8px; background: transparent; color: #292722; font: 600 16px/1.65 'Gowun Batang', serif; }
.panel { padding: 20px; border: 1px solid #d3d1c3; border-radius: 16px; background: rgba(250,250,242,.96); box-shadow: 0 8px 24px rgba(48,39,26,.1); }
h1 { margin: 0 0 5px; font: 38px 'Nanum Brush Script', 'Gungsuh', serif; font-weight: 700; -webkit-text-stroke: .45px currentColor; }
.intro, .help { margin: 5px 0 14px; color: #5f594e; font-weight: 700; line-height: 1.65; }
.board-wrap { position: relative; }
.board { overflow: hidden; border: 1px solid #d3d1c3; border-radius: 12px; background: #f7f6ed; }
.finish-overlay {
  position: absolute; inset: 0; z-index: 2; display: flex;
  align-items: center; justify-content: center; padding: 14px;
  border-radius: 12px; background: rgba(37,35,31,.46);
}
.finish-card {
  width: min(440px, 100%); max-height: 100%; overflow-y: auto;
  padding: 14px 18px; border: 1px solid #d3d1c3; border-radius: 14px;
  background: #fffdf7; box-shadow: 0 10px 30px rgba(20,18,14,.28);
  text-align: center;
}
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
.summary { min-height: 27px; padding: 9px 12px; border-radius: 8px; background: #eeede2; font-weight: 700; }
.toolbar, .actions { display: flex; flex-wrap: wrap; gap: 9px; margin-top: 12px; }
button { padding: 10px 15px; border: 1px solid #39352f; border-radius: 8px; background: #292722; color: #fffaf0; font: 700 15px 'Gowun Batang', serif; cursor: pointer; }
button:hover { background: #a63d2f; border-color: #a63d2f; }
button:disabled { background: #c9c1b2; color: #716b60; border-color: #c9c1b2; cursor: not-allowed; }
button.active { background: #a63d2f; border-color: #a63d2f; }
label { display: block; margin: 15px 0 6px; font-weight: bold; }
input { width: min(100%, 420px); padding: 10px 12px; border: 1px solid #c9c1b2; border-radius: 8px; background: #fffdf7; color: #292722; font: 16px 'Gowun Batang', serif; }
.success-banner { padding: 18px 12px 8px; text-align: center; animation: celebrate-in .55s ease-out both; }
.success-title { color: #a63d2f; font: 76px 'Nanum Brush Script', 'Gungsuh', serif; line-height: 1; text-shadow: 2px 3px 0 #e8c76f; }
.success-copy { margin: 8px 0 14px; color: #514638; font-size: 19px; }
.replay-actions { display: flex; justify-content: center; margin: 0 0 12px; }
.replay-actions button { background: #a63d2f; border-color: #a63d2f; font-size: 17px; }
@keyframes celebrate-in { 0% { opacity: 0; transform: scale(.65) rotate(-5deg); } 75% { transform: scale(1.08) rotate(2deg); } 100% { opacity: 1; transform: scale(1) rotate(0); } }
.hidden { display: none !important; }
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
let hasAttempted = false;
let replayTimer = null;
let replaying = false;
let answerMode = false;
let completionSent = false;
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
    '<rect width="500" height="380" rx="12" fill="#f7f6ed"/>';
}

function graphMarkup(nodes, edges, options = {}) {
  let markup = svgStart();
  const visited = options.visited || [];
  const showLabels = options.showLabels !== false;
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
    markup += `<g class="${classes.join(" ")}" data-id="${esc(id)}" transform="translate(${node.x} ${node.y})"><circle r="15"/>${showLabels ? `<text y="1">${esc(id)}</text>` : ""}</g>`;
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

function findEulerTrail(nodes, edges) {
  const graphNodes = nodes.map(([id]) => ({id: String(id)}));
  const info = graphInfo(graphNodes, edges);
  if (!info.possible) return null;

  const start = info.odd.length === 2 ? info.odd[0] : info.active[0];
  const adjacency = new Map(graphNodes.map(node => [node.id, []]));
  edges.forEach(([left, right], edgeIndex) => {
    adjacency.get(String(left)).push([String(right), edgeIndex]);
    adjacency.get(String(right)).push([String(left), edgeIndex]);
  });

  const used = new Set();
  const nodeStack = [start];
  const edgeStack = [];
  const trailNodes = [];
  const trailEdges = [];
  while (nodeStack.length) {
    const current = nodeStack[nodeStack.length - 1];
    const next = adjacency.get(current).find(([, edgeIndex]) => !used.has(edgeIndex));
    if (next) {
      const [neighbor, edgeIndex] = next;
      used.add(edgeIndex);
      nodeStack.push(neighbor);
      edgeStack.push(edgeIndex);
    } else {
      trailNodes.push(nodeStack.pop());
      if (edgeStack.length) trailEdges.push(edgeStack.pop());
    }
  }

  trailNodes.reverse();
  trailEdges.reverse();
  if (trailEdges.length !== edges.length) return null;
  return {nodes: trailNodes, edges: trailEdges};
}

function stopReplay() {
  if (replayTimer !== null) {
    window.clearInterval(replayTimer);
    replayTimer = null;
  }
  replaying = false;
}

function replayDrawing(
  savedPath,
  savedEdges,
  notice = "내가 그린 길을 다시 보고 있어요.",
  isAnswer = false
) {
  stopReplay();
  path = [];
  usedEdges = [];
  replaying = true;
  answerMode = isAnswer;
  gameNotice = notice;
  showGame();
  let step = 0;
  replayTimer = window.setInterval(() => {
    path.push(savedPath[step + 1]);
    usedEdges.push(savedEdges[step]);
    step += 1;
    if (step === savedEdges.length) {
      stopReplay();
      gameNotice = "";
    }
    showGame();
  }, 450);
}

function showGame() {
  const nodes = currentStage.nodes;
  const edges = currentStage.edges;
  const info = graphInfo(nodes.map(([id, pos]) => ({id, x: pos[0], y: pos[1]})), edges);
  const starts = info.odd.length === 2 ? info.odd : info.active;
  const allEdgesUsed = usedEdges.length === edges.length;
  const answerShown = allEdgesUsed && answerMode;
  const done = allEdgesUsed && !answerMode;
  if (done && APP_MODE === "stage" && !completionSent) {
    completionSent = true;
    window.parent.postMessage(
      {type: "one-stroke:stage-complete", stageId: currentStage.id},
      "*"
    );
  }
  const title = `${currentStage.icon || "✨"} ${currentStage.number ? `${currentStage.number}단계 · ` : ""}${esc(currentStage.title)}`;
  app.innerHTML = `<section class="panel">
    <h1>${title}</h1>
    <p class="intro">${esc(currentStage.description || "붓을 떼지 않고 모든 선을 한 번씩만 지나가 보세요.")}</p>
    <p class="help">점을 누른 채 다음 점까지 끌어 선을 그어요. 같은 선은 다시 지나갈 수 없어요.</p>
    <div class="board-wrap">
      <div class="board">${graphMarkup(nodes.map(([id, pos]) => ({id, x: pos[0], y: pos[1]})), edges, {visited: usedEdges, current: path[path.length - 1], starts: path.length ? [] : starts, showLabels: false})}</div>
      <div id="finish" class="${answerShown || done ? "finish-overlay" : "hidden"}"></div>
    </div>
    <div id="game-status" class="status${done || answerShown ? " hidden" : ""}">${gameNotice || (path.length ? `이어 그린 선: ${usedEdges.length}/${edges.length}개` : "노란 테두리 점 중 하나를 골라 드래그를 시작해요.")}</div>
    <div class="actions${done || answerShown ? " hidden" : ""}">
      ${done || answerShown ? "" : `<button id="show-answer" ${!hasAttempted || replaying ? "disabled" : ""}>💡 정답 보기</button>`}
      <button id="undo" ${usedEdges.length && !replaying ? "" : "disabled"}>↶ 한 걸음 되돌리기</button>
      <button id="restart" ${replaying ? "disabled" : ""}>처음부터 다시</button>
    </div>
  </section>`;

  const finish = document.getElementById("finish");
  if (answerShown) {
    finish.innerHTML = '<div class="finish-card" role="dialog" aria-modal="true" aria-label="정답 보기 완료">' +
      '<div class="success-copy">정답 경로를 모두 확인했어요! 이제 직접 다시 도전해 보세요.</div>' +
      '<div class="replay-actions"><button id="retry-after-answer">다시 해보기</button></div></div>';
    document.getElementById("retry-after-answer").addEventListener("click", () => {
      path = [];
      usedEdges = [];
      hasAttempted = false;
      answerMode = false;
      gameNotice = "";
      showGame();
    });
  } else if (done) {
    const savedPath = [...path];
    const savedEdges = [...usedEdges];
    finish.innerHTML = `<div class="finish-card" role="dialog" aria-modal="true" aria-label="한붓그리기 성공">
      <div class="success-banner"><div class="success-title">성공!</div>
      <p class="success-copy">붓을 떼지 않고 모든 선을 완성했어요! 🎉🎊</p></div>
      <div class="replay-actions"><button id="replay-drawing">▶ 내가 그린 경로 다시보기</button></div></div>`;
    document.getElementById("replay-drawing").addEventListener("click", () => {
      replayDrawing(savedPath, savedEdges);
    });
    if (customGame) {
      finish.firstElementChild.insertAdjacentHTML("beforeend", '<div class="replay-actions"><button id="back-builder">그림 더 꾸미기</button></div>');
      document.getElementById("back-builder").addEventListener("click", () => {
        stopReplay();
        showBuilder();
      });
    } else if (stageIndex < STAGES.length - 1) {
      finish.firstElementChild.insertAdjacentHTML("beforeend", '<div class="replay-actions"><button id="next-stage">다음 단계 풀러 가기 →</button></div>');
      document.getElementById("next-stage").addEventListener("click", () => {
        stopReplay();
        stageIndex += 1;
        currentStage = STAGES[stageIndex];
        completionSent = false;
        path = [];
        usedEdges = [];
        hasAttempted = false;
        gameNotice = "";
        showGame();
      });
    } else {
      finish.firstElementChild.insertAdjacentHTML("beforeend", '<div class="success-copy">모든 단계를 정복했어요! 🏆</div>');
    }
  }

  const svg = document.getElementById("board");
  let dragFrom = null;
  const preview = document.getElementById("preview");
  svg.addEventListener("pointerdown", event => {
    const nodeElement = event.target.closest(".node");
    if (!nodeElement || done || replaying || answerMode) return;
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
    if (target && String(target.id) !== from) hasAttempted = true;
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
    if (usedEdges.length && !replaying) {
      usedEdges.pop();
      path.pop();
      gameNotice = "";
      showGame();
    }
  });
  const showAnswerButton = document.getElementById("show-answer");
  if (showAnswerButton) showAnswerButton.addEventListener("click", () => {
    const answer = findEulerTrail(nodes, edges);
    if (answer) replayDrawing(answer.nodes, answer.edges, "정답 경로를 보여줄게요.", true);
    else {
      gameNotice = "이 그림의 정답 경로를 찾지 못했어요.";
      showGame();
    }
  });
  document.getElementById("restart").addEventListener("click", () => {
    stopReplay();
    path = [];
    usedEdges = [];
    hasAttempted = false;
    answerMode = false;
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
    if (!builderEdges.length) return;
    const edgeIndex = builderEdges.length - 1;
    builderEdges.pop();
    const line = svg.querySelector(`.edge[data-edge="${edgeIndex}"]`);
    const accent = line?.nextElementSibling;
    line?.remove();
    if (accent?.classList.contains("edge-accent")) accent.remove();
    builderNotice = "";
    document.getElementById("builder-notice").textContent = "";
    updateBuilderSummary();
  });
  document.getElementById("clear-edges").addEventListener("click", () => {
    if (!builderEdges.length) return;
    builderEdges = [];
    svg.querySelectorAll(".edge, .edge-accent").forEach(line => line.remove());
    builderNotice = "";
    document.getElementById("builder-notice").textContent = "";
    updateBuilderSummary();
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
  document.getElementById("undo-edge").disabled = !builderEdges.length;
  document.getElementById("clear-edges").disabled = !builderEdges.length;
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
    left, right = st.columns([7, 5], vertical_alignment="center")
    with left:
        seal, brand = st.columns([1, 9], vertical_alignment="center")
        with seal:
            st.button("🖌️", key="seal_home", on_click=go_to, args=("home",))
        with brand:
            st.button(
                "한붓 탐험대",
                key="brand_home",
                on_click=go_to,
                args=("home",),
            )
            st.markdown(
                '<div class="brand-sub">붓끝으로 이어 가는 재미있는 수학</div>',
                unsafe_allow_html=True,
            )
        st.markdown('<div class="header-rule"></div>', unsafe_allow_html=True)
    with right:
        try:
            earned_titles = get_earned_titles(load_progress())
        except ValueError as error:
            earned_titles = []
            st.error(str(error))

        selected_title = st.session_state.get("profile_title")
        title_markup = (
            f'<span class="profile-title">🎖️ {escape(selected_title)}</span> · '
            if selected_title in earned_titles
            else ""
        )
        profile, title_button, nickname_button = st.columns([2, 1, 1])
        with profile:
            st.markdown(
                f'<div class="profile-display">{title_markup}<b>'
                f'{escape(st.session_state["profile_nickname"])}</b></div>',
                unsafe_allow_html=True,
            )
        with title_button:
            if st.button("칭호", key="title_picker_button"):
                st.session_state["show_title_picker"] = not st.session_state.get(
                    "show_title_picker", False
                )
                st.session_state["show_nickname_editor"] = False
                st.session_state["show_missions"] = False
        with nickname_button:
            if st.button("닉네임 변경", key="nickname_change_button"):
                opening_editor = not st.session_state.get("show_nickname_editor", False)
                st.session_state["show_nickname_editor"] = opening_editor
                st.session_state["show_title_picker"] = False
                st.session_state["show_missions"] = False
                if opening_editor:
                    st.session_state["nickname_edit_value"] = st.session_state["profile_nickname"]

        mission_button, home_button = st.columns([1, 1])
        with mission_button:
            if st.button("🎯 미션", key="mission_list_button"):
                st.session_state["show_missions"] = not st.session_state.get(
                    "show_missions", False
                )
                st.session_state["show_title_picker"] = False
                st.session_state["show_nickname_editor"] = False
        with home_button:
            if page != "home" and st.button("🏠 처음으로", key="home_button"):
                go_to("home")
                st.rerun()

    if st.session_state.get("show_title_picker"):
        with st.container(border=True):
            st.markdown("### 내 칭호 고르기")
            if earned_titles:
                current = st.session_state.get("profile_title")
                default_index = earned_titles.index(current) if current in earned_titles else 0
                selected = st.selectbox(
                    "획득한 칭호",
                    earned_titles,
                    index=default_index,
                    key="profile_title_option",
                )
                if st.button("이 칭호 사용하기", key="apply_profile_title"):
                    st.session_state["profile_title"] = selected
                    st.session_state["show_title_picker"] = False
                    st.rerun()
            else:
                st.info("아직 얻은 칭호가 없어요. 미션을 완료해 칭호를 모아 보세요.")
                if st.button("칭호 미션 보기", key="title_picker_to_missions"):
                    st.session_state["show_missions"] = True
                    st.session_state["show_title_picker"] = False
                    st.rerun()

    if st.session_state.get("show_nickname_editor"):
        with st.container(border=True):
            with st.form("profile_nickname_form"):
                nickname = st.text_input(
                    "새 닉네임 (1~12글자)",
                    max_chars=12,
                    key="nickname_edit_value",
                )
                submitted = st.form_submit_button(
                    "닉네임 저장",
                    key="profile_nickname_submit",
                )
            if submitted:
                nickname = nickname.strip()
                if not nickname:
                    st.error("닉네임을 한 글자 이상 입력해 주세요.")
                else:
                    st.session_state["profile_nickname"] = nickname
                    st.session_state["show_nickname_editor"] = False
                    st.rerun()

    if st.session_state.get("show_missions"):
        with st.container(border=True):
            render_missions()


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
    try:
        progress = load_progress()
    except ValueError as error:
        st.error(str(error))
        progress = None
    for level_name, subtitle, description, icon in LEVELS:
        st.markdown(f"## {icon} {level_name} · {subtitle}")
        st.markdown(f'<p class="small-note">{description}</p>', unsafe_allow_html=True)
        stages = [stage for stage in STAGES if stage["level"] == level_name]
        for offset in range(0, len(stages), 2):
            columns = st.columns(2)
            for column, stage in zip(columns, stages[offset:offset + 2]):
                with column:
                    completed = (
                        progress is not None
                        and stage["id"] in progress["completed_stage_ids"]
                    )
                    checkmark = (
                        '<span class="stage-check" aria-label="완료">✓</span>'
                        if completed
                        else ""
                    )
                    st.markdown(
                        f'<div class="ink-card stage-card"><div class="stage-card-copy">'
                        f'<b>{stage["icon"]} {stage["number"]}단계 · {stage["title"]}</b>'
                        f'<p>{stage["description"]}</p><small>난이도: {stage["difficulty"]}</small>'
                        f'</div>{checkmark}</div>',
                        unsafe_allow_html=True,
                    )
                    if st.button(
                        f'{stage["number"]}단계 {"다시하기" if completed else "도전하기"} →',
                        key=f'open_stage_{stage["id"]}',
                        width="stretch",
                    ):
                        st.session_state["current_stage"] = stage["id"]
                        st.session_state.pop("selected_puzzle", None)
                        go_to("play")
                        st.rerun()


def learn_page():
    try:
        new_titles = complete_flag_mission("learned_principles")
    except ValueError as error:
        st.error(str(error))
    else:
        if new_titles:
            st.success(f"미션 완료! 새 칭호: {' · '.join(new_titles)}")
    st.title("한붓그리기의 비밀")
    st.markdown(
        "붓을 떼지 않고, **같은 선은 한 번만** 지나서 그림을 완성하는 놀이예요."
    )
    st.markdown(
        """
        <div class="lesson-rule">점에서 만나는 선의 수를 세어 보세요!</div>
        <div class="lesson-grid">
          <div class="lesson-card">
            <svg viewBox="0 0 220 125" role="img" aria-label="세 점이 고리로 이어진 그림">
              <path class="lesson-line" d="M45 88 L110 27 L175 88 Z"/>
              <circle class="lesson-dot" cx="45" cy="88" r="11"/>
              <circle class="lesson-dot" cx="110" cy="27" r="11"/>
              <circle class="lesson-dot" cx="175" cy="88" r="11"/>
              <text class="lesson-count" x="45" y="117">2</text>
              <text class="lesson-count" x="110" y="13">2</text>
              <text class="lesson-count" x="175" y="117">2</text>
            </svg>
            <h3>홀수 점이 0개</h3>
            <p>어디서 시작해도 다시 돌아와요.</p>
          </div>
          <div class="lesson-card">
            <svg viewBox="0 0 220 125" role="img" aria-label="세 점이 한 줄로 이어진 그림">
              <path class="lesson-line" d="M35 69 L110 69 L185 69"/>
              <circle class="lesson-dot" cx="35" cy="69" r="12"/>
              <circle class="lesson-dot" cx="110" cy="69" r="12"/>
              <circle class="lesson-dot" cx="185" cy="69" r="12"/>
              <text class="lesson-count" x="35" y="35">1</text>
              <text class="lesson-count" x="110" y="35">2</text>
              <text class="lesson-count" x="185" y="35">1</text>
              <text class="lesson-count" x="35" y="108">시작</text>
              <text class="lesson-count" x="185" y="108">끝</text>
            </svg>
            <h3>홀수 점이 2개</h3>
            <p>한쪽에서 시작해 다른 쪽에서 끝나요.</p>
          </div>
          <div class="lesson-card">
            <svg viewBox="0 0 220 125" role="img" aria-label="가운데 점에서 네 방향으로 선이 뻗은 그림">
              <path class="lesson-line" d="M110 62 L42 20 M110 62 L178 20 M110 62 L42 105 M110 62 L178 105"/>
              <circle class="lesson-dot" cx="110" cy="62" r="12"/>
              <circle class="lesson-dot" cx="42" cy="20" r="10"/>
              <circle class="lesson-dot" cx="178" cy="20" r="10"/>
              <circle class="lesson-dot" cx="42" cy="105" r="10"/>
              <circle class="lesson-dot" cx="178" cy="105" r="10"/>
            </svg>
            <h3>홀수 점이 4개 이상</h3>
            <p>한 번에 모두 그릴 수 없어요.</p>
          </div>
        </div>
        <div class="lesson-rule">그리고 선이 중간에 끊기지 않고 모두 이어져 있어야 해요. 🖌️</div>
        """,
        unsafe_allow_html=True,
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
        try:
            new_titles = complete_flag_mission("created_custom_puzzle")
        except ValueError as error:
            st.session_state["progress_warning"] = str(error)
        else:
            if new_titles:
                st.session_state["earned_titles_notice"] = " · ".join(new_titles)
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
    progress_warning = st.session_state.pop("progress_warning", None)
    if progress_warning:
        st.error(f"그림은 저장했지만 미션 기록을 업데이트하지 못했어요: {progress_warning}")
    title_notice = st.session_state.pop("earned_titles_notice", None)
    if title_notice:
        st.success(f"미션 완료! 새 칭호: {title_notice}")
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
    result = interactive_experience("stage", stage_id)
    if isinstance(result, dict) and result.get("event") == "stage-complete":
        completed_stage_id = result.get("stage_id")
        if not isinstance(completed_stage_id, str):
            st.error("완료한 단계 정보를 확인할 수 없어요.")
            return
        try:
            new_titles = complete_stage_mission(completed_stage_id)
        except ValueError as error:
            st.error(str(error))
        else:
            if new_titles:
                st.success(f"미션 완료! 새 칭호: {' · '.join(new_titles)}")


def profile_setup_page():
    st.title("한붓 탐험대에 온 걸 환영해요!")
    st.markdown("탐험을 시작하기 전에 사용할 닉네임을 정해 주세요.")
    with st.form("profile_setup_form"):
        nickname = st.text_input(
            "닉네임 (1~12글자)",
            max_chars=12,
            key="profile_setup_nickname",
        )
        submitted = st.form_submit_button(
            "탐험 시작하기",
            key="profile_setup_submit",
        )
    st.caption("닉네임과 선택한 칭호는 현재 접속에서 사용하고, 미션 기록은 앱 사용자와 공유해요.")
    if submitted:
        nickname = nickname.strip()
        if not nickname:
            st.error("닉네임을 한 글자 이상 입력해 주세요.")
        else:
            st.session_state["profile_nickname"] = nickname
            st.session_state["profile_title"] = None
            st.session_state["page"] = "home"
            st.rerun()


if "profile_nickname" not in st.session_state:
    profile_setup_page()
else:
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
