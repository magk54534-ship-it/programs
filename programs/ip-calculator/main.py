#!/usr/bin/env python3
"""IP/서브넷 계산기 (ipaddress 모듈). 작성자: ?"""
import argparse, ipaddress, sys

def parse_network(value, netmask):
    if netmask:
        return ipaddress.ip_interface(f"{value}/{netmask}")
    if "/" in value:
        return ipaddress.ip_interface(value)
    ip = ipaddress.ip_address(value)
    return ipaddress.ip_interface(f"{value}/{ip.max_prefixlen}")

def main():
    ap = argparse.ArgumentParser(description="IP 주소의 네트워크·브로드캐스트·호스트 범위 등을 계산합니다.", epilog="작성자: ?")
    ap.add_argument("address", help="IP 주소 (예: 192.168.1.10/24, 10.0.0.5, 2001:db8::1/64)")
    ap.add_argument("--netmask", help="넷마스크를 따로 지정 (예: 255.255.255.0)")
    ap.add_argument("--contains", help="이 IP가 네트워크에 포함되는지 확인")
    ap.add_argument("--split", type=int, metavar="PREFIX", help="지정한 프리픽스 길이로 서브넷 분할해 나열")
    args = ap.parse_args()
    try:
        iface = parse_network(args.address, args.netmask)
    except ValueError as e:
        print(f"오류: 잘못된 주소입니다: {e}", file=sys.stderr); return 1
    net, ip = iface.network, iface.ip
    print(f"입력 주소      : {iface}")
    print(f"네트워크 주소  : {net.network_address}/{net.prefixlen}")
    print(f"넷마스크       : {net.netmask}")
    if isinstance(net, ipaddress.IPv4Network):
        print(f"와일드카드     : {net.hostmask}")
        print(f"브로드캐스트   : {net.broadcast_address}")
    print(f"전체 주소 수   : {net.num_addresses:,}")
    if net.num_addresses > 2:
        print(f"사용 가능 호스트: {net.num_addresses - 2:,}개 "
              f"({net.network_address + 1} ~ {net.broadcast_address - 1})")
    elif net.num_addresses == 2:
        print("사용 가능 호스트: 2개 (포인트-투-포인트 /31 등)")
    else:
        print("사용 가능 호스트: 1개 (단일 호스트)")
    kinds = [name for name, cond in [
        ("사설(private)", ip.is_private), ("루프백", ip.is_loopback),
        ("링크-로컬", ip.is_link_local), ("멀티캐스트", ip.is_multicast),
        ("예약됨", ip.is_reserved), ("전역(global)", ip.is_global)] if cond]
    print(f"주소 종류      : {', '.join(kinds) if kinds else '일반'}")
    if args.contains:
        try:
            other = ipaddress.ip_address(args.contains)
        except ValueError as e:
            print(f"오류: --contains 주소가 잘못됐습니다: {e}", file=sys.stderr); return 1
        print(f"포함 여부      : {other} 는 {net} 에 {'포함됩니다' if other in net else '포함되지 않습니다'}")
    if args.split is not None:
        if not net.prefixlen < args.split <= net.max_prefixlen:
            print(f"오류: --split은 {net.prefixlen + 1}~{net.max_prefixlen} 사이여야 합니다.", file=sys.stderr); return 1
        subs = list(net.subnets(new_prefix=args.split))
        print(f"\n/{args.split} 서브넷 {len(subs)}개:")
        for s in subs[:64]:
            print(f"  {s}")
        if len(subs) > 64:
            print(f"  ... 외 {len(subs) - 64}개 생략")
    return 0

if __name__ == "__main__":
    sys.exit(main())
