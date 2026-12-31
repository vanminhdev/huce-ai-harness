def run_agent(task, call_model, tools, allowed, max_turns=20, max_cost=0.5):
    messages = [{"role": "user", "content": task}]
    trace, cost = [], 0.0
    for turn in range(1, max_turns + 1):
        reply = call_model(messages, tools)
        cost += reply["cost"]
        messages.append({"role": "assistant", "content": reply["text"],
                         "tool_calls": reply["tool_calls"]})
        if not reply["tool_calls"]:
            return {"status": "done", "text": reply["text"],
                    "turns": turn, "cost": round(cost, 4), "trace": trace}
        if cost >= max_cost:
            return {"status": "budget", "text": reply["text"],
                    "turns": turn, "cost": round(cost, 4), "trace": trace}
        for call in reply["tool_calls"]:
            result = execute(call, tools, allowed)
            trace.append((turn, call["name"], result["status"]))
            messages.append({"role": "tool", "id": call["id"],
                             "content": result["content"]})
    return {"status": "max_turns", "text": "", "turns": max_turns,
            "cost": round(cost, 4), "trace": trace}


def execute(call, tools, allowed, limit=8000):
    if not allowed(call["name"], call["args"]):
        return {"status": "denied", "content": "Bị từ chối bởi quy tắc của dự án."}
    try:
        text = str(tools[call["name"]](**call["args"]))
    except Exception as err:
        return {"status": "error", "content": f"Lỗi: {err}"}
    if len(text) > limit:
        text = text[:limit] + f"\n[Đã cắt, còn {len(text) - limit} ký tự]"
    return {"status": "ok", "content": text}
