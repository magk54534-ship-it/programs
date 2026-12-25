# ip-calculator — IP/서브넷 계산기

표준 라이브러리 `ipaddress`로 네트워크 주소, 브로드캐스트, 넷마스크, 사용 가능 호스트 수와 범위를 계산합니다. IPv4/IPv6 모두 지원합니다.

## 사용법

```bash
python3 main.py 192.168.1.10/24
python3 main.py 10.0.0.5 --netmask 255.255.0.0
python3 main.py 192.168.0.0/24 --contains 192.168.0.55 --split 26
python3 main.py 2001:db8::1/64
```

작성자: ?
