"""
8회차 "말로 시키면 척!" - LLM 연동 & 종합 프로젝트
------------------------------------------------------------------
실행:  python ep08_llm_robot.py "빨간 블록을 상자에 넣어줘"

배우는 것:
  1) 자연어 명령 → 구조화된 동작 계획(대상/동작/목적지) 변환
  2) LLM 사용 방법 두 가지: OpenAI API / Ollama(로컬)
  3) 1~7회차 통합: 말 → (LLM) → 인식 → 픽 앤 플레이스

* API 키가 없거나 Ollama가 없어도 동작하도록, 규칙 기반 fallback 파서를
  포함했습니다. 흐름 학습용으로 바로 실행됩니다.
"""
import sys
import json

SYSTEM_PROMPT = (
    "너는 로봇 명령 해석기다. 사용자의 한국어/영어 문장을 읽고 "
    "반드시 JSON만 출력해라. 형식: "
    '{"target": "물체이름", "action": "집기", "destination": "목적지"}'
)

# ── 방법 A) OpenAI API ────────────────────────────
def parse_with_openai(text):
    from openai import OpenAI
    client = OpenAI()  # 환경변수 OPENAI_API_KEY 필요
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "system", "content": SYSTEM_PROMPT},
                  {"role": "user", "content": text}],
        response_format={"type": "json_object"},
    )
    return json.loads(resp.choices[0].message.content)

# ── 방법 B) Ollama (로컬, 무료) ───────────────────
def parse_with_ollama(text):
    import requests
    r = requests.post("http://localhost:11434/api/generate", json={
        "model": "llama3",
        "prompt": SYSTEM_PROMPT + "\n\n문장: " + text,
        "format": "json", "stream": False,
    }, timeout=30)
    return json.loads(r.json()["response"])

# ── 방법 C) 규칙 기반 fallback (키/서버 없이 동작) ──
def parse_with_rules(text):
    colors = {"빨간": "red", "초록": "green", "파란": "blue", "노란": "yellow"}
    target = next((f"{v} block" for k, v in colors.items() if k in text), "object")
    dest = "box" if ("상자" in text or "box" in text) else "table"
    return {"target": target, "action": "집기", "destination": dest}

def parse_command(text):
    for name, fn in [("OpenAI", parse_with_openai),
                     ("Ollama", parse_with_ollama),
                     ("규칙기반", parse_with_rules)]:
        try:
            plan = fn(text)
            print(f"[LLM: {name}] 해석 성공")
            return plan
        except Exception as e:
            print(f"[LLM: {name}] 사용 불가 → 다음 방법 시도 ({type(e).__name__})")
    return parse_with_rules(text)

# ── 통합 실행: 말 → 인식 → 픽 앤 플레이스 ─────────
def find_object(target):
    """실제로는 ep06/07의 YOLO+ArUco로 위치를 찾음. 여기선 예시 좌표."""
    print(f"  👁️  카메라로 '{target}' 위치 탐색 → (0.5, 0.0, 0.05)")
    return [0.5, 0.0, 0.05]

def pick_and_place(pick, place_name):
    """실제로는 ep05의 pick_and_place 호출."""
    print(f"  🦾 로봇팔이 {pick} 에서 집어 '{place_name}' 로 이동 → 놓기 완료 ✅")

def main():
    text = sys.argv[1] if len(sys.argv) > 1 else "빨간 블록을 상자에 넣어줘"
    print(f"🗣️  명령: {text}\n")
    plan = parse_command(text)
    print("📋 동작 계획:", json.dumps(plan, ensure_ascii=False))
    pos = find_object(plan["target"])
    pick_and_place(pos, plan["destination"])
    print("\n🎉 말 한마디로 보고 → 판단 → 행동 완료! (피지컬 AI)")

if __name__ == "__main__":
    main()
