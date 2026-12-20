"""C code generator for Mealy/Moore machines.

Produces a portable C core (fsm_reset/fsm_step/fsm_current_output/fsm_current_state)
plus a small stdin/stdout test harness used by the desktop runtime.

Deterministic mapping: indices follow the JSON arrays' order.
"""
from __future__ import annotations

from typing import Any

from app.fsm_core import FSMError, validate_machine

_SWITCH = "switch"
_TABLE = "table"


def _sanitize_name(name: str | None) -> str:
    base = (name or "fsm").strip().lower()
    out = []
    for ch in base:
        out.append(ch if ch.isalnum() else "_")
    s = "".join(out).strip("_")
    while "__" in s:
        s = s.replace("__", "_")
    return s or "fsm"


def _c_string(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\t", "\\t")


def _load(machine: dict[str, Any]) -> dict[str, Any]:
    report = validate_machine(machine)
    if not report["valid"]:
        errors = report["errors"]
        extra = f" (+{len(errors) - 1} more)" if len(errors) > 1 else ""
        raise FSMError(f"Invalid machine: {errors[0]}{extra}", errors)
    return machine


def generate_c(machine: dict[str, Any], style: str = "switch") -> dict[str, Any]:
    """Generate C source for a machine.

    Returns ``{"code": str, "filename": str, "warnings": list[str]}``.
    """
    if style not in (_SWITCH, _TABLE):
        raise FSMError(f"style must be 'switch' or 'table', got {style!r}.")
    m = _load(machine)
    mtype = m["type"]
    name = m.get("name") or "fsm"
    slug = _sanitize_name(name)
    inputs = list(m["inputs"])
    outputs = list(m["outputs"])
    states = list(m["states"])
    state_ids = [s["id"] for s in states]
    sid_index = {sid: i for i, sid in enumerate(state_ids)}
    in_index = {sym: i for i, sym in enumerate(inputs)}
    out_index = {sym: i for i, sym in enumerate(outputs)}
    initial = sid_index[m["initial_state"]]

    # build transition lookup
    # mealy: (from,input) -> (to, output_idx)
    # moore: (from,input) -> (to, None)
    tmap: dict[tuple[str, str], tuple[str, str | None]] = {}
    for t in m["transitions"]:
        tmap[(t["from"], t["input"])] = (t["to"], t.get("output"))

    moore_state_out = {s["id"]: out_index[s["output"]] for s in states} if mtype == "moore" else {}

    lines: list[str] = []
    w = lines.append
    w("/* Generated FSM C core + desktop test harness */")
    w(f"/* machine: {_c_string(name)} | type: {mtype} | style: {style} */")
    w("#include <stdio.h>")
    w("#include <string.h>")
    w("")
    w(f"#define FSM_NUM_STATES {len(states)}")
    w(f"#define FSM_NUM_INPUTS {len(inputs)}")
    w(f"#define FSM_NUM_OUTPUTS {len(outputs)}")
    w(f"#define FSM_INITIAL_STATE {initial}")
    w("")
    # enums / names
    w("static const char* FSM_STATE_NAMES[FSM_NUM_STATES] = {" + ", ".join(f'"{_c_string(sid)}"' for sid in state_ids) + "};")
    w("static const char* FSM_INPUT_NAMES[FSM_NUM_INPUTS] = {" + ", ".join(f'"{_c_string(s)}"' for s in inputs) + "};")
    w("static const char* FSM_OUTPUT_NAMES[FSM_NUM_OUTPUTS] = {" + ", ".join(f'"{_c_string(s)}"' for s in outputs) + "};")
    w("")
    w("static int fsm_state = FSM_INITIAL_STATE;")
    w("")
    if mtype == "moore":
        arr = ", ".join(str(moore_state_out[sid]) for sid in state_ids)
        w(f"static const int FSM_STATE_OUTPUT[FSM_NUM_STATES] = {{{arr}}};")
    else:
        w("/* Mealy: outputs are per transition; no per-state output. */")
    w("")

    # core API
    w("void fsm_reset(void) { fsm_state = FSM_INITIAL_STATE; }")
    w("int fsm_current_state(void) { return fsm_state; }")
    if mtype == "moore":
        w("int fsm_current_output(void) { return FSM_STATE_OUTPUT[fsm_state]; }")
    else:
        w("int fsm_current_output(void) { return -1; }")
    w("")

    if style == _TABLE:
        _emit_table_core(w, mtype, state_ids, inputs, tmap, sid_index, out_index)
    else:
        _emit_switch_core(w, mtype, state_ids, inputs, tmap, sid_index, out_index)

    _emit_main_harness(w, mtype)

    code = "\n".join(lines) + "\n"
    return {"code": code, "filename": f"{slug}_{style}.c", "warnings": []}


def _emit_switch_core(w, mtype, state_ids, inputs, tmap, sid_index, out_index):
    w("/* Returns output index for the transition, or -1 if transition is undefined. */")
    w("int fsm_step(int input_id) {")
    w("    switch (fsm_state) {")
    for s_idx, sid in enumerate(state_ids):
        w(f"    case {s_idx}: /* { _c_string(sid) } */")
        w("        switch (input_id) {")
        for i_idx, inp in enumerate(inputs):
            entry = tmap.get((sid, inp))
            if entry is None:
                continue
            to, out = entry
            to_idx = sid_index[to]
            if mtype == "moore":
                w(f"        case {i_idx}: fsm_state = {to_idx}; return FSM_STATE_OUTPUT[{to_idx}];")
            else:
                w(f"        case {i_idx}: fsm_state = {to_idx}; return {out_index[out]};")
        w("        default: return -1;")
        w("        }")
        w("        break;")
    w("    default: return -1;")
    w("    }")
    w("    return -1;")
    w("}")
    w("")


def _emit_table_core(w, mtype, state_ids, inputs, tmap, sid_index, out_index):
    # transition tables: next[state][input], out[state][input]; -1 for undefined
    n_states = len(state_ids)
    n_inputs = len(inputs)
    next_rows = []
    out_rows = []
    for sid in state_ids:
        nr = []
        orow = []
        for inp in inputs:
            entry = tmap.get((sid, inp))
            if entry is None:
                nr.append("-1")
                orow.append("-1")
            else:
                to, out = entry
                nr.append(str(sid_index[to]))
                if mtype == "moore":
                    orow.append("-1")  # unused for Moore (output comes from destination state)
                else:
                    orow.append(str(out_index[out]))
        next_rows.append("{" + ", ".join(nr) + "}")
        if mtype == "moore":
            # output not used from table; keep -1
            out_rows.append("{" + ", ".join("-1" for _ in inputs) + "}")
        else:
            out_rows.append("{" + ", ".join(orow) + "}")
    w(f"static const int FSM_NEXT[{n_states}][{n_inputs}] = {{")
    for row in next_rows:
        w(f"    {row},")
    w("};")
    w(f"static const int FSM_OUT[{n_states}][{n_inputs}] = {{")
    for row in out_rows:
        w(f"    {row},")
    w("};")
    w("")
    w("/* Returns output index for the transition, or -1 if transition is undefined. */")
    w("int fsm_step(int input_id) {")
    w("    if (input_id < 0 || input_id >= FSM_NUM_INPUTS) return -1;")
    w("    if (fsm_state < 0 || fsm_state >= FSM_NUM_STATES) return -1;")
    w("    int next = FSM_NEXT[fsm_state][input_id];")
    w("    if (next < 0) return -1;")
    if mtype == "moore":
        w("    fsm_state = next;")
        w("    return FSM_STATE_OUTPUT[fsm_state];")
    else:
        w("    int out = FSM_OUT[fsm_state][input_id];")
        w("    fsm_state = next;")
        w("    return out;")
    w("}")
    w("")


def _emit_main_harness(w, mtype):
    w("/* --- Desktop test harness ---")
    w(" * Protocol (stdin -> stdout, one JSON object per line):")
    w(" *   {\"cmd\":\"reset\"}")
    w(" *   {\"cmd\":\"step\",\"input\":<int>}")
    w(" *   {\"cmd\":\"state\"}")
    w(" *   {\"cmd\":\"output\"}  (Moore current output; -1 for Mealy)")
    w(" *   {\"cmd\":\"info\"}")
    w(" * Responses are JSON lines. */")
    w("")
    w("static int find_input(const char *name) {")
    w("    for (int i = 0; i < FSM_NUM_INPUTS; i++) if (strcmp(FSM_INPUT_NAMES[i], name) == 0) return i;")
    w("    return -1;")
    w("}")
    w("")
    w("static void print_json_string(const char *s) {")
    w("    putchar('\"');")
    w("    for (const unsigned char *p = (const unsigned char*)s; *p; p++) {")
    w("        if (*p == '\\\\' || *p == '\"') { putchar('\\\\'); putchar(*p); }")
    w("        else if (*p == '\\n') { printf(\"\\\\n\"); }")
    w("        else if (*p == '\\t') { printf(\"\\\\t\"); }")
    w("        else putchar(*p);")
    w("    }")
    w("    putchar('\"');")
    w("}")
    w("")
    w("static void print_output_value(int out) {")
    w("    if (out < 0 || out >= FSM_NUM_OUTPUTS) { printf(\"null\"); return; }")
    w("    print_json_string(FSM_OUTPUT_NAMES[out]);")
    w("}")
    w("")
    w("int main(void) {")
    w("    char line[65536];")
    w("    while (fgets(line, sizeof(line), stdin)) {")
    w("        /* very small command parser for known protocol */")
    w("        if (strstr(line, \"\\\"reset\\\"\")) {")
    w("            fsm_reset();")
    w("            printf(\"{\\\"ok\\\":true,\\\"state\\\":%d,\\\"state_name\\\":\", fsm_state);")
    w("            print_json_string(FSM_STATE_NAMES[fsm_state]);")
    if mtype == "moore":
        w("            printf(\",\\\"output\\\":\"); print_output_value(fsm_current_output());")
    else:
        w("            printf(\",\\\"output\\\":null\");")
    w("            printf(\"}\\n\"); fflush(stdout);")
    w("        } else if (strstr(line, \"\\\"step\\\"\")) {")
    w("            int input_id = -1;")
    w("            char iname[1024] = {0};")
    w("            /* try integer input first */")
    w("            char *p = strstr(line, \"\\\"input\\\"\");")
    w("            int got = 0;")
    w("            if (p) {")
    w("                p = strchr(p, ':');")
    w("                if (p) { p++; while (*p==' '||*p=='\\t') p++;")
    w("                    if (*p == '\\\"') {")
    w("                        char *q = p+1; int j=0; while (*q && *q!='\\\"' && j<1023) { iname[j++]=*q++; } iname[j]=0; input_id = find_input(iname); got=1;")
    w("                    } else {")
    w("                        if (sscanf(p, \"%d\", &input_id) == 1) got=1;")
    w("                    }")
    w("                }")
    w("            }")
    w("            if (!got) { printf(\"{\\\"ok\\\":false,\\\"error\\\":\\\"bad input\\\"}\\n\"); fflush(stdout); continue; }")
    w("            if (input_id < 0 || input_id >= FSM_NUM_INPUTS) {")
    w("                printf(\"{\\\"ok\\\":false,\\\"error\\\":\\\"unknown input\\\"}\\n\"); fflush(stdout); continue;")
    w("            }")
    w("            int out = fsm_step(input_id);")
    w("            if (out < 0) { printf(\"{\\\"ok\\\":false,\\\"error\\\":\\\"undefined transition\\\"}\\n\"); fflush(stdout); continue; }")
    w("            printf(\"{\\\"ok\\\":true,\\\"state\\\":%d,\\\"state_name\\\":\", fsm_state);")
    w("            print_json_string(FSM_STATE_NAMES[fsm_state]);")
    w("            printf(\",\\\"output\\\":\"); print_output_value(out);")
    w("            printf(\"}\\n\"); fflush(stdout);")
    w("        } else if (strstr(line, \"\\\"output\\\"\")) {")
    w("            printf(\"{\\\"ok\\\":true,\\\"output\\\":\"); print_output_value(fsm_current_output()); printf(\"}\\n\"); fflush(stdout);")
    w("        } else if (strstr(line, \"\\\"state\\\"\")) {")
    w("            printf(\"{\\\"ok\\\":true,\\\"state\\\":%d,\\\"state_name\\\":\", fsm_state); print_json_string(FSM_STATE_NAMES[fsm_state]); printf(\"}\\n\"); fflush(stdout);")
    w("        } else if (strstr(line, \"\\\"info\\\"\")) {")
    w("            printf(\"{\\\"ok\\\":true,\\\"type\\\":\"); print_json_string(\"" + mtype + "\");")
    w("            printf(\",\\\"num_states\\\":%d,\\\"num_inputs\\\":%d,\\\"num_outputs\\\":%d}\\n\", FSM_NUM_STATES, FSM_NUM_INPUTS, FSM_NUM_OUTPUTS); fflush(stdout);")
    w("        } else if (strstr(line, \"\\\"quit\\\"\")) {")
    w("            printf(\"{\\\"ok\\\":true,\\\"bye\\\":true}\\n\"); fflush(stdout); break;")
    w("        } else {")
    w("            printf(\"{\\\"ok\\\":false,\\\"error\\\":\\\"unknown command\\\"}\\n\"); fflush(stdout);")
    w("        }")
    w("    }")
    w("    return 0;")
    w("}")
