#!/usr/bin/env python3
"""URL HTTP 상태 확인 도구 (urllib). 작성자: ?"""
import argparse, sys, time, urllib.error, urllib.request

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def check(url, timeout, method, follow):
    if "://" not in url:
        url = "https://" + url
    req = urllib.request.Request(url, method=method,
                                 headers={"User-Agent": "http-status-checker/1.0 (?) "})
    opener = urllib.request.build_opener() if follow else urllib.request.build_opener(NoRedirect)
    start = time.monotonic()
    try:
        with opener.open(req, timeout=timeout) as resp:
            elapsed = time.monotonic() - start
            final, code, headers = resp.geturl(), resp.status, resp.headers
    except urllib.error.HTTPError as e:  # 4xx/5xx 및 리다이렉트 미추적 시 3xx
        elapsed = time.monotonic() - start
        final, code, headers = e.geturl(), e.code, e.headers
    except Exception as e:
        return url, None, time.monotonic() - start, f"오류: {e}"
    extra = []
    if final != url:
        extra.append(f"최종 URL: {final}")
    loc = headers.get("Location") if headers else None
    if loc and not follow:
        extra.append(f"Location: {loc}")
    if headers:
        if headers.get_content_type():
            extra.append(headers.get_content_type())
        if headers.get("Content-Length"):
            extra.append(f"{int(headers['Content-Length']):,} bytes")
    return url, code, elapsed, ", ".join(extra)

def main():
    ap = argparse.ArgumentParser(description="URL의 HTTP 상태 코드와 응답 시간을 확인합니다.", epilog="작성자: ?")
    ap.add_argument("urls", nargs="+", help="확인할 URL (여러 개 가능, 스킴 생략 시 https)")
    ap.add_argument("--timeout", type=float, default=10.0, help="타임아웃 초 (기본 10)")
    ap.add_argument("--method", choices=["GET", "HEAD"], default="GET", help="요청 방식 (기본 GET)")
    ap.add_argument("--no-follow", action="store_true", help="리다이렉트를 따라가지 않고 3xx와 Location 표시")
    args = ap.parse_args()
    if args.timeout <= 0:
        ap.error("--timeout은 양수여야 합니다.")
    failures = 0
    for url in args.urls:
        shown, code, elapsed, extra = check(url, args.timeout, args.method, not args.no_follow)
        if code is None:
            failures += 1
            print(f"  ✗ {shown}  {extra}  ({elapsed:.2f}초)")
        else:
            mark = "✓" if code < 400 else "✗"
            if code >= 400: failures += 1
            print(f"  {mark} {shown}  {code}  {elapsed:.2f}초" + (f"  [{extra}]" if extra else ""))
    print(f"\n총 {len(args.urls)}개 중 정상 {len(args.urls) - failures}개, 실패/오류 {failures}개")
    return 1 if failures == len(args.urls) else 0

if __name__ == "__main__":
    sys.exit(main())
