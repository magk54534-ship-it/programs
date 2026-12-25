#!/usr/bin/env python3
"""시스템 정보 조회 (표준 라이브러리만 사용). 작성자: ?"""
import argparse, json, os, platform, shutil, sys, time
from pathlib import Path

def human(n):
    for u in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or u == "TB":
            return f"{n:.1f} {u}"
        n /= 1024

def memory_info():
    """Linux /proc/meminfo에서 메모리 정보를 읽는다. 실패 시 None."""
    try:
        data = {}
        for line in Path("/proc/meminfo").read_text().splitlines():
            key, _, rest = line.partition(":")
            parts = rest.split()
            if parts:
                data[key] = int(parts[0]) * 1024  # kB -> bytes
        total = data.get("MemTotal")
        avail = data.get("MemAvailable", data.get("MemFree"))
        if total:
            return {"전체": total, "사용가능": avail, "사용중": total - avail if avail else None}
    except (OSError, ValueError):
        pass
    return None

def uptime():
    try:
        secs = float(Path("/proc/uptime").read_text().split()[0])
    except (OSError, ValueError, IndexError):
        return None
    d, rem = divmod(int(secs), 86400); h, rem = divmod(rem, 3600); m = rem // 60
    return f"{d}일 {h}시간 {m}분" if d else f"{h}시간 {m}분"

def collect(disk_path):
    info = {
        "운영체제": f"{platform.system()} {platform.release()}",
        "상세": platform.platform(),
        "호스트명": platform.node(),
        "아키텍처": platform.machine(),
        "CPU": platform.processor() or "알 수 없음",
        "CPU 코어": os.cpu_count(),
        "Python": platform.python_version(),
    }
    try:
        info["부하 평균(1/5/15분)"] = [round(x, 2) for x in os.getloadavg()]
    except (OSError, AttributeError):
        pass
    up = uptime()
    if up: info["가동 시간"] = up
    mem = memory_info()
    if mem:
        info["메모리"] = {k: human(v) for k, v in mem.items() if v is not None}
    try:
        usage = shutil.disk_usage(disk_path)
        info[f"디스크({disk_path})"] = {
            "전체": human(usage.total), "사용중": human(usage.used),
            "여유": human(usage.free),
            "사용률": f"{usage.used / usage.total * 100:.1f}%",
        }
    except OSError as e:
        info[f"디스크({disk_path})"] = f"오류: {e}"
    info["현재 시각"] = time.strftime("%Y-%m-%d %H:%M:%S %Z")
    return info

def main():
    ap = argparse.ArgumentParser(description="OS·CPU·메모리·디스크 등 시스템 정보를 출력합니다.", epilog="작성자: ?")
    ap.add_argument("--disk", default="/", help="디스크 사용량을 확인할 경로 (기본 /)")
    ap.add_argument("--json", action="store_true", help="JSON 형식으로 출력")
    args = ap.parse_args()
    info = collect(args.disk)
    if args.json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
    else:
        print("=== 시스템 정보 ===")
        for key, value in info.items():
            if isinstance(value, dict):
                print(f"{key}:")
                for k, v in value.items():
                    print(f"  {k}: {v}")
            else:
                print(f"{key}: {value}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
