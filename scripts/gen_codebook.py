#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verb_bits.json → codebook/ 디렉토리 구조 생성
10 Primitive → 559 Root Verb 폴더, 각각 README.md 생성

Usage:
    python3 scripts/gen_codebook.py
"""

import json
from pathlib import Path
from collections import defaultdict, OrderedDict

PROJECT_DIR = Path(__file__).parent.parent
VERB_BITS_PATH = PROJECT_DIR / "json" / "verb_bits.json"
OUTPUT_DIR = PROJECT_DIR / "codebook"


def load_data():
    with open(VERB_BITS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def build_tree(verbs):
    """primitive → root → [verb list] 트리 구성"""
    tree = defaultdict(lambda: defaultdict(list))
    for v in verbs:
        sub_primitive = v["sub_primitive"]
        primitive = sub_primitive.split("-")[0]
        root = v["root"]
        tree[primitive][root].append(v)
    return tree


def gen_root_readme(root_name, verbs, sub_primitive):
    """root 동사 폴더의 README.md 생성"""
    lines = []
    lines.append(f"# {root_name}")
    lines.append("")
    lines.append(f"- **Sub-primitive**: {sub_primitive}")
    lines.append(f"- **동사 수**: {len(verbs)}")
    lines.append("")
    lines.append("## 동사 비트 목록")
    lines.append("")
    lines.append("| # | Synset ID | Verb Code (16bit) |")
    lines.append("|---|-----------|-------------------|")
    for i, v in enumerate(verbs, 1):
        lines.append(f"| {i} | {v['id']} | {v['verb_code']} |")
    lines.append("")
    return "\n".join(lines)


def gen_primitive_readme(primitive, roots_data):
    """primitive 폴더의 README.md 생성"""
    lines = []
    total = sum(len(vs) for vs in roots_data.values())
    lines.append(f"# {primitive}")
    lines.append("")
    lines.append(f"- **Root 동사 수**: {len(roots_data)}")
    lines.append(f"- **전체 동사 수**: {total}")
    lines.append("")

    # sub-primitive별 집계
    sub_counts = defaultdict(int)
    for vs in roots_data.values():
        for v in vs:
            sub_counts[v["sub_primitive"]] += 1

    lines.append("## Sub-primitive 분포")
    lines.append("")
    lines.append("| Sub-primitive | 동사 수 |")
    lines.append("|---------------|---------|")
    for sub in sorted(sub_counts):
        lines.append(f"| {sub} | {sub_counts[sub]} |")
    lines.append("")

    lines.append("## Root 동사 목록")
    lines.append("")
    lines.append("| # | Root | Sub-primitive | 동사 수 |")
    lines.append("|---|------|---------------|---------|")
    for i, (root, vs) in enumerate(sorted(roots_data.items()), 1):
        sub = vs[0]["sub_primitive"]
        lines.append(f"| {i} | [{root}]({root.replace('.', '_')}/) | {sub} | {len(vs)} |")
    lines.append("")
    return "\n".join(lines)


def main():
    data = load_data()
    tree = build_tree(data["verbs"])

    # 기존 출력 디렉토리 정리
    if OUTPUT_DIR.exists():
        import shutil
        shutil.rmtree(OUTPUT_DIR)

    total_files = 0

    for primitive in sorted(tree):
        roots_data = tree[primitive]
        prim_dir = OUTPUT_DIR / primitive
        prim_dir.mkdir(parents=True, exist_ok=True)

        # primitive README
        readme = gen_primitive_readme(primitive, roots_data)
        (prim_dir / "README.md").write_text(readme, encoding="utf-8")
        total_files += 1

        # root별 폴더 + README
        for root in sorted(roots_data):
            verbs = roots_data[root]
            # 폴더명: . → _ 치환
            folder_name = root.replace(".", "_")
            root_dir = prim_dir / folder_name
            root_dir.mkdir(parents=True, exist_ok=True)

            sub_primitive = verbs[0]["sub_primitive"]
            readme = gen_root_readme(root, verbs, sub_primitive)
            (root_dir / "README.md").write_text(readme, encoding="utf-8")
            total_files += 1

    print(f"완료: {OUTPUT_DIR}")
    print(f"  Primitive 폴더: {len(tree)}개")
    print(f"  Root 폴더: {sum(len(r) for r in tree.values())}개")
    print(f"  README.md: {total_files}개")


if __name__ == "__main__":
    main()
