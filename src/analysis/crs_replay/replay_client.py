"""컨테이너 안에서 Apache 를 켜고 요청을 다시 보낸 뒤, 요청별로 걸린 규칙 ID 를 모은다(Python 3.6 표준 라이브러리만).

상대는 항상 127.0.0.1 이고 컨테이너는 --network none 으로 띄운다. SR-BH 요청 줄에는 외부 주소가 들어 있어
(예: CONNECT, 절대 URI) 네트워크 자체를 끊어 두는 편이 안전하다.
입력: /data/requests.jsonl.gz (한 줄 = [번호, 헤더부, 바디]) · 출력: /data/<인자>.csv.gz (번호, 상태 코드, 규칙 ID 목록)
"""
import csv
import gzip
import json
import os
import re
import socket
import struct
import subprocess
import sys
import time
from multiprocessing import Pool

AUDIT_LOG = "/var/log/apache2/modsec_audit.log"
RULE_ID = re.compile(r'\[id "(\d+)"\]')


def send(item):
    rid, head, body = item
    data = head.encode("utf-8") + body.encode("utf-8")
    for attempt in range(3):
        try:
            sock = socket.create_connection(("127.0.0.1", 80), timeout=20)
            # RST 로 닫아 TIME_WAIT 로 포트가 바닥나는 것을 막는다.
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
            try:
                sock.sendall(data)
                chunks = []
                while True:
                    chunk = sock.recv(65536)
                    if not chunk:
                        break
                    chunks.append(chunk)
            finally:
                sock.close()
            reply = b"".join(chunks).decode("latin-1")
            uid = re.search(r"X-UID: (\S+)", reply)
            status = reply.split(" ", 2)[1] if reply.startswith("HTTP/") else "none"
            return rid, status, uid.group(1) if uid else ""
        except OSError:
            time.sleep(0.2 * (attempt + 1))
    return rid, "error", ""


def read_rules(path):
    """감사 로그에서 거래 ID 별 규칙 ID 집합. PCRE 한도 초과는 규칙이 조용히 빠지는 원인이라 따로 표시한다."""
    rules, uid, section = {}, None, ""
    with open(path, encoding="latin-1") as handle:
        for line in handle:
            if line.startswith("--") and line.rstrip().endswith("--"):
                section = line.rstrip()[-3]
            elif section == "A" and line.startswith("["):
                uid = line.split("] ", 1)[1].split(" ", 1)[0]
                rules[uid] = set()
            elif section == "H" and line.startswith("Message:"):
                rules[uid].update(RULE_ID.findall(line))
                if "PCRE limits exceeded" in line:
                    rules[uid].add("pcre_limit")
    return rules


def main():
    subprocess.check_call(["apachectl", "start"], env=dict(os.environ))
    time.sleep(2)
    with gzip.open("/data/requests.jsonl.gz", "rt", encoding="utf-8") as handle, \
            gzip.open("/data/" + sys.argv[1] + ".csv.gz", "wt", encoding="utf-8", newline="") as out, Pool(24) as pool:
        writer = csv.writer(out)
        writer.writerow(["rid", "status", "logged", "rules"])
        done, start = 0, time.time()
        while True:
            # 감사 로그가 수 GB 로 커지지 않게 묶음마다 읽고 비운다.
            batch = [json.loads(line) for _, line in zip(range(20000), handle)]
            if not batch:
                break
            sent = pool.map(send, batch, chunksize=50)
            time.sleep(1)  # 응답 뒤에 쓰이는 마지막 감사 로그를 기다린다
            rules = read_rules(AUDIT_LOG)
            open(AUDIT_LOG, "w").close()
            for rid, status, uid in sent:
                writer.writerow([rid, status, int(uid in rules), " ".join(sorted(rules.get(uid, ())))])
            done += len(batch)
            print(done, round(time.time() - start), "s", flush=True)


if __name__ == "__main__":
    main()
