# review.py — 功能3：数据复盘（读 posts_data.csv，出汇总）
# 用法：python review.py
import csv

rows = list(csv.DictReader(open("posts_data.csv", encoding="utf-8")))
for r in rows:
    for k in ("views", "likes", "replies", "bookmarks"):
        r[k] = int(r[k] or 0)
    r["engagement"] = r["likes"] + r["replies"] * 2 + r["bookmarks"] * 3

rows_sorted = sorted(rows, key=lambda r: r["engagement"], reverse=True)

print(f"共 {len(rows)} 条帖子（按串计）")
print(f"总曝光 {sum(r['views'] for r in rows)}，总点赞 {sum(r['likes'] for r in rows)}，总回复 {sum(r['replies'] for r in rows)}，总收藏 {sum(r['bookmarks'] for r in rows)}\n")
print("表现排序（互动分 = 点赞 + 回复x2 + 收藏x3）：")
for r in rows_sorted:
    print(f"  {r['date']} {r['topic']}: 曝光{r['views']} 点赞{r['likes']} 回复{r['replies']} 收藏{r['bookmarks']} 互动分{r['engagement']}")

if rows_sorted and rows_sorted[0]["engagement"] > 0:
    print(f"\n最好选题：{rows_sorted[0]['topic']}")
    print(f"最差选题：{rows_sorted[-1]['topic']}")
else:
    print("\n数据还是0：去X上把每条的曝光/点赞填进 posts_data.csv 再跑一次。")
