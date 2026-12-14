import json

MONTHS = ["January","February","March","April","May","June","July","August","September","October","November","December"]
SALES = {"January":410000,"February":435000,"March":482000,"April":460000,"May":501000,"June":490000,"July":520000,"August":515000,"September":530000,"October":548000,"November":570000,"December":610000}

def get_sales(month):
    if not isinstance(month, str) or month not in MONTHS:
        raise ValueError(f"Error - {month!r} is not a valid month. Valid: January..December")
    return SALES[month]

def parse_args(raw):
    try:
        args = json.loads(raw)
    except (json.JSONDecodeError, TypeError) as exc:
        raise ValueError(f"Invalid JSON arguments: {exc}")
    if not isinstance(args, dict) or set(args) != {"month"}:
        raise ValueError("Arguments must be a JSON object containing only 'month'")
    return args

def run_agent(initial, corrections, label, max_retries=2):
    print(f"\n=== {label} ===")
    raw, retries, step = initial, 0, 1
    while True:
        try:
            args = parse_args(raw)
            result = get_sales(args["month"])
            print(f"Step {step}: get_sales({args['month']!r}) -> {result}")
            return f"SUCCESS: {result}"
        except ValueError as exc:
            print("Observation:", exc)
            if retries >= max_retries:
                print(f"Retry limit ({max_retries}) reached; stopping safely.")
                return f"FAILED after {retries} retries: {exc}"
            if not corrections:
                return f"FAILED: {exc}"
            raw = corrections.pop(0)  # scripted LLM correction, based on observation
            retries += 1
            step += 1
            print(f"LLM correction {retries}: {raw}")

if __name__ == "__main__":
    results = [
        run_agent('{"month":"Marchh"}', ['{"month":"March"}'], "1. Correctable month"),
        run_agent('{"month":"Januarry"}', ['{"month":"Febbruary"}','{"month":"NotAMonth"}'], "2. Retry limit"),
        run_agent('{"month": March}', ['{"month":"April"}'], "3. Malformed JSON"),
        run_agent('{"month":"May","send_all":true}', ['{"month":"May"}'], "4. Unexpected argument"),
    ]
    print("\nFINAL RESULTS")
    for i, result in enumerate(results, 1):
        print(f"Scenario {i}: {result}")
