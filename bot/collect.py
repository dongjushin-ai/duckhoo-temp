"""공공 API에서 원자료를 받아 accounts/<계정>/data/<이름>.csv 로 저장 (출처·받은 날짜 포함).

사용: python3 bot/collect.py chart            # datasets.json 의 전부
      python3 bot/collect.py chart 기준금리    # 하나만
키는 환경변수(=GitHub Secrets): ECOS_KEY, KOSIS_KEY, DATA_GO_KR_KEY, LAW_OC
키가 없으면 그 출처만 건너뜀. ECOS 는 키 없이 sample 키로 10줄까지 시험 가능.
"""
import csv, json, os, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KST = timezone(timedelta(hours=9))


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "chart-collector"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def ecos(d):
    """한국은행 ECOS StatisticSearch. d: stat, cycle(A/Q/M/D), start, end, item(선택)"""
    key = os.environ.get("ECOS_KEY", "sample")
    parts = [key, "json", "kr", "1", str(d.get("rows", 1000 if key != "sample" else 10)), d["stat"], d["cycle"], d["start"], d["end"]]
    if d.get("item"):
        parts.append(d["item"])
    js = get_json("https://ecos.bok.or.kr/api/StatisticSearch/" + "/".join(urllib.parse.quote(p) for p in parts))
    if "StatisticSearch" not in js:
        raise RuntimeError(js.get("RESULT", js))
    rows = js["StatisticSearch"]["row"]
    src = f"한국은행 ECOS 「{rows[0]['STAT_NAME']}」" if rows else "한국은행 ECOS"
    return [{"기간": r["TIME"], "항목": r.get("ITEM_NAME1"), "값": r["DATA_VALUE"], "단위": r.get("UNIT_NAME")} for r in rows], src


def kosis(d):
    """KOSIS 통계자료 API (statisticsParameterData). d: orgId, tblId, itmId, objL1.., prdSe, startPrdDe, endPrdDe"""
    key = os.environ.get("KOSIS_KEY")
    if not key:
        raise LookupError("KOSIS_KEY 없음")
    q = {"method": "getList", "apiKey": key, "format": "json", "jsonVD": "Y"}
    q.update({k: v for k, v in d.items() if k not in ("source", "name", "title")})
    js = get_json("https://kosis.kr/openapi/Param/statisticsParameterData.do?" + urllib.parse.urlencode(q))
    if isinstance(js, dict) and js.get("err"):
        raise RuntimeError(js)
    src = f"국가데이터처 KOSIS 「{js[0].get('TBL_NM', d['tblId'])}」" if js else "KOSIS"
    return [{"기간": r.get("PRD_DE"), "항목": " ".join(filter(None, [r.get("C1_NM"), r.get("C2_NM"), r.get("ITM_NM")])),
             "값": r.get("DT"), "단위": r.get("UNIT_NM")} for r in js], src


def datagokr(d):
    """공공데이터포털 OpenAPI (서비스마다 주소·인자가 다름). d: url, params, items(응답 안 목록 경로, 점으로)"""
    key = os.environ.get("DATA_GO_KR_KEY")
    if not key:
        raise LookupError("DATA_GO_KR_KEY 없음")
    q = dict(d.get("params", {}), serviceKey=key, type="json", returnType="json")
    js = get_json(d["url"] + "?" + urllib.parse.urlencode(q))
    node = js
    for k in d.get("items", "response.body.items.item").split("."):
        node = node.get(k, {}) if isinstance(node, dict) else node
    return (node if isinstance(node, list) else [node]), d.get("title", "공공데이터포털")


def law(d):
    """법제처 국가법령정보 OPEN API. d: target(law 등), query"""
    oc = os.environ.get("LAW_OC")
    if not oc:
        raise LookupError("LAW_OC 없음")
    q = {"OC": oc, "target": d.get("target", "law"), "type": "JSON", "query": d["query"]}
    js = get_json("https://www.law.go.kr/DRF/lawSearch.do?" + urllib.parse.urlencode(q))
    items = js.get("LawSearch", {}).get("law", [])
    return (items if isinstance(items, list) else [items]), "법제처 국가법령정보센터"


SOURCES = {"ecos": ecos, "kosis": kosis, "datagokr": datagokr, "law": law}


def main(argv):
    acct = argv[0] if argv else "chart"
    only = argv[1] if len(argv) > 1 else None
    base = ROOT / "accounts" / acct
    sets = json.loads((base / "datasets.json").read_text(encoding="utf-8"))
    out = base / "data"
    out.mkdir(exist_ok=True)
    today = datetime.now(KST).strftime("%Y-%m-%d")
    ok = fail = 0
    for d in sets:
        if only and d["name"] != only:
            continue
        try:
            rows, src = SOURCES[d["source"]](d)
        except LookupError as e:
            print(f"[건너뜀] {d['name']}: {e}")
            continue
        except Exception as e:
            print(f"[실패] {d['name']}: {e}")
            fail += 1
            continue
        f = out / f"{d['name']}.csv"
        with open(f, "w", encoding="utf-8-sig", newline="") as fh:
            fh.write(f"# 출처: {src} · 받은 날짜 {today}\n")
            if rows:
                w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), extrasaction="ignore")
                w.writeheader()
                w.writerows(rows)
        print(f"[저장] {d['name']}: {len(rows)}줄 → {f.relative_to(ROOT)}")
        ok += 1
    print(f"끝: 저장 {ok} / 실패 {fail}")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
