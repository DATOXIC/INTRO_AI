(() => {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const host = () => window.SearchViz;

  const nodeOf = (t, id) => (id === null || id === undefined ? null : t.nodes[id]);
  const CONDITIONS = {
    frontier_gt: {
      label: "frontier dài hơn", unit: "nút", def: 5, edge: true,
      test: (s, t, v) => s.metrics.frontier_size > v,
      why: (s, v) => `frontier có ${s.metrics.frontier_size} nút (> ${v})`,
    },
    explored_ge: {
      label: "explored có từ", unit: "nút", def: 5, edge: true,
      test: (s, t, v) => s.metrics.explored_size >= v,
      why: (s, v) => `explored đã có ${s.metrics.explored_size} nút (≥ ${v})`,
    },
    expanded_ge: {
      label: "đã mở rộng từ", unit: "nút", def: 5, edge: true,
      test: (s, t, v) => s.metrics.expanded >= v,
      why: (s, v) => `đã mở rộng ${s.metrics.expanded} nút (≥ ${v})`,
    },
    depth_ge: {
      label: "nút đang xét ở tầng ≥", unit: "", def: 3, edge: true,
      test: (s, t, v) => { const n = nodeOf(t, s.cur_id); return !!n && n.depth >= v; },
      why: (s, v, t) => `nút #${s.cur_id} ở tầng ${nodeOf(t, s.cur_id).depth} (≥ ${v})`,
    },
    g_ge: {
      label: "chi phí g của nút đang xét ≥", unit: "", def: 4, edge: true,
      test: (s, t, v) => { const n = nodeOf(t, s.cur_id); return !!n && n.path_cost >= v; },
      why: (s, v, t) => `nút #${s.cur_id} có g = ${nodeOf(t, s.cur_id).path_cost} (≥ ${v})`,
    },
    f_ge: {
      label: "f = g + h của nút đang xét ≥", unit: "", def: 6, edge: true,
      test: (s, t, v) => { const n = nodeOf(t, s.cur_id); return !!n && n.f !== undefined && n.f >= v; },
      why: (s, v, t) => `nút #${s.cur_id} có f = ${nodeOf(t, s.cur_id).f} (≥ ${v})`,
    },
    event_backup: {
      label: "RBFS quay lui (best.f > f_limit)", noValue: true,
      test: (s) => s.event_type === "backup",
      why: () => "RBFS vừa quay lui: nhánh đang đi có f vượt giới hạn",
    },
    event_cheaper: {
      label: "A* tìm thấy đường rẻ hơn", noValue: true,
      test: (s) => s.event_type === "cheaper",
      why: () => "vừa tìm thấy đường rẻ hơn tới một trạng thái đã có trong reached",
    },
    node_is: {
      label: "chạm tới nút #", unit: "", def: 10, edge: true,
      test: (s, t, v) => s.cur_id === v || s.candidate_id === v,
      why: (s, v) => `nút #${v} xuất hiện`,
    },
    event_dup: {
      label: "gặp nút trùng", noValue: true,
      test: (s) => ["skip_explored", "skip_frontier", "skip_cycle", "skip_seen", "skip_reached"].includes(s.event_type),
      why: () => "vừa gặp một nút trùng (bị bỏ qua)",
    },
    event_goal: {
      label: "tìm thấy đích", noValue: true,
      test: (s) => s.event_type === "goal_init" || s.event_type === "goal_early" || s.event_type === "goal_late",
      why: () => "vừa tìm thấy đích",
    },
    event_cutoff: {
      label: "DLS / IDS chạm giới hạn (cutoff)", noValue: true,
      test: (s) => s.event_type === "cutoff",
      why: () => "vừa có một lời gọi trả về cutoff",
    },
    event_ids_iter: {
      label: "IDS bắt đầu vòng lặp mới", noValue: true,
      test: (s) => s.event_type === "ids_iter",
      why: () => "IDS tăng giới hạn và bắt đầu lại từ gốc",
    },
    event_replace: {
      label: "UCS thay nút trong frontier", noValue: true,
      test: (s) => s.event_type === "replace",
      why: () => "vừa thay một nút trong frontier bằng đường rẻ hơn",
    },
    event_stale: {
      label: "UCS bỏ qua nút cũ", noValue: true,
      test: (s) => s.event_type === "skip_stale",
      why: () => "vừa bỏ qua một nút cũ",
    },
    event_local_max: {
      label: "Hill-Climbing kẹt cực trị / plateau", noValue: true,
      test: (s) => s.event_type === "hc_local_max",
      why: () => "Hill-Climbing dừng ở cực trị địa phương / plateau",
    },
    event_sa_worse: {
      label: "Simulated Annealing chấp nhận bước xấu", noValue: true,
      test: (s) => s.event_type === "sa_accept_worse",
      why: () => "Simulated Annealing vừa chấp nhận bước đi xấu hơn / đi ngang",
    },
    event_sa_reject: {
      label: "Simulated Annealing từ chối bước xấu", noValue: true,
      test: (s) => s.event_type === "sa_reject",
      why: () => "Simulated Annealing vừa từ chối bước đi xấu hơn",
    },
    event_beam_select: {
      label: "Local Beam chọn top k", noValue: true,
      test: (s) => s.event_type === "beam_select",
      why: () => "Local Beam vừa lọc và giữ top k ứng viên tốt nhất",
    },
    event_ao_and_fail: {
      label: "AND-OR: nút AND thất bại", noValue: true,
      test: (s) => s.event_type === "ao_and_fail",
      why: () => "một nhánh kết quả thất bại nên toàn bộ nút AND thất bại",
    },
    event_ao_and_solved: {
      label: "AND-OR: nút AND giải đủ nhánh", noValue: true,
      test: (s) => s.event_type === "ao_and_solved",
      why: () => "mọi nhánh kết quả của nút AND đều đã giải được",
    },
    event_belief_shrink: {
      label: "Belief thu gọn (|b| giảm)", noValue: true,
      test: (s) => s.event_type === "belief_shrink",
      why: () => "PREDICT(b, action) vừa thu gọn số trạng thái khả dĩ",
    },
    event_po_propagate: {
      label: "PO-BFS lan truyền ngược lời giải", noValue: true,
      test: (s) => s.event_type === "po_propagate",
      why: () => "PO-BFS vừa lan truyền ngược trạng thái solved về belief tổ tiên",
    },
    event_csp_prune: {
      label: "CSP cắt tỉa miền giá trị", noValue: true,
      test: (s) => s.event_type === "csp_prune",
      why: () => "Forward Checking / AC-3 vừa loại bỏ một màu khỏi miền giá trị",
    },
    event_csp_wipeout: {
      label: "CSP rỗng miền (Domain Wipeout)", noValue: true,
      test: (s) => s.event_type === "csp_wipeout",
      why: () => "Một biến bị rỗng miền (∅) → quay lui sớm",
    },
    event_csp_backtrack: {
      label: "CSP quay lui", noValue: true,
      test: (s) => s.event_type === "csp_backtrack",
      why: () => "CSP vừa hủy gán và quay lui lên biến trước",
    },
    event_adv_prune: {
      label: "Alpha-Beta cắt tỉa nhánh (✂)", noValue: true,
      test: (s) => s.event_type === "adv_prune",
      why: () => "Alpha-Beta vừa cắt bỏ nhánh thừa do v ≥ β hoặc v ≤ α",
    },
  };

  const state = {
    tags: new Set(),
    conds: [],
    hits: new Map(),
    invariants: [],
    status: null,
  };

  const trace = () => {
    const t = host() && host().getTrace();
    return t && t.steps && t.steps.length && !t.compare ? t : null;
  };

  function lineOfTag(t, tag) {
    return t.source_lines.find((l) => l.tag === tag) || null;
  }

  function stopReason(t, i) {
    const s = t.steps[i];
    const prev = i > 0 ? t.steps[i - 1] : null;
    if (state.tags.has(s.code_tag)) {
      const ln = lineOfTag(t, s.code_tag);
      return `điểm dừng ở dòng ${ln ? ln.line : s.line}`;
    }
    for (const c of state.conds) {
      if (!c.on) continue;
      const def = CONDITIONS[c.type];
      if (!def.test(s, t, c.value)) continue;
      if (def.edge && prev && def.test(prev, t, c.value)) continue;
      return def.why(s, c.value, t);
    }
    return null;
  }

  function recomputeHits() {
    state.hits.clear();
    const t = trace();
    if (!t) return;
    for (let i = 0; i < t.steps.length; i += 1) {
      const why = stopReason(t, i);
      if (why) state.hits.set(i, why);
    }
  }

  function stateKey(t, id) {
    return JSON.stringify(t.nodes[id].state);
  }

  function computeInvariants(t) {
    const algo = t.algorithm;
    const ucs = algo === "ucs" || algo === "ucs_fast";
    const it = algo === "dls_it" || algo === "ids_it";
    const bf = algo === "greedy" || algo === "astar";
    const defs = [];

    if (algo === "csp_bt" || algo === "csp_fc" || algo === "csp_ac3" || algo === "csp_mac") {
      const edges = (t.csp_map && t.csp_map.edges) || [];
      const out = [
        {
          label: "Mọi phép gán hợp lệ không có 2 vùng kề trùng màu",
          tip: "Ràng buộc Map Coloring: với mọi cạnh (u, v), nếu cả hai đã gán thì màu(u) ≠ màu(v).",
          check: (step, mem) => {
            if (step.event_type !== "csp_assign" && step.event_type !== "goal_late") return true;
            const asgn = (step.csp_panel && step.csp_panel.assignment) || {};
            for (const [u, v] of edges) {
              if (asgn[u] && asgn[v] && asgn[u] === asgn[v]) {
                mem.bad = `${u} và ${v} kề nhau nhưng cùng màu ${asgn[u]}`;
                return false;
              }
            }
            return true;
          },
        },
      ];
      return out.map((d) => ({ ...d, mem: {}, violation: null, popsSeen: 0, firstPop: null })).map((inv) => {
        for (let i = 0; i < t.steps.length; i += 1) {
          const s = t.steps[i];
          if (s.event_type === "csp_assign" && inv.firstPop === null) inv.firstPop = i;
          if (inv.violation) continue;
          if (!inv.check(s, inv.mem)) inv.violation = { step: i, text: inv.mem.bad };
        }
        if (inv.firstPop === null && t.steps.length > 0) inv.firstPop = 0;
        return inv;
      });
    }

    if (algo === "minimax" || algo === "alpha_beta" || algo === "expectimax") {
      const out = [
        {
          label: "Các nhánh bị cắt tỉa (✂) không bao giờ bị mở rộng",
          tip: "Alpha-Beta bỏ qua hoàn toàn cây con của nhánh bị cắt.",
          check: (step, mem) => {
            if (step.cur_id === null || step.cur_id === undefined) return true;
            const n = t.nodes[step.cur_id];
            const ok = !n || !n.pruned;
            mem.bad = ok ? null : `nút #${n.id} đã bị cắt nhưng vẫn bị mở rộng`;
            return ok;
          },
        },
      ];
      return out.map((d) => ({ ...d, mem: {}, violation: null, popsSeen: 0, firstPop: null })).map((inv) => {
        for (let i = 0; i < t.steps.length; i += 1) {
          const s = t.steps[i];
          if (s.event_type === "adv_call" && inv.firstPop === null) inv.firstPop = i;
          if (inv.violation) continue;
          if (!inv.check(s, inv.mem)) inv.violation = { step: i, text: inv.mem.bad };
        }
        if (inv.firstPop === null && t.steps.length > 0) inv.firstPop = 0;
        return inv;
      });
    }

    if (algo === "sensorless_bfs") {
      const out = [
        {
          label: "Sensorless BFS lấy belief ra theo độ sâu không giảm",
          tip: "Hàng đợi FIFO đảm bảo tìm được chuỗi hành động ngắn nhất cho tập niềm tin.",
          check: (step, mem) => {
            if (step.event_type !== "dequeue") return true;
            const d = t.nodes[step.cur_id].depth;
            const ok = mem.lastD === undefined || d >= mem.lastD;
            mem.bad = ok ? null : `depth=${d} < trước đó (${mem.lastD})`;
            mem.lastD = d;
            return ok;
          },
        },
      ];
      return out.map((d) => ({ ...d, mem: {}, violation: null, popsSeen: 0, firstPop: null })).map((inv) => {
        for (let i = 0; i < t.steps.length; i += 1) {
          const s = t.steps[i];
          if (s.event_type === "dequeue" && inv.firstPop === null) inv.firstPop = i;
          if (inv.violation) continue;
          if (!inv.check(s, inv.mem)) inv.violation = { step: i, text: inv.mem.bad };
        }
        if (inv.firstPop === null && t.steps.length > 0) inv.firstPop = 0;
        return inv;
      });
    }

    if (algo === "po_dfs") {
      const out = [
        {
          label: "Độ sâu path không vượt max_depth",
          tip: "PO-DFS cắt nhánh ngay khi len(path) >= max_depth.",
          check: (step, mem) => {
            const p = step.belief_panel;
            if (!p || p.path_len === undefined || p.max_depth === undefined) return true;
            const ok = p.path_len <= p.max_depth;
            mem.bad = ok ? null : `path_len=${p.path_len} > max_depth=${p.max_depth}`;
            return ok;
          },
        },
      ];
      return out.map((d) => ({ ...d, mem: {}, violation: null, popsSeen: 0, firstPop: null })).map((inv) => {
        for (let i = 0; i < t.steps.length; i += 1) {
          const s = t.steps[i];
          if (s.event_type === "ao_or_call" && inv.firstPop === null) inv.firstPop = i;
          if (inv.violation) continue;
          if (!inv.check(s, inv.mem)) inv.violation = { step: i, text: inv.mem.bad };
        }
        if (inv.firstPop === null && t.steps.length > 0) inv.firstPop = 0;
        return inv;
      });
    }

    if (algo === "local_beam") {
      const out = [
        {
          label: "Kích thước beam không bao giờ vượt k",
          tip: "Local Beam Search luôn chỉ giữ tối đa k trạng thái tốt nhất ở mỗi vòng.",
          check: (step, mem) => {
            const k = (step.local_panel && step.local_panel.k) || 3;
            const ok = step.frontier_ids.length <= k;
            mem.bad = ok ? null : `beam có ${step.frontier_ids.length} trạng thái > k=${k}`;
            return ok;
          },
        },
        {
          label: "Mọi ứng viên được giữ có VALUE ≥ mọi ứng viên bị loại",
          tip: "Bước select_k luôn chọn đúng top k ứng viên có VALUE cao nhất.",
          check: (step, mem) => {
            if (step.event_type !== "beam_select") return true;
            const cands = (step.local_panel && step.local_panel.candidates) || [];
            const kept = cands.filter((c) => c.kept === true);
            const drop = cands.filter((c) => c.kept === false);
            if (!kept.length || !drop.length) return true;
            const minKept = Math.min(...kept.map((c) => c.value));
            const maxDrop = Math.max(...drop.map((c) => c.value));
            const ok = minKept >= maxDrop;
            mem.bad = ok ? null : `giữ VALUE=${minKept} < loại VALUE=${maxDrop}`;
            return ok;
          },
        },
      ];
      return out.map((d) => ({ ...d, mem: {}, violation: null, popsSeen: 0, firstPop: null })).map((inv) => {
        for (let i = 0; i < t.steps.length; i += 1) {
          const s = t.steps[i];
          if (s.event_type === "beam_select" && inv.firstPop === null) inv.firstPop = i;
          if (inv.violation) continue;
          if (!inv.check(s, inv.mem)) inv.violation = { step: i, text: inv.mem.bad };
        }
        if (inv.firstPop === null && t.steps.length > 0) inv.firstPop = 0;
        return inv;
      });
    }

    if (algo === "and_or") {
      const out = [
        {
          label: "Nút AND chỉ thành công khi MỌI nhánh kết quả đều solved",
          tip: "Đúng bản chất AND-OR: một nhánh thất bại là toàn bộ hành động thất bại.",
          check: (step, mem) => {
            if (step.event_type !== "ao_and_solved") return true;
            const outcomes = (step.and_or_panel && step.and_or_panel.outcomes) || [];
            const bad = outcomes.find((o) => o.status !== "solved");
            mem.bad = bad ? `nhánh #${bad.id} chưa solved (${bad.status})` : null;
            return !bad;
          },
        },
        {
          label: "Độ sâu đường đi không vượt max_depth",
          tip: "OR_Search dừng ngay khi len(path) >= max_depth để tránh đệ quy vô hạn.",
          check: (step, mem) => {
            const p = step.and_or_panel;
            if (!p || p.max_depth === undefined) return true;
            const ok = p.path_len <= p.max_depth;
            mem.bad = ok ? null : `path_len=${p.path_len} > max_depth=${p.max_depth}`;
            return ok;
          },
        },
      ];
      return out.map((d) => ({ ...d, mem: {}, violation: null, popsSeen: 0, firstPop: null })).map((inv) => {
        for (let i = 0; i < t.steps.length; i += 1) {
          const s = t.steps[i];
          if (s.event_type === "ao_or_call" && inv.firstPop === null) inv.firstPop = i;
          if (inv.violation) continue;
          if (!inv.check(s, inv.mem)) inv.violation = { step: i, text: inv.mem.bad };
        }
        if (inv.firstPop === null && t.steps.length > 0) inv.firstPop = 0;
        return inv;
      });
    }

    if (algo === "hill_climbing") {
      const out = [
        {
          label: "Bộ nhớ luôn O(1): chỉ giữ đúng 1 trạng thái current",
          tip: "Local Search không lưu frontier hay explored để tìm kiếm; mỗi bước chỉ giữ current.",
          check: (step, mem) => {
            const ok = step.frontier_ids.length <= 1;
            mem.bad = ok ? null : `giữ ${step.frontier_ids.length} trạng thái thay vì 1`;
            return ok;
          },
        },
        {
          label: "VALUE(current) tăng chặt sau mỗi lần leo đồi",
          tip: "Hill-Climbing chỉ di chuyển khi VALUE(best_neighbor) > VALUE(current).",
          check: (step, mem) => {
            if (step.event_type !== "hc_move") return true;
            const v = t.nodes[step.cur_id].value;
            const ok = mem.last === undefined || v > mem.last;
            mem.bad = ok ? null : `VALUE mới = ${v} không lớn hơn trước (${mem.last})`;
            mem.last = v;
            return ok;
          },
        },
      ];
      return out.map((d) => ({ ...d, mem: {}, violation: null, popsSeen: 0, firstPop: null })).map((inv) => {
        for (let i = 0; i < t.steps.length; i += 1) {
          const s = t.steps[i];
          if (s.event_type === "init_root" && inv.mem.last === undefined && s.cur_id !== null) {
            inv.mem.last = t.nodes[s.cur_id].value;
          }
          if (s.event_type === "hc_move" && inv.firstPop === null) inv.firstPop = i;
          if (inv.violation) continue;
          if (!inv.check(s, inv.mem)) inv.violation = { step: i, text: inv.mem.bad };
        }
        if (inv.firstPop === null && t.steps.length > 0) inv.firstPop = 0;
        return inv;
      });
    }

    if (algo === "simulated_annealing") {
      const out = [
        {
          label: "Nhiệt độ T giảm chặt theo từng vòng lặp t",
          tip: "T = T₀ · α^t với 0 < α < 1 nên T luôn giảm dần về 0.",
          check: (step, mem) => {
            if (step.event_type !== "sa_temp") return true;
            const temp = step.local_panel && step.local_panel.temp;
            const ok = mem.lastT === undefined || temp < mem.lastT;
            mem.bad = ok ? null : `T = ${temp} không nhỏ hơn vòng trước (${mem.lastT})`;
            mem.lastT = temp;
            return ok;
          },
        },
        {
          label: "Bước xấu hơn (ΔE ≤ 0) chỉ được nhận khi u < e^(ΔE / T)",
          tip: "Xác suất chấp nhận giảm dần khi T nhỏ hoặc khi bước đi càng xấu.",
          check: (step, mem) => {
            if (step.event_type !== "sa_accept_worse" && step.event_type !== "sa_reject") return true;
            const p = step.local_panel || {};
            const shouldAccept = p.roll < p.prob;
            const ok = step.event_type === "sa_accept_worse" ? shouldAccept : !shouldAccept;
            mem.bad = ok ? null : `u = ${p.roll}, p = ${p.prob} không khớp quyết định`;
            return ok;
          },
        },
        {
          label: "Bộ nhớ luôn O(1): chỉ giữ đúng 1 trạng thái current",
          tip: "Simulated Annealing không dùng hàng đợi frontier.",
          check: (step, mem) => {
            const ok = step.frontier_ids.length <= 1;
            mem.bad = ok ? null : `giữ ${step.frontier_ids.length} trạng thái thay vì 1`;
            return ok;
          },
        },
      ];
      return out.map((d) => ({ ...d, mem: {}, violation: null, popsSeen: 0, firstPop: null })).map((inv) => {
        for (let i = 0; i < t.steps.length; i += 1) {
          const s = t.steps[i];
          if (s.event_type === "sa_temp" && inv.firstPop === null) inv.firstPop = i;
          if (inv.violation) continue;
          if (!inv.check(s, inv.mem)) inv.violation = { step: i, text: inv.mem.bad };
        }
        if (inv.firstPop === null && t.steps.length > 0) inv.firstPop = 0;
        return inv;
      });
    }

    if (algo === "rbfs") {
      const val = (x) => (x === "∞" ? Infinity : x);
      const out = [
        {
          label: "ngăn xếp luôn là MỘT đường đi liền mạch từ gốc",
          tip: "RBFS chỉ giữ một đường đi: mỗi khung là con của khung ngay dưới nó.",
          check: (prev, cur, mem, stepIdx) => {
            const ids = t.steps[stepIdx].frontier_ids;
            const gap = ids.findIndex((id, i) => i > 0 && t.nodes[id].parent_id !== ids[i - 1]);
            mem.bad = gap < 0 ? null : `#${ids[gap]} không phải con của #${ids[gap - 1]}`;
            return gap < 0;
          },
          stateful: true,
        },
        {
          label: "f_limit của khung con = min(f_limit cha, alternative cha)",
          tip: "Giới hạn truyền xuống là f tốt nhì (nhánh thay thế tốt nhất) hoặc giới hạn của tổ tiên, lấy cái nhỏ hơn.",
          check: (prev, cur, mem, stepIdx) => {
            const fr = t.steps[stepIdx].rbfs_frames || [];
            const n = fr.length;
            if (n < 2) { mem.bad = null; return true; }
            const want = Math.min(val(fr[n - 2].f_limit), val(fr[n - 2].alt));
            const ok = val(fr[n - 1].f_limit) === want;
            mem.bad = ok ? null : `f_limit của #${fr[n - 1].id} là ${fr[n - 1].f_limit}, đáng lẽ ${want}`;
            return ok;
          },
          stateful: true,
        },
        {
          label: "f ghi nhớ không giảm khi đi xuống",
          tip: "s.f = max(g + h, node.f): f của nút con không bao giờ nhỏ hơn f của cha.",
          check: (prev, cur, mem, stepIdx) => {
            const fr = t.steps[stepIdx].rbfs_frames || [];
            const n = fr.length;
            const ok = n < 2 || val(fr[n - 1].f) >= val(fr[n - 2].f);
            mem.bad = ok ? null : `f của #${fr[n - 1].id} = ${fr[n - 1].f} < f của cha #${fr[n - 2].id} = ${fr[n - 2].f}`;
            return ok;
          },
          stateful: true,
        },
      ];
      return out.map((d) => ({ ...d, mem: {}, violation: null, popsSeen: 0, firstPop: null }))
        .map((inv) => {
          for (let i = 1; i < t.steps.length; i += 1) {
            const s = t.steps[i];
            if (s.event_type !== "dequeue" || s.cur_id === null) continue;
            if (inv.firstPop === null) inv.firstPop = i;
            if (inv.violation) continue;
            if (!inv.check(null, s.cur_id, inv.mem, i)) inv.violation = { step: i, text: inv.mem.bad };
          }
          return inv;
        });
    }

    if (algo === "dls" || algo === "ids") {
      const out = [
        {
          label: "limit giảm đúng 1 sau mỗi lời gọi đệ quy",
          tip: "recursive_dls(child, problem, limit - 1): khung con luôn có limit nhỏ hơn khung cha đúng 1.",
          check: (prev, cur, mem, stepIdx) => {
            const lim = t.steps[stepIdx].frame_limits || [];
            const n = lim.length;
            const ok = n < 2 || lim[n - 2] - lim[n - 1] === 1;
            mem.bad = ok ? null : `limit của lời gọi mới là ${lim[n - 1]}, của lời gọi cha là ${lim[n - 2]}`;
            return ok;
          },
          stateful: true,
        },
        {
          label: "tầng của nút + limit còn lại luôn bằng giới hạn gốc",
          tip: "Đi sâu thêm một tầng thì limit giảm một, nên tầng + limit không đổi và không bao giờ vượt giới hạn.",
          check: (prev, cur, mem, stepIdx) => {
            const lim = t.steps[stepIdx].frame_limits || [];
            const root = lim[0];
            const ok = root === undefined || t.nodes[cur].depth + lim[lim.length - 1] === root;
            mem.bad = ok ? null : `nút #${cur} ở tầng ${t.nodes[cur].depth} nhưng limit còn ${lim[lim.length - 1]} (gốc ${root})`;
            return ok;
          },
          stateful: true,
        },
      ];
      return out.map((d) => ({ ...d, mem: {}, violation: null, popsSeen: 0, firstPop: null }))
        .map((inv) => {
          for (let i = 1; i < t.steps.length; i += 1) {
            const s = t.steps[i];
            if (s.event_type !== "dequeue" || s.cur_id === null) continue;
            if (inv.firstPop === null) inv.firstPop = i;
            if (inv.violation) continue;
            if (!inv.check(null, s.cur_id, inv.mem, i)) inv.violation = { step: i, text: inv.mem.bad };
          }
          return inv;
        });
    }

    if (algo === "bfs") {
      defs.push({
        label: "Pop lấy nút ĐẦU hàng đợi",
        tip: "BFS dùng hàng đợi FIFO: nút được lấy ra phải là nút vào sớm nhất.",
        check: (prevFrontier, cur) => prevFrontier[0] === cur,
        bad: (prevFrontier, cur) => `lấy #${cur} nhưng nút ở đầu là #${prevFrontier[0]}`,
      });
      defs.push({
        label: "Độ sâu của nút được pop không giảm",
        tip: "Nhờ lấy theo thứ tự vào, BFS mở rộng hết tầng d rồi mới sang tầng d+1.",
        stateful: true,
        check: (prevFrontier, cur, mem) => {
          const d = t.nodes[cur].depth;
          const ok = mem.last === undefined || d >= mem.last;
          mem.bad = ok ? null : `nút #${cur} ở tầng ${d}, sau khi đã mở rộng nút ở tầng ${mem.last}`;
          mem.last = Math.max(d, mem.last === undefined ? d : mem.last);
          return ok;
        },
      });
    } else if (algo === "dfs" || it) {
      defs.push({
        label: "Pop lấy nút ĐỈNH ngăn xếp",
        tip: "DFS dùng ngăn xếp LIFO: nút được lấy ra phải là nút vừa được push gần nhất.",
        check: (prevFrontier, cur) => prevFrontier[prevFrontier.length - 1] === cur,
        bad: (prevFrontier, cur) => `lấy #${cur} nhưng nút ở đỉnh là #${prevFrontier[prevFrontier.length - 1]}`,
      });
      if (it) {
        defs.push({
          label: "Không nút nào trong frontier sâu hơn limit",
          tip: "Nút ở tầng = limit vẫn được push nhưng bị cắt khi pop; không bao giờ có nút ở tầng > limit.",
          stateful: true,
          check: (prevFrontier, cur, mem, stepIdx) => {
            const limit = t.steps[stepIdx].round_limit;
            const deep = prevFrontier.find((id) => t.nodes[id].depth > limit);
            mem.bad = deep === undefined ? null : `#${deep} ở tầng ${t.nodes[deep].depth} > limit ${limit}`;
            return deep === undefined;
          },
        });
        if (t.config.graph_search) {
          defs.push({
            label: "Mỗi trạng thái chỉ chờ MỘT lần trong frontier",
            tip: "seen chặn push lại trạng thái đang chờ; ngăn xếp LIFO nên cũng không thể có bản thứ hai NGẮN hơn.",
            stateful: true,
            check: (prevFrontier, cur, mem) => {
              const keys = prevFrontier.map((id) => stateKey(t, id));
              const dup = keys.findIndex((k, i) => keys.indexOf(k) !== i);
              mem.bad = dup < 0 ? null : `trạng thái của #${prevFrontier[dup]} xuất hiện hai lần trong frontier`;
              return dup < 0;
            },
          });
          defs.push({
            label: "Trạng thái đã xét xong chỉ được mở lại bằng đường NGẮN hơn",
            tip: "explored[trạng thái] là tầng nhỏ nhất đã xét; một nút cùng trạng thái chỉ được pop nếu nó nông hơn thế.",
            stateful: true,
            check: (prevFrontier, cur, mem, stepIdx) => {
              const key = stateKey(t, cur);
              const holder = t.steps[stepIdx - 1].explored_ids.find((id) => stateKey(t, id) === key);
              const ok = holder === undefined || t.nodes[holder].depth > t.nodes[cur].depth;
              mem.bad = ok ? null : `#${cur} ở tầng ${t.nodes[cur].depth} nhưng #${holder} đã xét xong ở tầng ${t.nodes[holder].depth}`;
              return ok;
            },
          });
        }
      }
    } else if (bf) {
      const key = (id) => t.nodes[id].f;
      const name = algo === "astar" ? "f = g + h" : "h";
      defs.push({
        label: `Pop lấy nút có ${name} NHỎ NHẤT`,
        tip: algo === "astar"
          ? "A* luôn mở rộng nút có f nhỏ nhất; với h chấp nhận được, lời giải đầu tiên tìm được là tối ưu."
          : "Greedy luôn mở rộng nút có h nhỏ nhất (gần đích nhất theo ước lượng), bất kể đã đi tốn bao nhiêu.",
        check: (prevFrontier, cur) => prevFrontier.every((id) => key(id) >= key(cur)),
        bad: (prevFrontier, cur) => {
          const better = prevFrontier.find((id) => key(id) < key(cur));
          return `lấy #${cur} (${name} = ${key(cur)}) nhưng #${better} chỉ có ${name} = ${key(better)}`;
        },
      });
      if (algo === "astar") {
        defs.push({
          label: "f của nút được pop không giảm",
          tip: "Với h nhất quán (consistent), f dọc đường đi không giảm nên các nút được mở rộng theo f tăng dần.",
          stateful: true,
          check: (prevFrontier, cur, mem) => {
            const f = key(cur);
            const ok = mem.last === undefined || f >= mem.last;
            mem.bad = ok ? null : `nút #${cur} có f=${f}, sau khi đã mở rộng nút có f=${mem.last}`;
            mem.last = Math.max(f, mem.last === undefined ? f : mem.last);
            return ok;
          },
        });
      }
    } else if (ucs) {
      defs.push({
        label: "Pop lấy nút có g NHỎ NHẤT",
        tip: "UCS luôn mở rộng nút rẻ nhất trong frontier; đó là lý do lời giải đầu tiên tìm được là tối ưu.",
        check: (prevFrontier, cur) => {
          const g = t.nodes[cur].path_cost;
          return prevFrontier.every((id) => t.nodes[id].path_cost >= g);
        },
        bad: (prevFrontier, cur) => {
          const cheaper = prevFrontier.find((id) => t.nodes[id].path_cost < t.nodes[cur].path_cost);
          return `lấy #${cur} (g=${t.nodes[cur].path_cost}) nhưng #${cheaper} chỉ tốn g=${t.nodes[cheaper].path_cost}`;
        },
      });
      defs.push({
        label: "g của nút được pop không giảm",
        tip: "Chi phí g của các nút được mở rộng tăng dần.",
        stateful: true,
        check: (prevFrontier, cur, mem) => {
          const g = t.nodes[cur].path_cost;
          const ok = mem.last === undefined || g >= mem.last;
          mem.bad = ok ? null : `nút #${cur} có g=${g}, sau khi đã mở rộng nút có g=${mem.last}`;
          mem.last = Math.max(g, mem.last === undefined ? g : mem.last);
          return ok;
        },
      });
    }
    if ((t.config.graph_search || ucs) && !it) {
      defs.push({
        label: "Mỗi trạng thái chỉ được mở rộng một lần",
        tip: "Tập explored giúp không mở rộng lại trạng thái đã xong.",
        stateful: true,
        check: (prevFrontier, cur, mem, stepIdx) => {
          mem.seen = mem.seen || new Map();
          const key = stateKey(t, cur);
          const next = t.steps[stepIdx + 1];
          if (next && (next.event_type === "skip_stale")) return true;
          if (mem.seen.has(key)) {
            mem.bad = `trạng thái của #${cur} đã được mở rộng ở nút #${mem.seen.get(key)}`;
            return false;
          }
          mem.seen.set(key, cur);
          mem.bad = null;
          return true;
        },
      });
    }

    const out = defs.map((d) => ({ ...d, mem: {}, violation: null, popsSeen: 0, firstPop: null }));
    for (let i = 1; i < t.steps.length; i += 1) {
      const s = t.steps[i];
      if (s.event_type !== "dequeue" || s.cur_id === null) continue;
      const prevFrontier = t.steps[i - 1].frontier_ids;
      for (const inv of out) {
        if (inv.firstPop === null) inv.firstPop = i;
        if (inv.violation) continue;
        const ok = inv.check(prevFrontier, s.cur_id, inv.mem, i);
        if (!ok) {
          inv.violation = { step: i, text: inv.stateful ? inv.mem.bad : inv.bad(prevFrontier, s.cur_id) };
        }
      }
    }
    return out;
  }

  function toast(text, kind = "info") {
    const t = trace();
    state.status = { step: t ? host().getStep() : -1, text, kind };
    renderStatus();
  }

  function renderStatus() {
    const box = $("bpStatus");
    if (!box) return;
    const t = trace();
    const s = state.status;
    if (!t || !s || s.step !== host().getStep()) {
      box.classList.add("hidden");
      return;
    }
    box.textContent = s.text;
    box.className = `bp-status bp-${s.kind}`;
  }

  function renderBpPanel() {
    const list = $("bpList");
    if (!list) return;
    const t = trace();
    list.innerHTML = "";
    const addChip = (text, { on = true, onToggle, onRemove, title = "" }) => {
      const chip = document.createElement("div");
      chip.className = "bp-chip" + (on ? "" : " off");
      chip.title = title;
      const cb = document.createElement("input");
      cb.type = "checkbox";
      cb.checked = on;
      cb.setAttribute("aria-label", "Bật/tắt điểm dừng");
      cb.addEventListener("change", () => onToggle(cb.checked));
      const label = document.createElement("span");
      label.textContent = text;
      const rm = document.createElement("button");
      rm.type = "button";
      rm.className = "bp-remove";
      rm.setAttribute("aria-label", "Xóa điểm dừng");
      rm.textContent = "✕";
      rm.addEventListener("click", onRemove);
      chip.append(cb, label, rm);
      list.appendChild(chip);
    };

    for (const tag of state.tags) {
      const ln = t ? lineOfTag(t, tag) : null;
      addChip(ln ? `dòng ${ln.line}: ${ln.code.trim()}` : `dòng "${tag}"`, {
        on: true,
        title: "Dừng mỗi lần chạy tới dòng này",
        onToggle: () => {},
        onRemove: () => { state.tags.delete(tag); changed(); },
      });
    }
    state.conds.forEach((c, idx) => {
      const def = CONDITIONS[c.type];
      addChip(def.noValue ? def.label : `${def.label} ${c.value}${def.unit ? " " + def.unit : ""}`, {
        on: c.on,
        title: def.edge ? "Dừng ở bước điều kiện vừa trở thành đúng" : "Dừng mỗi khi sự kiện xảy ra",
        onToggle: (v) => { c.on = v; changed(); },
        onRemove: () => { state.conds.splice(idx, 1); changed(); },
      });
    });

    const count = state.tags.size + state.conds.filter((c) => c.on).length;
    const badge = $("bpCount");
    if (badge) badge.textContent = String(count);
    if (!state.tags.size && !state.conds.length) {
      const hint = document.createElement("p");
      hint.className = "bp-hint";
      hint.textContent = "Bấm SỐ DÒNG trong mã giả để đặt điểm dừng. Bấm vào CHỮ của dòng để chạy tới dòng đó.";
      list.appendChild(hint);
    }
  }

  function renderMarks() {
    const box = $("bpMarks");
    if (!box) return;
    box.innerHTML = "";
    const t = trace();
    if (!t || t.steps.length < 2) return;
    const last = t.steps.length - 1;
    const seen = new Set();
    for (const i of state.hits.keys()) {
      const slot = Math.round((i / last) * 400);
      if (seen.has(slot)) continue;
      seen.add(slot);
      const m = document.createElement("i");
      m.className = "bp-mark";
      m.style.left = `${(i / last) * 100}%`;
      m.title = `Bước ${i}: dừng vì ${state.hits.get(i)}`;
      box.appendChild(m);
    }
  }

  function renderWatch() {
    const box = $("watchContainer");
    if (!box) return;
    box.innerHTML = "";
    const t = trace();
    if (!t) return;
    const idx = host().getStep();
    const s = t.steps[idx];
    const p = idx > 0 ? t.steps[idx - 1] : null;
    const cur = nodeOf(t, s.cur_id);
    const cand = nodeOf(t, s.candidate_id);
    const items = [
      { k: "frontier", v: s.metrics.frontier_size, pv: p && p.metrics.frontier_size, num: true },
      { k: "explored", v: s.metrics.explored_size, pv: p && p.metrics.explored_size, num: true },
      { k: "cur_node", v: cur ? `#${cur.id} · d=${cur.depth}${cur.path_cost !== cur.depth ? ` · g=${cur.path_cost}` : ""}` : "—",
        pv: p && (nodeOf(t, p.cur_id) ? `#${p.cur_id}` : "—"), key: cur ? `#${cur.id}` : "—" },
      { k: "child", v: cand ? `#${cand.id}` : "—", pv: p && (p.candidate_id !== null ? `#${p.candidate_id}` : "—"), key: cand ? `#${cand.id}` : "—" },
      { k: "đã mở rộng", v: s.metrics.expanded, pv: p && p.metrics.expanded, num: true },
      { k: "đã sinh", v: s.metrics.generated, pv: p && p.metrics.generated, num: true },
    ];
    for (const it of items) {
      const el = document.createElement("div");
      const same = it.pv === null || it.pv === undefined || (it.key !== undefined ? it.key === it.pv : it.v === it.pv);
      el.className = "watch-item" + (same ? "" : " changed");
      const k = document.createElement("span");
      k.className = "watch-k";
      k.textContent = it.k;
      const v = document.createElement("span");
      v.className = "watch-v";
      v.textContent = String(it.v);
      if (!same && it.num) {
        const arrow = document.createElement("i");
        arrow.className = "watch-arrow";
        arrow.textContent = it.v > it.pv ? "▲" : "▼";
        v.appendChild(arrow);
      }
      el.append(k, v);
      box.appendChild(el);
    }
  }

  function renderInvariants() {
    const box = $("invariantRow");
    if (!box) return;
    box.innerHTML = "";
    const t = trace();
    if (!t || !state.invariants.length) return;
    const idx = host().getStep();
    const head = document.createElement("div");
    head.className = "inv-head";
    head.textContent = "Quy luật của thuật toán";
    box.appendChild(head);
    for (const inv of state.invariants) {
      const broken = inv.violation && inv.violation.step <= idx;
      const started = inv.firstPop !== null && inv.firstPop <= idx;
      const row = document.createElement(broken ? "button" : "div");
      row.className = `inv-row ${broken ? "inv-bad" : started ? "inv-ok" : "inv-wait"}`;
      if (broken) {
        row.type = "button";
        row.addEventListener("click", () => host().goTo(inv.violation.step));
      }
      const icon = document.createElement("span");
      icon.className = "inv-icon";
      icon.textContent = broken ? "✗" : started ? "✓" : "·";
      const text = document.createElement("span");
      text.className = "inv-text";
      text.textContent = broken ? `${inv.label} — sai ở bước ${inv.violation.step}: ${inv.violation.text}` : inv.label;
      row.title = broken ? "Bấm để tới bước vi phạm" : inv.tip;
      row.append(icon, text);
      box.appendChild(row);
    }
  }

  function decorateCode() {
    const box = $("codeLinesContainer");
    if (!box) return;
    box.querySelectorAll(".code-line").forEach((row) => {
      row.classList.toggle("has-bp", state.tags.has(row.dataset.tag));
    });
  }

  function toolbarState() {
    const t = trace();
    const idx = t ? host().getStep() : 0;
    const hasAny = state.hits.size > 0;
    const next = $("bpNextBtn");
    const prev = $("bpPrevBtn");
    const over = $("stepOverBtn");
    if (!next) return;
    const blocked = !t || host().predictActive();
    next.disabled = blocked || !hasAny || ![...state.hits.keys()].some((i) => i > idx);
    prev.disabled = blocked || !hasAny || ![...state.hits.keys()].some((i) => i < idx);
    over.disabled = blocked || idx >= t.steps.length - 1;
    next.title = host() && host().predictActive() ? "Tắt chế độ Dự đoán để dùng điểm dừng" : "Chạy tới điểm dừng kế tiếp (F8)";
  }

  function changed() {
    recomputeHits();
    renderBpPanel();
    renderMarks();
    decorateCode();
    toolbarState();
  }

  function runToBreakpoint(dir) {
    const t = trace();
    if (!t) return;
    if (host().predictActive()) {
      toast("Hãy tắt chế độ Dự đoán để dùng điểm dừng.", "warn");
      return;
    }
    const n = t.steps.length;
    for (let i = host().getStep() + dir; i >= 0 && i < n; i += dir) {
      if (state.hits.has(i)) {
        state.status = { step: i, text: `Dừng vì ${state.hits.get(i)}.`, kind: "hit" };
        host().goTo(i);
        return;
      }
    }
    const edge = dir > 0 ? n - 1 : 0;
    state.status = {
      step: edge,
      text: state.hits.size
        ? `Không còn điểm dừng nào ${dir > 0 ? "phía sau" : "phía trước"}.`
        : "Chưa có điểm dừng nào. Hãy đặt điểm dừng trước.",
      kind: "info",
    };
    host().goTo(edge);
  }

  function stepOver() {
    const t = trace();
    if (!t || host().predictActive()) return;
    const boundary = new Set([
      "gen_child", "dequeue", "goal_init", "goal_early", "goal_late", "failure", "limit_reached", "ids_iter", "cutoff_result",
      "hc_move", "hc_local_max", "sa_accept", "sa_accept_worse", "sa_reject", "sa_cooled",
      "beam_round", "beam_select", "ao_or_call", "ao_goal", "ao_and_fail", "ao_and_solved",
      "belief_shrink", "po_propagate",
      "csp_select", "csp_assign", "csp_wipeout", "csp_backtrack",
      "adv_call", "adv_leaf", "adv_prune",
    ]);
    let i = host().getStep() + 1;
    while (i < t.steps.length - 1 && !boundary.has(t.steps[i].event_type)) i += 1;
    host().goTo(Math.min(i, t.steps.length - 1));
  }

  function runToLine(tag) {
    const t = trace();
    if (!t || host().predictActive()) return;
    for (let i = host().getStep() + 1; i < t.steps.length; i += 1) {
      if (t.steps[i].code_tag === tag) {
        const ln = lineOfTag(t, tag);
        state.status = { step: i, text: `Đã chạy tới dòng ${ln ? ln.line : ""}.`, kind: "info" };
        host().goTo(i);
        return;
      }
    }
    const ln = lineOfTag(t, tag);
    toast(`Phía sau không còn lần nào chạy tới dòng ${ln ? ln.line : ""}.`, "info");
  }

  window.SearchDebugger = {
    hasBreakpoint: (tag) => state.tags.has(tag),
    onTrace() {
      state.status = null;
      state.invariants = trace() ? computeInvariants(trace()) : [];
      changed();
    },
    afterRender() {
      renderStatus();
      renderWatch();
      renderInvariants();
      decorateCode();
      toolbarState();
    },
    pausesAt(idx) {
      const t = trace();
      if (!t || host().predictActive()) return null;
      return state.hits.get(idx) || null;
    },
    stopped(idx, why) {
      state.status = { step: idx, text: `Dừng vì ${why}.`, kind: "hit" };
      renderStatus();
    },
  };

  document.addEventListener("DOMContentLoaded", () => {
    const code = $("codeLinesContainer");
    code.addEventListener("click", (e) => {
      const row = e.target.closest(".code-line");
      if (!row || !row.dataset.tag) return;
      if (e.target.closest(".line-num")) {
        const tag = row.dataset.tag;
        if (state.tags.has(tag)) state.tags.delete(tag);
        else state.tags.add(tag);
        changed();
      } else if (!e.target.closest(".line-tools")) {
        runToLine(row.dataset.tag);
      }
    });

    $("bpNextBtn").addEventListener("click", () => runToBreakpoint(1));
    $("bpPrevBtn").addEventListener("click", () => runToBreakpoint(-1));
    $("stepOverBtn").addEventListener("click", stepOver);

    const typeSel = $("bpCondType");
    const valInput = $("bpCondValue");
    const valWrap = $("bpCondValueWrap");
    for (const [id, def] of Object.entries(CONDITIONS)) {
      const opt = document.createElement("option");
      opt.value = id;
      opt.textContent = def.label;
      typeSel.appendChild(opt);
    }
    const syncValue = () => {
      const def = CONDITIONS[typeSel.value];
      valWrap.classList.toggle("hidden", !!def.noValue);
      if (!def.noValue) valInput.value = String(def.def);
    };
    typeSel.addEventListener("change", syncValue);
    syncValue();

    $("bpForm").addEventListener("submit", (e) => {
      e.preventDefault();
      const def = CONDITIONS[typeSel.value];
      const value = def.noValue ? null : Math.max(0, Math.floor(Number(valInput.value) || 0));
      const dup = state.conds.some((c) => c.type === typeSel.value && c.value === value);
      if (!dup) state.conds.push({ type: typeSel.value, value, on: true });
      changed();
    });

    $("bpClearBtn").addEventListener("click", () => {
      state.tags.clear();
      state.conds = [];
      changed();
    });

    window.addEventListener("keydown", (e) => {
      const tag = document.activeElement && document.activeElement.tagName;
      if (tag === "INPUT" || tag === "SELECT" || tag === "TEXTAREA") return;
      if (e.key === "F8") {
        e.preventDefault();
        runToBreakpoint(e.shiftKey ? -1 : 1);
      }
    });

    renderBpPanel();
  });
})();
