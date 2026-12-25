#!/usr/bin/env python3
"""TCP 포트 열림 확인 도구. 작성자: ?

주의: 본인 소유이거나 점검 권한이 있는 대상에만 사용하세요.
"""
import argparse, socket, sys, time

COMMON = {21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS", 80: "HTTP",
          110: "POP3", 143: "IMAP", 443: "HTTPS", 3306: "MySQL", 5432: "PostgreSQL",
          6379: "Redis", 8080: "HTTP-대체", 27017: "MongoDB"}

def parse_ports(spec):
    ports = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            ports += list(range(int(a), int(b) + 1))
        else:
            ports.append(int(part))
    bad = [p for p in ports if not 1 <= p <= 65535]
    if bad or not ports:
        raise ValueError(f"포트 범위는 1~65535입니다: {bad or spec}")
    return sorted(set(ports))

def main():
    ap = argparse.ArgumentParser(
        description="TCP 포트가 열려 있는지 확인합니다. 본인 소유이거나 점검 권한이 있는 대상에만 사용하세요.",
        epilog="작성자: ?")
    ap.add_argument("host", help="호스트명 또는 IP (예: 127.0.0.1, localhost)")
    ap.add_argument("ports", help="포트 목록 (예: 22,80,443 또는 8000-8010)")
    ap.add_argument("--timeout", type=float, default=2.0, help="포트당 타임아웃 초 (기본 2)")
    args = ap.parse_args()
    if args.timeout <= 0:
        ap.error("--timeout은 양수여야 합니다.")
    try:
        ports = parse_ports(args.ports)
    except ValueError as e:
        print(f"오류: {e}", file=sys.stderr); return 1
    try:
        ip = socket.gethostbyname(args.host)
    except socket.gaierror as e:
        print(f"오류: 호스트를 찾을 수 없습니다: {args.host} ({e})", file=sys.stderr); return 1
    print(f"대상: {args.host} ({ip})  포트 {len(ports)}개  타임아웃 {args.timeout}초")
    print("※ 본인 소유이거나 점검 권한이 있는 대상에만 사용하세요.\n")
    opened = 0
    for port in ports:
        start = time.monotonic()
        try:
            with socket.create_connection((ip, port), timeout=args.timeout):
                elapsed = (time.monotonic() - start) * 1000
                print(f"  {port:>5}/tcp  열림   {COMMON.get(port, ''):<10} {elapsed:.0f}ms")
                opened += 1
        except (ConnectionRefusedError, socket.timeout, OSError):
            print(f"  {port:>5}/tcp  닫힘/응답없음  {COMMON.get(port, '')}")
    print(f"\n결과: {len(ports)}개 중 {opened}개 열림")
    return 0

if __name__ == "__main__":
    sys.exit(main())
