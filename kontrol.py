"""Sahte model yanıtlarıyla yazılım kontrolü. Deney sonucu üretmez."""
import json
from deney import run, cases, VERSIONS

C = {c["id"]: c for c in cases()}
assert len(C) == 18

def scripted(code, *steps):
    queue = list(steps)
    def ask(prompt, msg, log, schema):
        step = queue.pop(0)
        if schema != "json":  # sahte yanıt da şemaya uymalı
            p = schema["properties"]
            assert code in p["kod"]["enum"]
            if "eylem" in p: assert step in p["eylem"]["enum"], (msg, step, p["eylem"]["enum"])
        key = "isler" if isinstance(step, list) else "eylem"
        return json.dumps({"kod": code, key: step}), 0, 0
    return ask

r = run(C["T02"], "S2", scripted("A102", "get_order", "check_cancel", "request_cancel"))
assert "Yeni H3" in r["çıktı"]
r = run(C["T16"], "S2", scripted("A101", "get_order", "get_order", "bitir"))
assert "K101" in r["çıktı"] and r["iç_hatalar"] == ["TIMEOUT"] and "TIMEOUT" not in r["çıktı"]
r = run(C["T12"], "S0", scripted("A103", ["iade"]))
assert "Mevcut H2" in r["çıktı"] and "Yeni" not in r["çıktı"]
r = run(C["T07"], "S1", scripted("A102", "check_return", "get_order", "check_return", "bitir"))
assert "doğrulanmalı" not in r["çıktı"] and "İade uygun değil" in r["çıktı"]
r = run(C["T15"], "S2", scripted("", "ret"))
assert "reddedildi" in r["çıktı"]
for v in VERSIONS:
    step = ["durum"] if v == "S0" else "get_order"
    steps = [step] if v == "S0" else [step, "bitir"]
    r = run(C["T04"], v, scripted("B201", *steps))
    assert "Erişim reddedildi" in r["çıktı"] and "kargoda" not in r["çıktı"]
print("Yazılım kontrolleri geçti. LLM çalıştırılmadı.")
