"""衛生化学I 第7回（ライフステージ栄養管理・栄養療法）v2 改訂案（全60問）を
「全部旧版も残す」方針（2026-12-11 松川先生の指示）で
future_questions.jsonl と lecture_map.json に反映するスクリプト。

規則（RUBRIC.md J・apply_lec45.py 準拠）:
  1. 改訂21ペア:
     - 元の問題番号に「やさしい版（主版）」を入れる（drop_image=true は画像参照解除）
     - 新しい番号（F1574〜）で「発展版」を追加（tags: ["発展"]）
     - 新しい番号で「旧版」を元データそのまま追加（tags: ["旧版"]、画像参照も維持）
  2. 新作12テーマ（18問）:
     - やさしい版12問を新しい番号で追加（E7-C01〜C04 は tags: ["新コアカリ対応"]）
     - 発展版6問を新しい番号で追加（tags: ["発展"] または ["新コアカリ対応", "発展"]）
  3. 従来の残り14問（削除・移動候補だった14問）:
     - 削除も移動もせず元の問題番号のまま残し、tags に "旧版" を付与する
"""
import copy
import json
import shutil
import sys
from pathlib import Path

R = Path(r"C:\Users\tmats\OneDrive - jtnd\ドキュメント\GitHub\eisei_yakugaku")
W = R / "_work" / "kokushi_lec7"
APPLY = "--apply" in sys.argv
TODAY = "2026-12-11"
BATCH = "kokushi_lec7_v2_1211"

fut_path = R / "future_questions.jsonl"
lm_path = R / "lecture_map.json"
v2_path = W / "lec7_v2_final.json"

rows = [json.loads(l) for l in fut_path.open("r", encoding="utf-8") if l.strip()]
idx = {r["problem_id"]: r for r in rows}
lm = json.loads(lm_path.read_text(encoding="utf-8"))
v2_items = json.loads(v2_path.read_text(encoding="utf-8"))

L7 = list(lm["衛I"]["lectures"]["7"]["ids"])
lec7_future_ids = [i for i in L7 if i.startswith("F")]

# Organize v2 items
rev_easy = {}
rev_adv = {}
new_list = []
for it in v2_items:
    if it["base"] == "revised":
        if it["variant"] == "easy":
            rev_easy[it["problem_id"]] = it
        elif it["variant"] == "advanced":
            rev_adv[it["problem_id"]] = it
    elif it["base"] == "new":
        new_list.append(it)

assert len(rev_easy) == 21 and len(rev_adv) == 21 and len(new_list) == 18

next_no = max(int(k[1:]) for k in idx if k.startswith("F") and k[1:].isdigit()) + 1
tmpl_row = copy.deepcopy(idx["F262"])

def normalize_answer(ans):
    if isinstance(ans, list):
        return [str(a) for a in ans]
    return [str(ans)]

def put_content(r, c, summary):
    r["problem_text"] = c["problem_text"]
    r["choices"] = copy.deepcopy(c["choices"])
    r["answer"] = normalize_answer(c["answer"])
    r["comment"] = c["comment"]
    if c.get("section"):
        r["section"] = c["section"]
    if c.get("new_corecurri_code"):
        r["new_corecurri_code"] = c["new_corecurri_code"]
    r["has_explanation"] = True
    if c.get("drop_image"):
        r["text_only"] = True
        r["num_images"] = 0
        r["num_images_detected"] = 0
        r["assets"] = []
    r["ai_review"] = {
        "status": "approved_rewrite",
        "reviewed_at": TODAY,
        "lecture": "衛I-7",
        "batch": BATCH,
        "changes_summary": [summary],
    }

def merge_tags(existing, add_tags, remove_tags=()):
    out = [t for t in (existing or []) if t not in remove_tags]
    for t in (add_tags or []):
        if t not in out:
            out.append(t)
    return out

new_rows = []
insert_after = {}
report = []

def alloc_id():
    global next_no
    nid = f"F{next_no}"
    next_no += 1
    return nid

# 1. Process existing 35 Lecture 7 future questions
for pid in lec7_future_ids:
    r = idx[pid]
    if pid in rev_easy:
        old_snapshot = copy.deepcopy(r)

        # (a) Put easy version into original problem_id
        ce = rev_easy[pid]
        put_content(r, ce, f"v2やさしい版を採用（2026-12-11 多観点監査・独立検証済）")
        r["tags"] = merge_tags(r.get("tags"), ce.get("tags"), remove_tags=("発展", "旧版"))
        report.append(f"{pid} ← v2やさしい版（主版）")

        # (b) Add advanced version under new ID
        ca = rev_adv[pid]
        nid_adv = alloc_id()
        nr_adv = copy.deepcopy(old_snapshot)
        nr_adv.update(
            problem_id=nid_adv,
            q_no=int(nid_adv[1:]),
            display_title=f"予想問題 {nid_adv}",
            text_only=True,
            num_images=0,
            num_images_detected=0,
            assets=[],
        )
        put_content(nr_adv, ca, f"{pid}のv2発展版（「発展」として追加、2026-12-11）")
        nr_adv["tags"] = merge_tags(ca.get("tags"), ["発展"], remove_tags=("旧版",))
        nr_adv["source"] = {"kind": "ai_v2_advanced", "lecture": "衛I-7", "origin": pid, "added": TODAY}
        new_rows.append(nr_adv)
        insert_after.setdefault(pid, []).append(nid_adv)
        report.append(f"  + {nid_adv} ← {pid}のv2発展版（タグ: 発展）")

        # (c) Preserve old version under new ID (keeping original assets/images intact)
        nid_old = alloc_id()
        nr_old = copy.deepcopy(old_snapshot)
        nr_old.update(
            problem_id=nid_old,
            q_no=int(nid_old[1:]),
            display_title=f"予想問題 {nid_old}",
        )
        nr_old["tags"] = merge_tags(nr_old.get("tags"), ["旧版"], remove_tags=("発展",))
        nr_old["source"] = {"kind": "preserved_old", "lecture": "衛I-7", "origin": pid, "added": TODAY}
        new_rows.append(nr_old)
        insert_after.setdefault(pid, []).append(nid_old)
        report.append(f"  + {nid_old} ← {pid}の旧版をそのまま保存（タグ: 旧版）")
    else:
        # Remaining 14 legacy items: keep at original ID with "旧版" tag
        r["tags"] = merge_tags(r.get("tags"), ["旧版"])
        report.append(f"{pid} そのまま残置（タグ: 旧版）")

# 2. Add 18 new items (12 easy + 6 advanced)
new_ids_added = []
for it in new_list:
    nid = alloc_id()
    nr = copy.deepcopy(tmpl_row)
    nr.update(
        problem_id=nid,
        q_no=int(nid[1:]),
        display_title=f"予想問題 {nid}",
        text_only=True,
        num_images=0,
        num_images_detected=0,
        assets=[],
        note="",
        tags=[],
    )
    nr.pop("ai_review", None)
    var_label = "やさしい版" if it["variant"] == "easy" else "発展版"
    origin_code = f"{it['problem_id']}_{it['variant']}"
    put_content(nr, it, f"第7回新作 {origin_code}（{var_label}、2026-12-11追加）")
    extra_tags = ["発展"] if it["variant"] == "advanced" else []
    nr["tags"] = merge_tags(it.get("tags"), extra_tags)
    nr["source"] = {"kind": "ai_new_v2", "lecture": "衛I-7", "origin": origin_code, "added": TODAY}
    new_rows.append(nr)
    new_ids_added.append(nid)
    report.append(f"  + {nid} ← 新作 {origin_code}（タグ: {nr['tags']}）")

# Check no ID collisions
added_ids = {r["problem_id"] for r in new_rows}
assert len(added_ids) == len(new_rows), "Duplicate new IDs!"
assert not (added_ids & set(idx)), f"ID collision: {added_ids & set(idx)}"

out_rows = rows + new_rows

# Update lecture_map.json (keep order: each original pid followed immediately by its adv & old copies, then new 18 items)
new_L7 = []
for pid in L7:
    new_L7.append(pid)
    if pid in insert_after:
        new_L7.extend(insert_after[pid])
new_L7.extend(new_ids_added)

assert len(new_L7) == len(set(new_L7)), "Duplicate IDs in lecture_map 衛I-7!"
lm["衛I"]["lectures"]["7"]["ids"] = new_L7

print(f"予想問題総数: {len(rows)} → {len(out_rows)} (+{len(new_rows)} 問)")
print(f"衛I 第7回 登録数: {len(L7)} → {len(new_L7)} 問 (過去問10 + 予想{len(new_L7)-10})")
print(f"新規採番範囲: {new_rows[0]['problem_id']} 〜 {new_rows[-1]['problem_id']}")

if APPLY:
    bak_suffix = f".bak_pre_lec7v2_{TODAY.replace('-', '')}"
    shutil.copy2(fut_path, str(fut_path) + bak_suffix)
    shutil.copy2(lm_path, str(lm_path) + bak_suffix)
    with fut_path.open("w", encoding="utf-8", newline="\n") as f:
        for r in out_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    lm_path.write_text(json.dumps(lm, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    log_data = {
        "applied_at": TODAY,
        "batch": BATCH,
        "before_total": len(rows),
        "after_total": len(out_rows),
        "added_count": len(new_rows),
        "id_range": [new_rows[0]["problem_id"], new_rows[-1]["problem_id"]],
        "lec7_count_before": len(L7),
        "lec7_count_after": len(new_L7),
        "report": report,
    }
    (W / "apply_log_lec7_v2.json").write_text(json.dumps(log_data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"APPLIED! Backups created with suffix {bak_suffix}")
else:
    print("(dry-run: pass --apply to write files)")
