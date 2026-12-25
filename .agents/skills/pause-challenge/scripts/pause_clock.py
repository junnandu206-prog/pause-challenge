#!/usr/bin/env python3
"""校验暂停挑战的逐帧时钟。仅 --media 需要外部 ffprobe。"""
import argparse
import csv
import json
import os
import re
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path


FIELDS = ("frame", "phase", "i", "j", "score", "signed_ms", "ms", "win", "egg")
SHOT_FIELDS = ("start", "hit", "last", "end", "i", "j")


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _unique(pairs):
    obj = {}
    for k, value in pairs:
        _require(k not in obj, f"JSON 重复字段 {k!r}")
        obj[k] = value
    return obj


def _not_number(x):
    raise ValueError(f"JSON 出现非法数值 {x}")


def load_json(path):
    with Path(path).open(encoding="utf-8-sig") as src:
        return json.load(src, object_pairs_hook=_unique, parse_constant=_not_number)


def _ints(obj, names, where):
    _require(type(obj) is dict, f"{where} 必须是对象")
    for name in names:
        _require(type(obj.get(name)) is int, f"{where}.{name} 缺失或不是整数")
    return tuple(obj[n] for n in names)


def validate_plan(plan):
    """验证结构及连续性，返回精确帧率 Fraction。"""
    frames, intro, outro = _ints(plan, ("frames", "intro", "outro"), "plan")
    rate = plan.get("fps")
    _require((type(rate) is int and rate > 0) or
             (type(rate) is str and re.fullmatch(r"[1-9][0-9]*/[1-9][0-9]*", rate)),
             "fps 应是正整数或正分数，如 30 或 \"30000/1001\"")
    _require(0 <= intro < outro <= frames, "需要 0 ≤ intro < outro ≤ frames")
    eggs, shots = plan.get("eggs"), plan.get("shots")
    _require(type(eggs) is list and all(type(x) is int and x > 0 for x in eggs),
             "eggs 应为提前帧数的正整数数组，不设彩蛋请用 []")
    _require(len(set(eggs)) == len(eggs), "eggs 含重复提前帧数")
    _require(type(shots) is list and shots, "shots 需要至少一轮")
    lead = max(eggs, default=1)
    cursor, prev_i, prev_j = intro, 0, -1
    for k, shot in enumerate(shots):
        at = f"shots[{k}]"
        start, hit, last, end, i, j = _ints(shot, SHOT_FIELDS, at)
        same = (i, j) == (prev_i, prev_j + 1)
        new = k > 0 and (i, j) == (prev_i + 1, 0)
        _require(same or new, f"{at} 的关次 ({i},{j}) 不连续，前一项为 ({prev_i},{prev_j})")
        _require(start == cursor, f"{at}.start 应为 {cursor}，实际 {start}，存在空档或重叠")
        _require(start < hit <= last < end - 1 and end <= outro,
                 f"{at} 需要 start < hit ≤ last < end-1 且 end ≤ outro，命中前后各留至少一帧")
        _require(hit - start >= lead, f"{at} 提前时间不足，无法呈现提前 {lead} 帧的彩蛋")
        cursor, prev_i, prev_j = end, i, j
    _require(cursor == outro, f"最后一轮 end 为 {cursor}，没有覆盖至 outro={outro}")
    return Fraction(rate)


def milliseconds(score, fps):
    """整数运算实现带符号的毫秒四舍五入，恰好半毫秒时远离零。"""
    q, r = divmod(abs(score) * 1000 * fps.denominator, fps.numerator)
    rounded = q + int(2 * r >= fps.numerator)
    return -rounded if score < 0 else rounded


def frame_rows(plan):
    """逐帧生成展示数据，含片头、片尾。判定依据始终是整数帧差。"""
    rate = validate_plan(plan)
    eggs = set(plan["eggs"])
    for f in range(plan["intro"]):
        yield dict(dict.fromkeys(FIELDS), frame=f, phase="intro")
    for s in plan["shots"]:
        hit, last = s["hit"], s["last"]
        for f in range(s["start"], s["end"]):
            score = f - hit if f < hit else f - last if f > last else 0
            ms = milliseconds(score, rate)
            yield {"frame": f, "phase": "early" if score < 0 else "late" if score else "win",
                   "i": s["i"], "j": s["j"], "score": score, "signed_ms": ms, "ms": abs(ms),
                   "win": score == 0, "egg": -score if -score in eggs else None}
    for f in range(plan["outro"], plan["frames"]):
        yield dict(dict.fromkeys(FIELDS), frame=f, phase="outro")


def write_csv(plan, path):
    """全部写完再替换目标，避免留下半张表。"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = tempfile.NamedTemporaryFile("w", encoding="utf-8-sig", newline="",
                                      dir=path.parent, prefix=".pause-", delete=False)
    try:
        with tmp:
            writer = csv.DictWriter(tmp, FIELDS)
            writer.writeheader()
            for row in frame_rows(plan):
                if row["win"] is not None:
                    row["win"] = str(row["win"]).lower()
                writer.writerow(row)
        os.replace(tmp.name, path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def _csv_value(name, raw, line):
    if name not in FIELDS + ("intro", "outro"):
        return raw
    if raw == "":
        return None
    if name == "phase":
        return raw
    if name in ("win", "intro", "outro"):
        _require(raw.lower() in ("true", "false", "1", "0"), f"CSV 第 {line} 行 {name} 非布尔")
        return raw.lower() in ("true", "1")
    _require(re.fullmatch(r"-?[0-9]+", raw), f"CSV 第 {line} 行 {name} 非整数")
    return int(raw)


def _observations(path):
    path = Path(path)
    if path.suffix.lower() == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as src:
            reader = csv.DictReader(src, strict=True)
            header = reader.fieldnames or []
            _require(header and all(header) and len(header) == len(set(header)),
                     "CSV 表头缺失、空白或重复")
            for row in reader:
                _require(None not in row and None not in row.values(), f"CSV 第 {reader.line_num} 行列数有误")
                yield {key: _csv_value(key, raw, reader.line_num) for key, raw in row.items()}
    else:
        arr = load_json(path)
        _require(type(arr) is list, "观察 JSON 需要逐帧对象数组")
        yield from arr


def check_observed(plan, path):
    """核对渲染器中心帧读数。允许渲染器附带与时钟无关的其他字段。"""
    entries = _observations(path)
    missing = object()
    for expected in frame_rows(plan):
        f, phase = expected["frame"], expected["phase"]
        at = f"观察帧 {f}"
        row = next(entries, missing)
        _require(row is not missing, f"{at} 缺失，数据提前结束")
        _require(type(row) is dict, f"{at} 应为对象")
        _require(type(row.get("frame")) is int and row["frame"] == f,
                 f"{at} 的 frame 错误，实际 {row.get('frame')!r}，可能缺帧、重复或顺序错误")
        if "phase" in row:
            _require(row["phase"] == phase, f"{at}.phase 应为 {phase}，实际 {row['phase']!r}")
        for mark in ("intro", "outro"):
            if row.get(mark) is not None:
                _require(row[mark] is (phase == mark), f"{at}.{mark} 标志有误")
        if phase in ("intro", "outro"):
            _require(row.get("phase") == phase or row.get(phase) is True, f"{at} 缺少 {phase} 标志")
            _require(row.get("win") is None or row.get("win") is False, f"{at} 片头片尾不能命中")
            for name in ("score", "signed_ms", "ms", "egg"):
                _require(row.get(name) is None, f"{at} 片头片尾不计 {name}")
            continue
        for name in ("i", "j", "score", "ms", "win", "egg", "signed_ms"):
            if name == "signed_ms" and name not in row:
                continue
            _require(name in row, f"{at} 缺字段 {name}")
            got, target = row[name], expected[name]
            _require(type(got) is type(target) and got == target,
                     f"{at}.{name} 应为 {target!r}，实际 {got!r}")
    _require(next(entries, missing) is missing, f"观察记录超过 {plan['frames']} 帧")


def _positive_ratio(text, name):
    try:
        value = Fraction(str(text))
    except (ZeroDivisionError, ValueError):
        raise ValueError(f"ffprobe 缺少有效的 {name}，实际 {text!r}") from None
    _require(value > 0, f"ffprobe 的 {name} 必须大于零")
    return value


def check_probe(plan, probe):
    """检查解码器按展示顺序交付的原始整数 PTS，允许容器时基的量化。"""
    fps = validate_plan(plan)
    _require(isinstance(probe, dict), "ffprobe 输出并非对象")
    streams, decoded = probe.get("streams"), probe.get("frames")
    _require(isinstance(streams, list) and len(streams) == 1 and isinstance(streams[0], dict),
             "找不到第一路视频流")
    stream = streams[0]
    count = plan["frames"]
    _require(isinstance(decoded, list), "ffprobe 没有返回解码帧")
    _require(len(decoded) == count, f"解码帧数应为 {count}，实际 {len(decoded)}")
    _require(str(stream.get("nb_read_frames")) == str(count),
             f"ffprobe 统计 nb_read_frames={stream.get('nb_read_frames')!r}，预期 {count}")
    base = _positive_ratio(stream.get("time_base"), "time_base")
    step = 1 / (fps * base)
    _require(step >= 1, f"time_base={base} 无法逐帧表示 {fps} fps")
    # 原始 pts 是时基整数。用共同分母比较，避免从 pts_time 取六位小数造成误判。
    # 每帧与理想时钟的残差极差必须小于一个时基单位。整步时不允许一 tick 的漂移。
    a, b = step.numerator, step.denominator
    lo = hi = 0
    for f, row in enumerate(decoded):
        _require(type(row) is dict and type(row.get("pts")) is int, f"解码帧 {f} 缺少整数 PTS")
        pts = row["pts"]
        if f == 0:
            first = pts
        else:
            _require(pts > previous, f"解码帧 {f} 的 PTS 重复或倒退，{previous} → {pts}")
        error = (pts - first) * b - f * a
        lo, hi = min(lo, error), max(hi, error)
        _require(hi - lo < b,
                 f"解码帧 {f} 的 PTS 不连续，实际 {pts}，起点 {first}，预期间隔 {step} tick")
        previous = pts
    # 有些容器不写平均帧率，此时回退到标称帧率，实际节拍仍逐帧独立核对。
    key = "avg_frame_rate" if stream.get("avg_frame_rate") not in (None, "0/0", "N/A") else "r_frame_rate"
    media_rate = _positive_ratio(stream.get(key), key)
    _require(media_rate == fps, f"视频 {key}={media_rate} fps，计划为 {fps} fps")
    return {"decoded": count, "fps": str(media_rate), "rate_field": key, "time_base": str(base),
            "first_pts": first, "last_pts": previous, "ticks_per_frame": str(step)}


def check_media(plan, path, ffprobe="ffprobe"):
    """仅使用 ffprobe 读取视频。缺失 pts 时不以估算时间或 DTS 补齐。"""
    path = Path(path).resolve()
    _require(path.is_file(), f"找不到视频 {path}")
    command = [ffprobe, "-v", "error", "-select_streams", "v:0", "-count_frames",
               "-show_frames", "-show_streams", "-show_entries",
               "stream=avg_frame_rate,r_frame_rate,time_base,nb_read_frames:frame=pts",
               "-of", "json", str(path)]
    try:
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                encoding="utf-8", errors="replace", check=False)
    except FileNotFoundError:
        raise ValueError("找不到 ffprobe，请安装 FFmpeg 或用 --ffprobe 指定可执行文件") from None
    _require(result.returncode == 0 and not result.stderr.strip(),
             f"ffprobe 解码报错（返回 {result.returncode}） {result.stderr.strip()[:800]}")
    return check_probe(plan, json.loads(result.stdout))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path, help="时钟计划 JSON")
    parser.add_argument("--csv", type=Path, help="全部通过后输出逐帧 CSV")
    parser.add_argument("--observed", type=Path, help="核对渲染端实际逐帧记录，JSON 数组或 CSV")
    parser.add_argument("--media", type=Path, help="核对本地视频的帧率、解码帧数及 PTS")
    parser.add_argument("--ffprobe", default="ffprobe", help="ffprobe 可执行文件路径")
    args = parser.parse_args(argv)
    try:
        if args.csv:
            for source in (args.plan, args.observed, args.media):
                if source is not None:
                    _require(args.csv.resolve() != source.resolve() and
                             not (args.csv.exists() and source.exists() and args.csv.samefile(source)),
                             "--csv 不能覆盖输入文件")
        plan = load_json(args.plan)
        rate = validate_plan(plan)
        shots = plan["shots"]
        summary = {
            "ok": True, "fps": str(rate), "frames": plan["frames"], "levels": shots[-1]["i"] + 1,
            "rounds": len(shots), "win_frames": sum(s["last"] - s["hit"] + 1 for s in shots),
            "single_frame_rounds": sum(s["last"] == s["hit"] for s in shots),
            "egg_frames": len(shots) * len(plan["eggs"]), "observed": False, "media": None,
        }
        if args.observed:
            check_observed(plan, args.observed)
            summary["observed"] = True
        if args.media:
            summary["media"] = check_media(plan, args.media, args.ffprobe)
        if args.csv:
            write_csv(plan, args.csv)
        print(json.dumps(summary, ensure_ascii=False))
        return 0
    except (OSError, ValueError, csv.Error) as exc:
        print(f"校验失败，{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
