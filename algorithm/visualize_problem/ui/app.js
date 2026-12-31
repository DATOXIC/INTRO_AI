(() => {
  "use strict";

  const MOVE_ARROWS = {
    "Lên": "↑",
    "Xuống": "↓",
    "Trái": "←",
    "Phải": "→",
    "Hút bụi": "🧹",
  };

  const EVENT_BADGES = {
    init_root: { text: "TẠO NÚT GỐC", cls: "pill-indigo" },
    check_root: { text: "KIỂM TRA GỐC", cls: "pill-neutral" },
    init: { text: "ENQUEUE NÚT GỐC", cls: "pill-emerald" },
    init_explored: { text: "TẠO TẬP EXPLORED", cls: "pill-sky" },
    init_best: { text: "TẠO best_cost", cls: "pill-sky" },
    dequeue: { text: "POP KHỎI HÀNG ĐỢI", cls: "pill-amber" },
    check_late: { text: "KIỂM TRA ĐÍCH", cls: "pill-neutral" },
    check_stale: { text: "KIỂM TRA NÚT CŨ", cls: "pill-neutral" },
    skip_stale: { text: "NÚT CŨ · BỎ QUA", cls: "pill-rose" },
    explore: { text: "GHI VÀO EXPLORED", cls: "pill-sky" },
    gen_child: { text: "SINH NÚT CON", cls: "pill-indigo" },
    check_pass: { text: "KHÔNG TRÙNG → MỚI", cls: "pill-emerald" },
    skip_explored: { text: "BỎ QUA · ĐÃ CÓ TRONG EXPLORED", cls: "pill-rose" },
    skip_frontier: { text: "BỎ QUA · ĐÃ CÓ TRONG FRONTIER", cls: "pill-rose" },
    dup_frontier: { text: "ĐÃ CÓ TRONG FRONTIER → SO CHI PHÍ", cls: "pill-amber" },
    better: { text: "ĐƯỜNG RẺ HƠN", cls: "pill-emerald" },
    not_better: { text: "KHÔNG RẺ HƠN · BỎ QUA", cls: "pill-rose" },
    replace: { text: "THAY NÚT TRONG FRONTIER", cls: "pill-emerald" },
    update_best: { text: "CẬP NHẬT best_cost", cls: "pill-sky" },
    check_goal: { text: "KIỂM TRA ĐÍCH", cls: "pill-neutral" },
    enqueue: { text: "ENQUEUE VÀO CUỐI HÀNG ĐỢI", cls: "pill-emerald" },
    goal_init: { text: "ĐÃ TỚI ĐÍCH", cls: "pill-emerald" },
    goal_early: { text: "TỚI ĐÍCH", cls: "pill-emerald" },
    goal_late: { text: "TỚI ĐÍCH", cls: "pill-emerald" },
    limit_reached: { text: "CHẠM GIỚI HẠN", cls: "pill-amber" },
    failure: { text: "VÔ NGHIỆM", cls: "pill-rose" },
    program_error: { text: "LỖI CHƯƠNG TRÌNH", cls: "pill-rose" },
    limit_ok: { text: "CÒN ĐƯỢC ĐI SÂU", cls: "pill-emerald" },
    init_cutoff: { text: "cutoff_occurred = False", cls: "pill-sky" },
    cutoff: { text: "CUTOFF · HẾT LƯỢT ĐI SÂU", cls: "pill-orange" },
    skip_cycle: { text: "BỎ QUA · TRÙNG TỔ TIÊN", cls: "pill-rose" },
    got_cutoff: { text: "CON TRẢ VỀ CUTOFF", cls: "pill-orange" },
    got_failure: { text: "CON TRẢ VỀ FAILURE", cls: "pill-neutral" },
    unwind: { text: "TRẢ LỜI GIẢI LÊN TRÊN", cls: "pill-emerald" },
    return_end: { text: "KẾT THÚC LỜI GỌI", cls: "pill-neutral" },
    ids_iter: { text: "IDS · VÒNG LẶP MỚI", cls: "pill-indigo" },
    ids_next: { text: "IDS · TĂNG GIỚI HẠN", cls: "pill-orange" },
    ids_done: { text: "IDS TRẢ VỀ LỜI GIẢI", cls: "pill-emerald" },
    cutoff_result: { text: "DLS TRẢ VỀ CUTOFF", cls: "pill-orange" },
    init_seen: { text: "TẠO seen", cls: "pill-violet" },
    update_seen: { text: "GHI VÀO seen", cls: "pill-violet" },
    skip_seen: { text: "BỎ QUA · ĐÃ CÓ TRONG seen", cls: "pill-rose" },
    leave_seen: { text: "XÓA KHỎI seen", cls: "pill-violet" },
    shorter: { text: "ĐƯỜNG NGẮN HƠN → NHẬN LẠI", cls: "pill-emerald" },
    ids_call: { text: "GỌI DLS_it", cls: "pill-indigo" },
    init_reached: { text: "TẠO reached", cls: "pill-violet" },
    update_reached: { text: "GHI VÀO reached", cls: "pill-violet" },
    skip_reached: { text: "BỎ QUA · ĐÃ CÓ TRONG reached", cls: "pill-rose" },
    cheaper: { text: "ĐƯỜNG RẺ HƠN → GHI ĐÈ reached", cls: "pill-emerald" },
    init_succ: { text: "successors = []", cls: "pill-sky" },
    add_succ: { text: "THÊM VÀO successors", cls: "pill-indigo" },
    set_f: { text: "TÍNH f = max(g + h, node.f)", cls: "pill-violet" },
    pick_best: { text: "CHỌN best (f NHỎ NHẤT)", cls: "pill-amber" },
    get_alt: { text: "TÍNH alternative", cls: "pill-sky" },
    backup: { text: "QUAY LUI · best.f > f_limit", cls: "pill-orange" },
    dead_end: { text: "BẾ TẮC · return failure, ∞", cls: "pill-rose" },
    update_f: { text: "GHI NHỚ best.f", cls: "pill-violet" },
    hc_better: { text: "LÁNG GIỀNG TỐT HƠN", cls: "pill-emerald" },
    hc_set_best: { text: "CẬP NHẬT best_neighbor", cls: "pill-emerald" },
    hc_not_better: { text: "KHÔNG TỐT HƠN best", cls: "pill-rose" },
    hc_improve: { text: "best > current → LEO ĐỒI", cls: "pill-emerald" },
    hc_move: { text: "DI CHUYỂN current", cls: "pill-indigo" },
    hc_local_max: { text: "DỪNG · CỰC TRỊ / PLATEAU", cls: "pill-orange" },
    sa_temp: { text: "TÍNH NHIỆT ĐỘ T", cls: "pill-sky" },
    sa_cooled: { text: "ĐÃ NGUỘI · T ≤ min_temp", cls: "pill-orange" },
    sa_delta: { text: "TÍNH ΔE = next - current", cls: "pill-violet" },
    sa_accept: { text: "ΔE > 0 → NHẬN LUÔN", cls: "pill-emerald" },
    sa_accept_worse: { text: "CHẤP NHẬN BƯỚC XẤU (u < p)", cls: "pill-amber" },
    sa_reject: { text: "TỪ CHỐI BƯỚC XẤU (u ≥ p)", cls: "pill-rose" },
    beam_init: { text: "KHỞI TẠO k TRẠNG THÁI", cls: "pill-indigo" },
    beam_round: { text: "VÒNG SINH LÁNG GIỀNG", cls: "pill-sky" },
    beam_select: { text: "CHỌN TOP k TỐT NHẤT", cls: "pill-emerald" },
    ao_or_call: { text: "GỌI OR_Search", cls: "pill-indigo" },
    ao_goal: { text: "NHÁNH ĐẠT ĐÍCH", cls: "pill-emerald" },
    ao_try_action: { text: "TẠO NÚT AND", cls: "pill-violet" },
    ao_or_solved: { text: "OR GIẢI ĐƯỢC", cls: "pill-emerald" },
    ao_or_fail: { text: "OR THẤT BẠI", cls: "pill-rose" },
    ao_and_call: { text: "GỌI AND_Search", cls: "pill-violet" },
    ao_and_branch: { text: "XÉT NHÁNH KẾT QUẢ", cls: "pill-amber" },
    ao_and_fail: { text: "AND THẤT BẠI", cls: "pill-rose" },
    ao_and_solved: { text: "AND GIẢI ĐỦ NHÁNH", cls: "pill-emerald" },
    belief_shrink: { text: "THU GỌN TẬP NIỀM TIN", cls: "pill-emerald" },
    po_propagate: { text: "LAN TRUYỀN NGƯỢC LỜI GIẢI", cls: "pill-emerald" },
    csp_select: { text: "CHỌN BIẾN CHƯA GÁN", cls: "pill-indigo" },
    csp_conflict: { text: "XUNG ĐỘT MÀU KỀ", cls: "pill-rose" },
    csp_assign: { text: "GÁN MÀU HỢP LỆ", cls: "pill-emerald" },
    csp_prune: { text: "CẮT TỈA MIỀN GIÁ TRỊ", cls: "pill-amber" },
    csp_arc: { text: "AC-3 XÉT CUNG (Xi → Xj)", cls: "pill-violet" },
    csp_wipeout: { text: "RỖNG MIỀN (WIPEOUT)", cls: "pill-rose" },
    csp_undo: { text: "GỠ GIÁ TRỊ VỪA THỬ", cls: "pill-neutral" },
    csp_backtrack: { text: "HẾT GIÁ TRỊ → QUAY LUI", cls: "pill-orange" },
    adv_call: { text: "GỌI ĐỆ QUY TRÒ CHƠI", cls: "pill-indigo" },
    adv_leaf: { text: "CHẤM ĐIỂM NÚT LÁ", cls: "pill-sky" },
    adv_update: { text: "CẬP NHẬT GIÁ TRỊ v", cls: "pill-emerald" },
    adv_prune: { text: "✂ CẮT TỈA ALPHA-BETA", cls: "pill-rose" },
    adv_return: { text: "TRẢ GIÁ TRỊ LÊN CHA", cls: "pill-amber" },
  };

  const IT_BADGES = {
    init: "PUSH NÚT GỐC",
    dequeue: "POP KHỎI NGĂN XẾP",
    enqueue: "PUSH LÊN ĐỈNH NGĂN XẾP",
    cutoff: "CUTOFF · TẦNG = limit",
    return_end: "FRONTIER RỖNG",
  };
  const REC_BADGES = {
    dequeue: "GỌI recursive_dls",
    check_late: "KIỂM TRA ĐÍCH",
    check_pass: "KHÔNG CHU TRÌNH → ĐI TIẾP",
    goal_late: "TỚI ĐÍCH",
  };

  const BF_BADGES = {
    init: "THÊM NÚT GỐC VÀO HÀNG ĐỢI ƯU TIÊN",
    dequeue: "POP NÚT f NHỎ NHẤT",
    enqueue: "CHÈN VÀO HÀNG ĐỢI THEO f",
    check_pass: "TRẠNG THÁI MỚI → reached",
    check_late: "CHƯA PHẢI ĐÍCH → MỞ RỘNG",
  };
  const RBFS_BADGES = {
    dequeue: "GỌI rbfs",
    check_late: "CHƯA PHẢI ĐÍCH → MỞ RỘNG",
    check_pass: "KHÔNG TRÙNG ĐƯỜNG ĐI",
    limit_ok: "best.f ≤ f_limit → ĐI TIẾP",
    goal_late: "TỚI ĐÍCH",
  };

  const DFS_BADGES = {
    init: "PUSH NÚT GỐC",
    dequeue: "POP KHỎI NGĂN XẾP",
    enqueue: "PUSH LÊN ĐỈNH NGĂN XẾP",
  };
  const PQ_BADGES = {
    init: "ENQUEUE NÚT GỐC",
    dequeue: "POP NÚT g NHỎ NHẤT",
    enqueue: "CHÈN VÀO FRONTIER THEO g",
  };
  const LOCAL_BADGES = {
    init_root: "KHỞI TẠO current",
    init_best: "QUÉT LÁNG GIỀNG",
    gen_child: "SINH LÁNG GIỀNG",
    goal_late: "ĐẠT ĐÍCH!",
  };

  const isUcs = (algorithm) => algorithm === "ucs" || algorithm === "ucs_fast";
  const isRec = (algorithm) => algorithm === "dls" || algorithm === "ids";
  const isIt = (algorithm) => algorithm === "dls_it" || algorithm === "ids_it";
  const isLimited = (algorithm) => isRec(algorithm) || isIt(algorithm);
  const isBF = (algorithm) => algorithm === "greedy" || algorithm === "astar";
  const isRbfs = (algorithm) => algorithm === "rbfs";
  const isInf = (algorithm) => isBF(algorithm) || isRbfs(algorithm);
  const isLocal = (algorithm) => algorithm === "hill_climbing" || algorithm === "simulated_annealing" || algorithm === "local_beam";
  const isBeam = (algorithm) => algorithm === "local_beam";
  const isAndOr = (algorithm) => algorithm === "and_or";
  const isSensorless = (algorithm) => algorithm === "sensorless_bfs" || algorithm === "sensorless_dfs";
  const isPo = (algorithm) => algorithm === "po_bfs" || algorithm === "po_dfs";
  const isBelief = (algorithm) => isSensorless(algorithm) || isPo(algorithm);
  const isCsp = (algorithm) => algorithm === "csp_bt" || algorithm === "csp_fc" || algorithm === "csp_ac3" || algorithm === "csp_mac";
  const isAdv = (algorithm) => algorithm === "minimax" || algorithm === "alpha_beta" || algorithm === "expectimax";
  const usesHeuristic = (algorithm) => isInf(algorithm) || isLocal(algorithm);

  function badgeFor(ev, algorithm) {
    const base = EVENT_BADGES[ev] || { text: ev.toUpperCase(), cls: "pill-neutral" };
    if (isLocal(algorithm) && LOCAL_BADGES[ev]) {
      return {
        ...base,
        text: algorithm === "simulated_annealing" && ev === "gen_child"
          ? "CHỌN NGẪU NHIÊN next"
          : algorithm === "local_beam" && ev === "gen_child"
          ? "SINH ỨNG VIÊN BEAM"
          : LOCAL_BADGES[ev],
      };
    }
    if (isRec(algorithm) && REC_BADGES[ev]) return { ...base, text: REC_BADGES[ev] };
    if (isIt(algorithm) && IT_BADGES[ev]) return { ...base, text: IT_BADGES[ev] };
    if (isBF(algorithm) && BF_BADGES[ev]) {
      return { ...base, text: algorithm === "greedy" && ev === "dequeue" ? "POP NÚT h NHỎ NHẤT" : BF_BADGES[ev] };
    }
    if (isRbfs(algorithm) && RBFS_BADGES[ev]) return { ...base, text: RBFS_BADGES[ev] };
    if (algorithm === "dfs" && DFS_BADGES[ev]) return { ...base, text: DFS_BADGES[ev] };
    if (isUcs(algorithm) && PQ_BADGES[ev]) return { ...base, text: PQ_BADGES[ev] };
    return base;
  }

  const PQ_LABELS = {
    kind: "hàng đợi ưu tiên (g nhỏ nhất ra trước)",
    out: "◀ pop g NHỎ NHẤT",
    in: "chèn theo g ▶",
    container: "Hàng đợi ưu tiên",
    next: "g nhỏ nhất",
  };
  const REC_LABELS = {
    kind: "ngăn xếp lời gọi (đệ quy)",
    out: "đáy = lời gọi gốc",
    in: "gọi / trả về ở ĐỈNH ▶",
    container: "Ngăn xếp lời gọi",
    next: "Đang chạy",
    explored: "các lời gọi đã trả về xong",
    frontierTitle: "Ngăn xếp sâu nhất",
  };
  const IT_LABELS = {
    kind: "ngăn xếp LIFO",
    out: "đáy",
    in: "push & pop ở ĐỈNH ▶",
    container: "Ngăn xếp",
    next: "Pop tiếp",
    explored: "đã xét xong: trạng thái → tầng",
    frontierTitle: "Ngăn xếp dài nhất",
  };
  const BF_LABELS = {
    kind: "hàng đợi ưu tiên (f = g + h nhỏ nhất ra trước)",
    out: "◀ pop f NHỎ NHẤT",
    in: "chèn theo f ▶",
    container: "Hàng đợi ưu tiên",
    next: "f nhỏ nhất",
    explored: "đã được mở rộng (chỉ để theo dõi thứ tự, mã giả không có)",
  };
  const RBFS_LABELS = {
    ...REC_LABELS,
    explored: "các nhánh đã quay lui (bị quên, giữ lại f)",
    frontierTitle: "Ngăn xếp sâu nhất",
  };
  const LOCAL_LABELS = {
    kind: "trạng thái hiện tại duy nhất · bộ nhớ O(1)",
    out: "không có hàng đợi",
    in: "chỉ giữ 1 trạng thái current",
    container: "Current",
    next: "current",
    explored: "quỹ đạo các trạng thái current đã đi qua",
    frontierTitle: "Bộ nhớ (O(1))",
  };
  const BEAM_LABELS = {
    kind: "tập k trạng thái tốt nhất song song (beam)",
    out: "VALUE cao nhất",
    in: "giữ top k sau mỗi vòng",
    container: "Beam",
    next: "tốt nhất",
    explored: "các trạng thái đã bị thay khỏi beam",
    frontierTitle: "Kích thước beam",
  };
  const AND_OR_LABELS = {
    kind: "ngăn xếp lời gọi OR / AND",
    out: "đáy = gốc",
    in: "gọi / trả về ở ĐỈNH ▶",
    container: "Ngăn xếp AND-OR",
    next: "Đang xét",
    explored: "các lời gọi OR / AND đã trả về",
    frontierTitle: "Ngăn xếp sâu nhất",
  };
  const SENSORLESS_BFS_LABELS = {
    kind: "hàng đợi FIFO các tập niềm tin (belief)",
    out: "◀ pop ở ĐẦU",
    in: "enqueue belief mới ▶",
    container: "Hàng đợi belief",
    next: "Ra tiếp",
    explored: "các tập niềm tin đã xét",
    frontierTitle: "Hàng đợi belief dài nhất",
  };
  const SENSORLESS_DFS_LABELS = {
    kind: "ngăn xếp LIFO các tập niềm tin (belief)",
    out: "đáy",
    in: "push / pop ở ĐỈNH ▶",
    container: "Ngăn xếp belief",
    next: "Pop tiếp",
    explored: "các tập niềm tin đã xét",
    frontierTitle: "Ngăn xếp belief dài nhất",
  };
  const PO_BFS_LABELS = {
    kind: "hàng đợi BFS các belief (kèm lan truyền ngược)",
    out: "◀ pop ở ĐẦU",
    in: "thêm nhóm cảm biến ▶",
    container: "Hàng đợi belief",
    next: "Ra tiếp",
    explored: "các belief đã mở rộng",
    frontierTitle: "Hàng đợi belief dài nhất",
  };
  const PO_DFS_LABELS = {
    kind: "ngăn xếp lời gọi OR / AND theo cảm biến",
    out: "đáy = gốc",
    in: "gọi / trả về ở ĐỈNH ▶",
    container: "Ngăn xếp PO-DFS",
    next: "Đang xét",
    explored: "các lời gọi OR / AND đã trả về",
    frontierTitle: "Ngăn xếp sâu nhất",
  };
  const CSP_LABELS = {
    kind: "ngăn xếp các phép gán biến (Backtracking)",
    out: "đáy = rỗng",
    in: "gán / quay lui ở ĐỈNH ▶",
    container: "Ngăn xếp gán biến",
    next: "Đang gán",
    explored: "các nhánh gán đã quay lui",
    frontierTitle: "Độ sâu gán tối đa",
  };
  const ADV_LABELS = {
    kind: "ngăn xếp lời gọi đệ quy MAX / MIN / CHANCE",
    out: "đáy = gốc MAX",
    in: "gọi / trả về ở ĐỈNH ▶",
    container: "Ngăn xếp trò chơi",
    next: "Đang xét",
    explored: "các nút trò chơi đã tính xong",
    frontierTitle: "Độ sâu ngăn xếp",
  };
  const ALGO_LABELS = {
    bfs: { name: "BFS", kind: "hàng đợi FIFO", out: "◀ pop ở ĐẦU", in: "enqueue ở CUỐI ▶", container: "Hàng đợi", next: "Ra tiếp" },
    dfs: { name: "DFS", kind: "ngăn xếp LIFO", out: "đáy", in: "push & pop ở ĐỈNH ▶", container: "Ngăn xếp", next: "Pop tiếp" },
    ucs: { name: "UCS", ...PQ_LABELS },
    ucs_fast: { name: "UCS tối ưu", ...PQ_LABELS },
    dls: { name: "DLS", ...REC_LABELS },
    ids: { name: "IDS", ...REC_LABELS },
    dls_it: { name: "DLS lặp", ...IT_LABELS },
    ids_it: { name: "IDS lặp", ...IT_LABELS },
    greedy: {
      name: "Greedy BFS", ...BF_LABELS, kind: "hàng đợi ưu tiên (h nhỏ nhất ra trước)", out: "◀ pop h NHỎ NHẤT",
      in: "chèn theo h ▶", next: "h nhỏ nhất",
    },
    astar: { name: "A*", ...BF_LABELS },
    rbfs: { name: "RBFS", ...RBFS_LABELS },
    hill_climbing: { name: "Hill-Climbing", ...LOCAL_LABELS },
    simulated_annealing: { name: "Simulated Annealing", ...LOCAL_LABELS },
    local_beam: { name: "Local Beam", ...BEAM_LABELS },
    and_or: { name: "AND-OR", ...AND_OR_LABELS },
    sensorless_bfs: { name: "Sensorless BFS", ...SENSORLESS_BFS_LABELS },
    sensorless_dfs: { name: "Sensorless DFS", ...SENSORLESS_DFS_LABELS },
    po_bfs: { name: "PO-BFS", ...PO_BFS_LABELS },
    po_dfs: { name: "PO-DFS", ...PO_DFS_LABELS },
    csp_bt: { name: "CSP Backtracking", ...CSP_LABELS },
    csp_fc: { name: "CSP Forward Checking", ...CSP_LABELS },
    csp_ac3: { name: "CSP AC-3", ...CSP_LABELS },
    csp_mac: { name: "CSP MAC (AC-3)", ...CSP_LABELS },
    minimax: { name: "Minimax", ...ADV_LABELS },
    alpha_beta: { name: "Alpha-Beta", ...ADV_LABELS },
    expectimax: { name: "Expectimax", ...ADV_LABELS },
  };

  const state = {
    presets: [],
    problem: "npuzzle",
    algorithm: "bfs",
    heuristics: {},
    vacStart: { robot: 0, dirt: [true, true] },
    vacuumRooms: [2, 3, 4, 5, 6],
    mapId: "australia",
    gameId: "aima_52",
    compare: { enabled: false, runs: [], sides: [], maxTick: 0, algos: ["bfs", "dfs"] },
    stepMode: "micro",
    size: 3,
    startBoard: [[1, 2, 3], [5, 0, 6], [4, 7, 8]],
    targetBoard: [[1, 2, 3], [4, 5, 6], [7, 8, 0]],
    trace: null,
    currentStep: 0,
    pinnedNodeId: null,
    activeTab: "tree",
    playTimer: null,
    treeTransform: { x: 0, y: 0, scale: 1 },
    treeBounds: { width: 600, height: 400 },
    treeAutoFit: true,
    predict: { enabled: false, pending: null, answered: new Set(), score: { right: 0, total: 0 } },
    editor: {
      activeTarget: "start",
      mode: "slide",
      draftStart: null,
      draftTarget: null,
    },
  };

  window.SearchViz = {
    getTrace: () => state.trace,
    getStep: () => state.currentStep,
    goTo(idx) {
      stopPlayback();
      state.currentStep = idx;
      renderStep();
    },
    predictActive: () => state.predict.enabled,
    isRecursive: () => isLimited(state.algorithm) || isInf(state.algorithm) || isLocal(state.algorithm) || isAndOr(state.algorithm) || isBelief(state.algorithm) || isCsp(state.algorithm) || isAdv(state.algorithm),
    rerun: () => runSearch(false),
    solveOriginal: () => apiJson("/api/solve", { method: "POST", body: JSON.stringify(buildPayload(true)) }),
  };

  const els = {
    caption: document.getElementById("caption"),
    vizRow: document.getElementById("vizRow"),
    graphCard: document.getElementById("graphCard"),
    vacGraphSvg: document.getElementById("vacGraphSvg"),
    predictBtn: document.getElementById("predictBtn"),
    predictScore: document.getElementById("predictScore"),
    predictActions: document.getElementById("predictActions"),
    compareBtn: document.getElementById("compareBtn"),
    cmpSummary: document.getElementById("cmpSummary"),
    cmpInsight: document.getElementById("cmpInsight"),
    cmpDepthChart: document.getElementById("cmpDepthChart"),
    cmpFrontierChart: document.getElementById("cmpFrontierChart"),
    cmpSides: document.getElementById("cmpSides"),
    problemSelector: document.getElementById("problemSelector"),
    algoSelector: document.getElementById("algoSelector"),
    vacRobotSelector: document.getElementById("vacRobotSelector"),
    vacRoomsSelector: document.getElementById("vacRoomsSelector"),
    vacDirtToggles: document.getElementById("vacDirtToggles"),
    costLegend: document.getElementById("costLegend"),
    kpiCost: document.getElementById("kpiCost"),
    ucsOptionNote: document.getElementById("ucsOptionNote"),
    recOptionNote: document.getElementById("recOptionNote"),
    depthLimitBlock: document.getElementById("depthLimitBlock"),
    depthLimitInput: document.getElementById("depthLimitInput"),
    depthLimitHint: document.getElementById("depthLimitHint"),
    beamOptionsBlock: document.getElementById("beamOptionsBlock"),
    beamKInput: document.getElementById("beamKInput"),
    beamSeedInput: document.getElementById("beamSeedInput"),
    beamRandSeedBtn: document.getElementById("beamRandSeedBtn"),
    graphSearchLabel: document.getElementById("graphSearchLabel"),
    graphSearchHint: document.getElementById("graphSearchHint"),
    kpiMaxFrontierLabel: document.getElementById("kpiMaxFrontierLabel"),
    exploredKind: document.getElementById("exploredKind"),
    seenBlock: document.getElementById("seenBlock"),
    seenList: document.getElementById("seenList"),
    seenKind: document.getElementById("seenKind"),
    seenTitle: document.getElementById("seenTitle"),
    rbfsBlock: document.getElementById("rbfsBlock"),
    rbfsInfo: document.getElementById("rbfsInfo"),
    rbfsList: document.getElementById("rbfsList"),
    rbfsCountBadge: document.getElementById("rbfsCountBadge"),
    localBlock: document.getElementById("localBlock"),
    localTitle: document.getElementById("localTitle"),
    localKind: document.getElementById("localKind"),
    localCountBadge: document.getElementById("localCountBadge"),
    localInfo: document.getElementById("localInfo"),
    localList: document.getElementById("localList"),
    localChartWrap: document.getElementById("localChartWrap"),
    localChartSvg: document.getElementById("localChartSvg"),
    localChartLegend: document.getElementById("localChartLegend"),
    localPrimaryLegend: document.getElementById("localPrimaryLegend"),
    localMeanLegend: document.getElementById("localMeanLegend"),
    localTempLegend: document.getElementById("localTempLegend"),
    andOrBlock: document.getElementById("andOrBlock"),
    andOrTitle: document.getElementById("andOrTitle"),
    andOrKind: document.getElementById("andOrKind"),
    andOrCountBadge: document.getElementById("andOrCountBadge"),
    andOrInfo: document.getElementById("andOrInfo"),
    andOrList: document.getElementById("andOrList"),
    andOrPlanBox: document.getElementById("andOrPlanBox"),
    beliefBlock: document.getElementById("beliefBlock"),
    beliefTitle: document.getElementById("beliefTitle"),
    beliefKind: document.getElementById("beliefKind"),
    beliefCountBadge: document.getElementById("beliefCountBadge"),
    beliefInfo: document.getElementById("beliefInfo"),
    beliefPerceptGroups: document.getElementById("beliefPerceptGroups"),
    beliefTransWrap: document.getElementById("beliefTransWrap"),
    beliefPlanBox: document.getElementById("beliefPlanBox"),
    beliefOptionsBlock: document.getElementById("beliefOptionsBlock"),
    beliefModeSelect: document.getElementById("beliefModeSelect"),
    sensorModeWrap: document.getElementById("sensorModeWrap"),
    sensorModeSelect: document.getElementById("sensorModeSelect"),
    cspOptionsBlock: document.getElementById("cspOptionsBlock"),
    cspColorsSelect: document.getElementById("cspColorsSelect"),
    cspVarOrderSelect: document.getElementById("cspVarOrderSelect"),
    cspBlock: document.getElementById("cspBlock"),
    cspTitle: document.getElementById("cspTitle"),
    cspKind: document.getElementById("cspKind"),
    cspCountBadge: document.getElementById("cspCountBadge"),
    cspInfo: document.getElementById("cspInfo"),
    cspMapSvg: document.getElementById("cspMapSvg"),
    cspDomainTableWrap: document.getElementById("cspDomainTableWrap"),
    cspArcQueueWrap: document.getElementById("cspArcQueueWrap"),
    cspArcCount: document.getElementById("cspArcCount"),
    cspArcQueue: document.getElementById("cspArcQueue"),
    advBlock: document.getElementById("advBlock"),
    advTitle: document.getElementById("advTitle"),
    advKind: document.getElementById("advKind"),
    advCountBadge: document.getElementById("advCountBadge"),
    advInfo: document.getElementById("advInfo"),
    advWindowBar: document.getElementById("advWindowBar"),
    legendAndNode: document.getElementById("legendAndNode"),
    saOptionsBlock: document.getElementById("saOptionsBlock"),
    saT0Input: document.getElementById("saT0Input"),
    saAlphaInput: document.getElementById("saAlphaInput"),
    saSeedInput: document.getElementById("saSeedInput"),
    saRandSeedBtn: document.getElementById("saRandSeedBtn"),
    legendRejected: document.getElementById("legendRejected"),
    heuristicBlock: document.getElementById("heuristicBlock"),
    heuristicSelect: document.getElementById("heuristicSelect"),
    heuristicHint: document.getElementById("heuristicHint"),
    infOptionNote: document.getElementById("infOptionNote"),
    seenCountBadge: document.getElementById("seenCountBadge"),
    movesLabel: document.getElementById("movesLabel"),
    legendCutoff: document.getElementById("legendCutoff"),
    depthCard: document.getElementById("depthCard"),
    depthTable: document.getElementById("depthTable"),
    depthSummary: document.getElementById("depthSummary"),
    legendStale: document.getElementById("legendStale"),
    legendCost: document.getElementById("legendCost"),
    cmpAlgoA: document.getElementById("cmpAlgoA"),
    cmpAlgoB: document.getElementById("cmpAlgoB"),
    cmpLegendDepth: document.getElementById("cmpLegendDepth"),
    cmpLegendFrontier: document.getElementById("cmpLegendFrontier"),
    codeTitle: document.getElementById("codeTitle"),
    frontierKind: document.getElementById("frontierKind"),
    axisOut: document.getElementById("axisOut"),
    axisIn: document.getElementById("axisIn"),
    stage: document.getElementById("stage"),
    optionsBtn: document.getElementById("optionsBtn"),
    optionsPanel: document.getElementById("optionsPanel"),
    stepModeSelector: document.getElementById("stepModeSelector"),
    analysisCard: document.getElementById("analysisCard"),
    curLabel: document.getElementById("curLabel"),
    chkExplored: document.getElementById("chkExplored"),
    chkFrontier: document.getElementById("chkFrontier"),
    chkGoal: document.getElementById("chkGoal"),
    checkVerdict: document.getElementById("checkVerdict"),
    movesRow: document.getElementById("movesRow"),
    kpiSkipped: document.getElementById("kpiSkipped"),
    sizeSelector: document.getElementById("sizeSelector"),
    presetSelect: document.getElementById("presetSelect"),
    shuffleSteps: document.getElementById("shuffleSteps"),
    shuffleBtn: document.getElementById("shuffleBtn"),
    editBoardBtn: document.getElementById("editBoardBtn"),
    graphSearchToggle: document.getElementById("graphSearchToggle"),
    earlyGoalToggle: document.getElementById("earlyGoalToggle"),
    maxNodesInput: document.getElementById("maxNodesInput"),
    runBtn: document.getElementById("runBtn"),
    alertBanner: document.getElementById("alertBanner"),

    firstBtn: document.getElementById("firstBtn"),
    prevBtn: document.getElementById("prevBtn"),
    playBtn: document.getElementById("playBtn"),
    nextBtn: document.getElementById("nextBtn"),
    lastBtn: document.getElementById("lastBtn"),
    stepSlider: document.getElementById("stepSlider"),
    stepCounter: document.getElementById("stepCounter"),
    speedSelect: document.getElementById("speedSelect"),

    eventBadge: document.getElementById("eventBadge"),
    eventMessage: document.getElementById("eventMessage"),
    solvabilityChip: document.getElementById("solvabilityChip"),

    curNodeBadge: document.getElementById("curNodeBadge"),
    curBoardContainer: document.getElementById("curBoardContainer"),
    moveArrowBadge: document.getElementById("moveArrowBadge"),
    moveLabel: document.getElementById("moveLabel"),
    candNodeBadge: document.getElementById("candNodeBadge"),
    candBoardContainer: document.getElementById("candBoardContainer"),
    goalBoardContainer: document.getElementById("goalBoardContainer"),

    modeSummaryTag: document.getElementById("modeSummaryTag"),
    codeLinesContainer: document.getElementById("codeLinesContainer"),
    localVarsContainer: document.getElementById("localVarsContainer"),

    frontierCountBadge: document.getElementById("frontierCountBadge"),
    exploredCountBadge: document.getElementById("exploredCountBadge"),
    frontierList: document.getElementById("frontierList"),
    exploredList: document.getElementById("exploredList"),

    pinnedNodeBar: document.getElementById("pinnedNodeBar"),
    pinnedTitle: document.getElementById("pinnedTitle"),
    pinnedBoard: document.getElementById("pinnedBoard"),
    pinnedMeta: document.getElementById("pinnedMeta"),
    pinnedLineage: document.getElementById("pinnedLineage"),
    jumpCreatedBtn: document.getElementById("jumpCreatedBtn"),
    jumpExpandedBtn: document.getElementById("jumpExpandedBtn"),
    closePinnedBtn: document.getElementById("closePinnedBtn"),

    treeViewport: document.getElementById("treeViewport"),
    treeSvg: document.getElementById("treeSvg"),
    treeZoomIn: document.getElementById("treeZoomIn"),
    treeZoomOut: document.getElementById("treeZoomOut"),
    treeZoomFit: document.getElementById("treeZoomFit"),
    showPrunedToggle: document.getElementById("showPrunedToggle"),

    kpiExpanded: document.getElementById("kpiExpanded"),
    kpiGenerated: document.getElementById("kpiGenerated"),
    kpiMaxFrontier: document.getElementById("kpiMaxFrontier"),
    kpiSolutionBranch: document.getElementById("kpiSolutionBranch"),
    memoryChartSvg: document.getElementById("memoryChartSvg"),
    solvFormula: document.getElementById("solvFormula"),
    solvExplanation: document.getElementById("solvExplanation"),
    solutionStripCard: document.getElementById("solutionStripCard"),
    solutionStrip: document.getElementById("solutionStrip"),

    editorModal: document.getElementById("editorModal"),
    closeEditorBtn: document.getElementById("closeEditorBtn"),
    cancelEditorBtn: document.getElementById("cancelEditorBtn"),
    applyEditorBtn: document.getElementById("applyEditorBtn"),
    resetGoalBtn: document.getElementById("resetGoalBtn"),
    editorBoardWrap: document.getElementById("editorBoardWrap"),
    editorStatus: document.getElementById("editorStatus"),
  };

  function cloneBoard(board) {
    return board.map((row) => row.slice());
  }

  function makeGoalBoard(size) {
    const out = [];
    let val = 1;
    for (let r = 0; r < size; r++) {
      const row = [];
      for (let c = 0; c < size; c++) {
        row.push(r === size - 1 && c === size - 1 ? 0 : val++);
      }
      out.push(row);
    }
    return out;
  }

  let backendMode = null;
  let backendProbe = null;
  let worker = null;
  let workerSeq = 0;
  const workerPending = new Map();

  function detectBackend() {
    if (!backendProbe) {
      backendProbe = fetch("api/health", { cache: "no-store" })
        .then((r) => (r.ok ? r.json() : null))
        .then((d) => (d && d.status === "ok" ? "server" : "pyodide"))
        .catch(() => "pyodide")
        .then((mode) => {
          backendMode = mode;
          return mode;
        });
    }
    return backendProbe;
  }

  function getWorker() {
    if (worker) return worker;
    worker = new Worker("pyodide_worker.js");
    worker.onmessage = (event) => {
      const msg = event.data;
      if (msg.progress) {
        showAlert("warn", "Đang chuẩn bị", msg.progress);
        return;
      }
      const pending = workerPending.get(msg.id);
      if (!pending) return;
      workerPending.delete(msg.id);
      if (msg.fatal) {
        pending.reject(new Error(msg.fatal));
        return;
      }
      if (msg.status >= 400) {
        pending.reject(new Error((msg.body && msg.body.error) || `Lỗi ${msg.status}`));
        return;
      }
      pending.resolve(msg.body);
    };
    worker.onerror = (event) => {
      const err = new Error(event.message || "Worker Python gặp lỗi.");
      workerPending.forEach((p) => p.reject(err));
      workerPending.clear();
      worker = null;
    };
    return worker;
  }

  function callPyodide(url, options) {
    const method = (options.method || "GET").toUpperCase();
    const payload = options.body ? JSON.parse(options.body) : {};
    const path = url.startsWith("/") ? url : "/" + url;
    return new Promise((resolve, reject) => {
      const id = ++workerSeq;
      workerPending.set(id, { resolve, reject });
      getWorker().postMessage({ id, method, path, payload });
    });
  }

  async function apiJson(url, options = {}) {
    const mode = backendMode || (await detectBackend());
    if (mode === "pyodide") {
      return callPyodide(url, options);
    }
    const resp = await fetch(url.replace(/^\//, ""), {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    const data = await resp.json();
    if (!resp.ok) {
      throw new Error(data.error || `Lỗi HTTP ${resp.status}`);
    }
    return data;
  }

  function showAlert(kind, title, detail, actionBtn = null) {
    els.alertBanner.className = `alert-banner ${kind ? "alert-" + kind : ""}`;
    els.alertBanner.innerHTML = "";
    const content = document.createElement("div");
    content.className = "alert-content";
    const strong = document.createElement("strong");
    strong.textContent = title;
    const span = document.createElement("span");
    span.textContent = detail;
    content.append(strong, span);
    els.alertBanner.appendChild(content);

    if (actionBtn) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = actionBtn.cls || "btn btn-danger btn-sm";
      btn.textContent = actionBtn.label;
      btn.addEventListener("click", actionBtn.onClick);
      els.alertBanner.appendChild(btn);
    }
    els.alertBanner.classList.remove("hidden");
  }

  function hideAlert() {
    els.alertBanner.classList.add("hidden");
    els.alertBanner.innerHTML = "";
  }

  function stopPlayback() {
    if (state.playTimer !== null) {
      clearInterval(state.playTimer);
      state.playTimer = null;
    }
    els.playBtn.textContent = "▶ Phát";
  }

  function togglePlayback() {
    if (!state.trace || !state.trace.steps.length) return;
    if (state.playTimer !== null) {
      stopPlayback();
      return;
    }
    if (state.currentStep >= state.trace.steps.length - 1) {
      state.currentStep = 0;
      renderStep();
    }
    els.playBtn.textContent = "⏸ Tạm dừng";
    const interval = Number(els.speedSelect.value) || 650;
    state.playTimer = setInterval(() => {
      if (!state.trace || state.currentStep >= state.trace.steps.length - 1) {
        stopPlayback();
        return;
      }
      if (!moveStep(1, state.stepMode === "macro")) {
        stopPlayback();
        return;
      }
      const why = window.SearchDebugger && window.SearchDebugger.pausesAt(state.currentStep);
      if (why) {
        stopPlayback();
        window.SearchDebugger.stopped(state.currentStep, why);
      }
    }, interval);
  }

  function setSize(newSize, selectMatchingPreset = true) {
    state.size = newSize;
    els.sizeSelector.querySelectorAll(".seg-btn").forEach((btn) => {
      btn.classList.toggle("active", Number(btn.dataset.size) === newSize);
    });
    state.targetBoard = makeGoalBoard(newSize);
    if (selectMatchingPreset) {
      const match = state.presets.find((p) => p.problem === "npuzzle" && p.size === newSize);
      if (match) {
        els.presetSelect.value = match.id;
        state.startBoard = cloneBoard(match.start_board);
        state.targetBoard = cloneBoard(match.target_board);
      } else {
        state.startBoard = makeGoalBoard(newSize);
      }
    }
  }

  const ROOM_NAMES = "ABCDEF";
  const roomCols = (n) => (n <= 4 ? n : 3);
  const vacGoalText = (n) => (n > 2 ? "Tất cả các phòng đều sạch" : "Cả hai phòng đều sạch");

  function renderVacuum(container, st, opts = {}) {
    const n = st.dirt.length;
    container.innerHTML = "";
    container.classList.remove("board-popped", "board-new", "board-dup", "board-goal", "puzzle-board-empty", "size-2", "size-3", "size-4");
    container.classList.add("vac-board");
    container.classList.toggle("dense", n >= 4);
    if (opts.boardCls) container.classList.add(opts.boardCls);
    container.style.gridTemplateColumns = `repeat(${roomCols(n)}, auto)`;

    const changed = new Set(opts.changed || []);
    const dup = Boolean(opts.isCollision);
    st.dirt.forEach((dirty, i) => {
      const room = document.createElement("div");
      room.className = "room " + (dirty ? "room-dirty" : "room-clean");
      if (changed.has(`dirt${i}`)) room.classList.add(dup ? "room-changed-dup" : "room-changed");

      const label = document.createElement("span");
      label.className = "room-name";
      label.textContent = n >= 4 ? ROOM_NAMES[i] : `Phòng ${ROOM_NAMES[i]}`;

      const body = document.createElement("span");
      body.className = "room-body";
      if (st.robot === i) {
        const robot = document.createElement("span");
        robot.className = "vac-robot" + (changed.has("robot") ? (dup ? " robot-moved-dup" : " robot-moved") : "");
        robot.textContent = "🤖";
        body.appendChild(robot);
      }
      const dirt = document.createElement("span");
      dirt.className = dirty ? "vac-dirt" : "vac-clean";
      dirt.textContent = dirty ? "🟤🟤" : "✨";
      body.appendChild(dirt);

      room.append(label, body);
      container.appendChild(room);
    });
  }

  function isBeliefState(st) {
    return Boolean(st && typeof st === "object" && !Array.isArray(st) && st.kind === "belief");
  }

  function renderBelief(container, belief, opts = {}) {
    container.innerHTML = "";
    container.classList.remove("puzzle-board-empty", "board-popped", "board-new", "board-dup", "board-goal", "vac-board", "size-2", "size-3", "size-4");
    container.classList.add("belief-board-box");
    container.style.gridTemplateColumns = "";
    if (opts.boardCls) container.classList.add(opts.boardCls);

    const head = document.createElement("div");
    head.className = "belief-board-head";
    const cnt = document.createElement("span");
    cnt.textContent = `|b| = ${belief.count}`;
    head.appendChild(cnt);
    if (belief.percept) {
      const p = document.createElement("span");
      p.className = "mono-pill pill-violet";
      p.textContent = belief.percept;
      head.appendChild(p);
    } else if (belief.goal_count > 0) {
      const g = document.createElement("span");
      g.className = "mono-pill pill-emerald";
      g.textContent = `${belief.goal_count}/${belief.count} đích`;
      head.appendChild(g);
    }
    container.appendChild(head);

    const grid = document.createElement("div");
    grid.className = "belief-grid";
    const MAX_SHOW = 8;
    const states = belief.states || [];
    const flags = belief.goal_flags || [];
    const shown = states.slice(0, MAX_SHOW);
    shown.forEach((s, idx) => {
      if (Array.isArray(s)) {
        const mw = document.createElement("div");
        mw.className = "belief-mini-wrap" + (flags[idx] ? " is-goal" : "");
        mw.appendChild(buildMiniMatrix(s));
        grid.appendChild(mw);
      } else {
        const chip = document.createElement("span");
        chip.className = "belief-vac-chip" + (flags[idx] ? " is-goal" : "");
        const pos = ROOM_NAMES[s.robot] || s.robot;
        const rooms = s.dirt.map((d, i) => `${ROOM_NAMES[i]}:${d ? "🟤" : "✨"}`).join(" ");
        chip.textContent = `${pos} ${rooms}`;
        grid.appendChild(chip);
      }
    });
    if (states.length > MAX_SHOW) {
      const more = document.createElement("span");
      more.className = "belief-more-chip";
      more.textContent = `+${states.length - MAX_SHOW}`;
      grid.appendChild(more);
    }
    container.appendChild(grid);
  }

  function isCspState(st) {
    return Boolean(st && typeof st === "object" && !Array.isArray(st) && st.kind === "csp");
  }

  function renderCspState(container, cspSt, opts = {}) {
    container.innerHTML = "";
    container.classList.remove("puzzle-board-empty", "board-popped", "board-new", "board-dup", "board-goal", "vac-board", "size-2", "size-3", "size-4");
    container.classList.add("belief-board-box");
    container.style.gridTemplateColumns = "";
    if (opts.boardCls) container.classList.add(opts.boardCls);

    const head = document.createElement("div");
    head.className = "belief-board-head";
    head.textContent = `Đã gán: ${cspSt.assigned_count} / ${cspSt.total_vars} vùng`;
    container.appendChild(head);

    const wrap = document.createElement("div");
    wrap.className = "csp-mini-chips";
    const entries = Object.entries(cspSt.assignment || {});
    const pal = cspSt.palette || {};
    if (!entries.length) {
      const empty = document.createElement("span");
      empty.className = "meta-muted";
      empty.textContent = "∅ (chưa gán màu)";
      wrap.appendChild(empty);
    } else {
      for (const [v, color] of entries) {
        const chip = document.createElement("span");
        chip.className = "csp-mini-chip";
        chip.style.background = pal[color] || "#64748b";
        chip.textContent = `${v}=${color}`;
        wrap.appendChild(chip);
      }
    }
    container.appendChild(wrap);
  }

  function isTttState(st) {
    return Boolean(st && typeof st === "object" && !Array.isArray(st) && st.kind === "tictactoe");
  }
  function isGameNodeState(st) {
    return Boolean(st && typeof st === "object" && !Array.isArray(st) && st.kind === "game_node");
  }

  function renderTtt(container, st, opts = {}) {
    container.innerHTML = "";
    container.classList.remove("puzzle-board-empty", "board-popped", "board-new", "board-dup", "board-goal", "vac-board", "belief-board-box", "size-2", "size-3", "size-4");
    container.style.gridTemplateColumns = "";
    if (opts.boardCls) container.classList.add(opts.boardCls);
    const grid = document.createElement("div");
    grid.className = "ttt-board";
    for (const row of (st.board || [])) {
      for (const cell of row) {
        const d = document.createElement("div");
        d.className = "ttt-cell" + (cell === "X" ? " is-x" : cell === "O" ? " is-o" : "");
        d.textContent = cell || "·";
        grid.appendChild(d);
      }
    }
    container.appendChild(grid);
  }

  function renderGameNode(container, st, opts = {}) {
    container.innerHTML = "";
    container.classList.remove("puzzle-board-empty", "board-popped", "board-new", "board-dup", "board-goal", "vac-board", "belief-board-box", "size-2", "size-3", "size-4");
    container.style.gridTemplateColumns = "";
    if (opts.boardCls) container.classList.add(opts.boardCls);
    const card = document.createElement("div");
    card.className = "game-node-card";
    const g = document.createElement("span");
    g.className = "game-node-glyph";
    g.textContent = st.player === "MAX" ? "▲" : st.player === "MIN" ? "▼" : st.player === "CHANCE" ? "●" : "■";
    const nm = document.createElement("span");
    nm.className = "game-node-name";
    nm.textContent = st.label || "—";
    const meta = document.createElement("span");
    meta.className = "game-node-meta";
    meta.textContent = st.value !== undefined && st.value !== null ? `utility = ${st.value}` : st.player;
    card.append(g, nm, meta);
    container.appendChild(card);
  }

  function renderState(container, st, opts = {}) {
    if (isTttState(st)) {
      renderTtt(container, st, opts);
    } else if (isGameNodeState(st)) {
      renderGameNode(container, st, opts);
    } else if (isCspState(st)) {
      renderCspState(container, st, opts);
    } else if (isBeliefState(st)) {
      renderBelief(container, st, opts);
    } else if (st && !Array.isArray(st)) {
      renderVacuum(container, st, opts);
    } else {
      renderBoard(container, st, opts);
    }
  }

  function renderBoard(container, matrix, opts = {}) {
    container.innerHTML = "";
    container.classList.remove("board-popped", "board-new", "board-dup", "board-goal", "vac-board");
    if (opts.boardCls) container.classList.add(opts.boardCls);
    if (!matrix) {
      container.classList.add("puzzle-board-empty");
      container.style.gridTemplateColumns = "";
      container.textContent = opts.emptyText || "—";
      return;
    }
    const size = matrix.length;
    container.classList.remove("puzzle-board-empty", "size-2", "size-3", "size-4");
    container.classList.add(`size-${size}`);
    container.style.gridTemplateColumns = `repeat(${size}, auto)`;

    const target = opts.targetBoard || null;
    const movedTile = opts.movedTile ?? null;
    const isCollision = Boolean(opts.isCollision);

    for (let r = 0; r < size; r++) {
      for (let c = 0; c < size; c++) {
        const val = matrix[r][c];
        const cell = document.createElement("div");
        cell.className = "puzzle-tile";
        if (val === 0) {
          cell.classList.add("tile-blank");
          cell.textContent = "0";
        } else {
          cell.textContent = String(val);
          if (isCollision && val === movedTile) {
            cell.classList.add("tile-collision");
          } else if (val === movedTile) {
            cell.classList.add("tile-moved");
          } else if (target && target[r][c] === val) {
            cell.classList.add("tile-correct");
          }
        }
        container.appendChild(cell);
      }
    }
  }

  function buildMiniMatrix(matrix) {
    const size = matrix.length;
    const wrap = document.createElement("div");
    wrap.className = `mini-board-cell size-${size}`;
    wrap.style.gridTemplateColumns = `repeat(${size}, auto)`;
    for (let r = 0; r < size; r++) {
      for (let c = 0; c < size; c++) {
        const val = matrix[r][c];
        const cell = document.createElement("div");
        cell.className = val === 0 ? "mini-cell blank" : "mini-cell";
        cell.textContent = val === 0 ? "0" : String(val);
        wrap.appendChild(cell);
      }
    }
    return wrap;
  }

  function buildMiniVacuum(st) {
    const n = st.dirt.length;
    const wrap = document.createElement("div");
    wrap.className = "mini-board-cell vac" + (n >= 4 ? " dense" : "");
    wrap.style.gridTemplateColumns = `repeat(${roomCols(n)}, auto)`;
    st.dirt.forEach((dirty, i) => {
      const cell = document.createElement("div");
      cell.className = "mini-cell vac-cell" + (dirty ? " dirty" : "");
      cell.textContent = `${ROOM_NAMES[i]}${st.robot === i ? "🤖" : ""}${dirty && n < 4 ? "🟤" : ""}`;
      wrap.appendChild(cell);
    });
    return wrap;
  }

  function buildMiniBelief(belief) {
    const wrap = document.createElement("div");
    wrap.className = "mini-board-cell vac";
    wrap.style.display = "flex";
    wrap.style.flexDirection = "column";
    wrap.style.alignItems = "center";
    wrap.style.gap = "2px";
    wrap.style.padding = "4px 6px";
    const big = document.createElement("span");
    big.style.fontWeight = "800";
    big.style.fontSize = "12px";
    big.style.fontFamily = "var(--font-mono)";
    big.textContent = `|b|=${belief.count}`;
    wrap.appendChild(big);
    if (belief.percept) {
      const sub = document.createElement("span");
      sub.style.fontSize = "9px";
      sub.style.color = "#6d28d9";
      sub.textContent = belief.percept;
      wrap.appendChild(sub);
    } else if (belief.goal_count > 0) {
      const sub = document.createElement("span");
      sub.style.fontSize = "9px";
      sub.style.color = "var(--emerald)";
      sub.textContent = `${belief.goal_count} đích`;
      wrap.appendChild(sub);
    }
    return wrap;
  }

  function buildMiniCsp(cspSt) {
    const wrap = document.createElement("div");
    wrap.className = "mini-board-cell vac";
    wrap.style.display = "flex";
    wrap.style.flexDirection = "column";
    wrap.style.alignItems = "center";
    wrap.style.gap = "2px";
    wrap.style.padding = "4px 6px";
    const big = document.createElement("span");
    big.style.fontWeight = "800";
    big.style.fontSize = "11px";
    big.style.fontFamily = "var(--font-mono)";
    big.textContent = `${cspSt.assigned_count}/${cspSt.total_vars}`;
    wrap.appendChild(big);
    const dots = document.createElement("div");
    dots.style.display = "flex";
    dots.style.gap = "2px";
    const pal = cspSt.palette || {};
    Object.values(cspSt.assignment || {}).forEach((c) => {
      const d = document.createElement("span");
      d.style.width = "7px";
      d.style.height = "7px";
      d.style.borderRadius = "999px";
      d.style.background = pal[c] || "#64748b";
      dots.appendChild(d);
    });
    if (dots.childElementCount) wrap.appendChild(dots);
    return wrap;
  }

  function buildMiniTtt(st) {
    const grid = document.createElement("div");
    grid.className = "ttt-mini";
    for (const row of (st.board || [])) {
      for (const cell of row) {
        const d = document.createElement("div");
        d.className = "ttt-mini-cell" + (cell === "X" ? " is-x" : cell === "O" ? " is-o" : "");
        d.textContent = cell || "";
        grid.appendChild(d);
      }
    }
    return grid;
  }

  function buildMiniGameNode(st) {
    const box = document.createElement("div");
    box.className = "mini-board-cell vac";
    box.style.padding = "4px 6px";
    box.style.fontFamily = "var(--font-mono)";
    box.style.fontWeight = "800";
    box.style.fontSize = "11px";
    const sym = st.player === "MAX" ? "▲" : st.player === "MIN" ? "▼" : st.player === "CHANCE" ? "●" : "■";
    box.textContent = `${sym} ${st.label}${st.value !== undefined && st.value !== null ? ` (${st.value})` : ""}`;
    return box;
  }

  function buildMiniBoard(st) {
    if (isTttState(st)) return buildMiniTtt(st);
    if (isGameNodeState(st)) return buildMiniGameNode(st);
    if (isCspState(st)) return buildMiniCsp(st);
    if (isBeliefState(st)) return buildMiniBelief(st);
    return Array.isArray(st) ? buildMiniMatrix(st) : buildMiniVacuum(st);
  }

  function renderGoal(trace) {
    const box = els.goalBoardContainer;
    if (trace.problem === "vacuum" || trace.problem === "map_coloring" || trace.problem === "adversarial") {
      box.className = "goal-text";
      box.style.gridTemplateColumns = "";
      box.textContent = trace.goal_description || "";
    } else {
      box.className = "puzzle-board puzzle-board-mini";
      renderBoard(box, trace.target_board);
    }
  }

  function buildLineTools(item) {
    if (item.locked && !item.can_up && !item.can_down) return null;
    const box = document.createElement("span");
    box.className = "line-tools";
    const add = (action, text, title) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = `line-tool tool-${action}`;
      b.dataset.action = action;
      b.textContent = text;
      b.title = title;
      b.setAttribute("aria-label", title);
      box.appendChild(b);
    };
    if (!item.locked) {
      add("toggle", item.disabled ? "↺" : "⊘", item.disabled ? "Bật lại dòng này" : "Tắt dòng này rồi chạy lại");
    }
    if (item.unit && item.can_up) add("up", "▲", "Đưa dòng này lên trước dòng kế bên rồi chạy lại");
    if (item.unit && item.can_down) add("down", "▼", "Đưa dòng này xuống sau dòng kế bên rồi chạy lại");
    return box.childElementCount ? box : null;
  }

  function renderCodePanel(sourceLines, activeLine, eventType, localVars, message = "") {
    els.codeLinesContainer.innerHTML = "";
    const activeCls =
      ["skip_explored", "skip_frontier", "skip_seen", "not_better", "skip_stale", "skip_cycle", "failure", "program_error", "hc_not_better", "sa_reject"].includes(eventType)
        ? "active-rose"
        : ["cutoff", "got_cutoff", "ids_next", "cutoff_result", "hc_local_max", "sa_cooled", "sa_accept_worse"].includes(eventType)
        ? "active-amber"
        : ["goal_early", "goal_late", "goal_init", "unwind", "ids_done", "shorter", "hc_better", "hc_set_best", "hc_improve", "hc_move", "sa_accept"].includes(eventType)
        ? "active-emerald"
        : "active";

    const dbg = window.SearchDebugger;
    for (const item of sourceLines) {
      const row = document.createElement("div");
      row.className =
        "code-line" +
        (item.line === activeLine ? ` ${activeCls}` : "") +
        (dbg && dbg.hasBreakpoint(item.tag) ? " has-bp" : "") +
        (item.disabled ? " is-disabled" : "");
      row.dataset.tag = item.tag;
      if (item.block !== undefined && item.block !== null) row.dataset.block = item.block;
      const num = document.createElement("span");
      num.className = "line-num";
      num.textContent = String(item.line);
      num.title = "Bấm để đặt / bỏ điểm dừng";
      const code = document.createElement("span");
      code.className = "line-code";
      code.title = "Bấm để chạy tới dòng này";
      code.textContent = item.code;
      row.append(num, code);
      const tools = buildLineTools(item);
      if (tools) row.appendChild(tools);
      els.codeLinesContainer.appendChild(row);
      if (message && item.line === activeLine) {
        const note = document.createElement("div");
        note.className = `line-note note-${activeCls.replace("active", "").replace("-", "") || "info"}`;
        note.textContent = message;
        els.codeLinesContainer.appendChild(note);
      }
    }

    els.localVarsContainer.innerHTML = "";
    const entries = Object.entries(localVars || {});
    if (!entries.length) {
      const empty = document.createElement("span");
      empty.className = "meta-muted";
      empty.textContent = "—";
      els.localVarsContainer.appendChild(empty);
      return;
    }
    for (const [k, v] of entries) {
      const chip = document.createElement("span");
      chip.className = "var-chip";
      chip.textContent = `${k} = ${v}`;
      els.localVarsContainer.appendChild(chip);
    }
  }

  function createNodeCard(node, { cls = "", tag = null, clickable = true, cost = false, label = null } = {}) {
    const card = document.createElement("div");
    card.className = "node-card" + (cls ? ` ${cls}` : "");
    card.title =
      node.parent_id === null
        ? `Nút gốc #${node.id}`
        : `Nút #${node.id} · tầng ${node.depth} · g = ${node.path_cost} · ${node.action} từ #${node.parent_id}`;

    const top = document.createElement("div");
    top.className = "node-card-top";
    const idSpan = document.createElement("span");
    idSpan.textContent = `#${node.id}`;
    const depthSpan = document.createElement("span");
    depthSpan.textContent = label !== null ? label : cost ? `g${node.path_cost}` : `d${node.depth}`;
    top.append(idSpan, depthSpan);
    card.append(top, buildMiniBoard(node.state));

    if (tag) {
      const foot = document.createElement("div");
      foot.className = "node-card-foot";
      const pill = document.createElement("span");
      pill.className = `node-tag-pill ${tag.cls}`;
      pill.textContent = tag.text;
      foot.appendChild(pill);
      card.appendChild(foot);
    }

    if (clickable) {
      card.tabIndex = 0;
      card.setAttribute("role", "button");
      card.setAttribute("aria-label", `Nút #${node.id}, tầng ${node.depth}`);
      card.addEventListener("click", () => selectPinnedNode(node.id));
      card.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          selectPinnedNode(node.id);
        }
      });
    }
    return card;
  }

  function makePlaceholder(text) {
    const p = document.createElement("div");
    p.className = "empty-placeholder";
    p.textContent = text;
    return p;
  }

  function revealInside(container, el) {
    if (!el) return;
    const c = container.getBoundingClientRect();
    const r = el.getBoundingClientRect();
    if (r.bottom > c.bottom) container.scrollTop += r.bottom - c.bottom + 8;
    else if (r.top < c.top) container.scrollTop -= c.top - r.top + 8;
    if (r.right > c.right) container.scrollLeft += r.right - c.right + 8;
    else if (r.left < c.left) container.scrollLeft -= c.left - r.left + 8;
  }

  // f đang được ghi nhớ của một nút RBFS tại bước này (khung của chính nó, hoặc ô successors của khung cha).
  function rbfsF(step, id, node) {
    const frames = (step && step.rbfs_frames) || [];
    for (let k = frames.length - 1; k >= 0; k--) {
      const fr = frames[k];
      if (fr.id === id) return fr.f;
      const sc = fr.succ.find((x) => x.id === id);
      if (sc && sc.f !== null) return sc.f;
    }
    return node.f;
  }

  // Nhãn g / h / f / VALUE ngắn gọn ở góc thẻ nút cho Greedy, A*, RBFS và Local Search.
  function infoLabel(node, algorithm, step = null) {
    if (isLocal(algorithm)) {
      const val = node.value !== undefined && node.value !== null ? node.value : -node.h;
      return `v=${val}`;
    }
    if (algorithm === "greedy") return `h=${node.h}`;
    if (algorithm === "astar") return `${node.path_cost}+${node.h}=${node.f}`;
    return `f=${step ? rbfsF(step, node.id, node) : node.f}`;
  }

  const QUEUE_HEAD = 4;
  const QUEUE_TAIL = 4;
  const EXPLORED_TAIL = 6;

  function renderCardStrip(box, ids, nodes, { head, tail, optsFor, prepend = null, append = null, emptyText, cost = false, labelFor = null }) {
    box.innerHTML = "";
    if (prepend) box.appendChild(prepend);
    if (!ids.length) {
      box.appendChild(makePlaceholder(emptyText));
      if (append) box.appendChild(append);
      return;
    }
    const n = ids.length;
    const visible = new Set();
    for (let i = 0; i < Math.min(head, n); i++) visible.add(i);
    for (let i = Math.max(0, n - tail); i < n; i++) visible.add(i);
    ids.forEach((id, i) => {
      if (optsFor(id, i).highlight) visible.add(i);
    });

    let prev = -1;
    let focusEl = null;
    for (const i of [...visible].sort((a, b) => a - b)) {
      if (i > prev + 1) {
        const gap = document.createElement("div");
        gap.className = "queue-gap";
        gap.textContent = `⋯ ${i - prev - 1} nút ⋯`;
        box.appendChild(gap);
      }
      const opts = optsFor(ids[i], i);
      const card = createNodeCard(nodes[ids[i]], { ...opts, cost, ...(labelFor ? { label: labelFor(i) } : {}) });
      box.appendChild(card);
      if (opts.highlight) focusEl = card;
      prev = i;
    }
    if (append) box.appendChild(append);
    revealInside(box, append || focusEl);
  }

  function renderFrontierStrip(step, nodes, algorithm) {
    const labels = ALGO_LABELS[algorithm] || ALGO_LABELS.bfs;
    const local = isLocal(algorithm);
    const beam = isBeam(algorithm);
    const andOr = isAndOr(algorithm);
    const rbfs = isRbfs(algorithm);
    const bf = isBF(algorithm);
    const rec = isRec(algorithm) || rbfs;
    const dfs = algorithm === "dfs" || rec || isIt(algorithm);
    const cost = isUcs(algorithm);
    const ev = step.event_type;
    if (andOr) {
      const ids = step.frontier_ids;
      renderCardStrip(els.frontierList, ids, nodes, {
        head: 4,
        tail: 6,
        emptyText: "Ngăn xếp lời gọi AND-OR đang rỗng.",
        labelFor: (i) => {
          const n = nodes[ids[i]];
          return n.node_kind === "and" ? `AND '${n.action}'` : `OR #${n.id}`;
        },
        optsFor: (id, i) => {
          const n = nodes[id];
          if (i === ids.length - 1) {
            return {
              cls: n.node_kind === "and" ? "card-front" : "card-new",
              tag: { text: n.node_kind === "and" ? "AND" : "OR", cls: n.node_kind === "and" ? "pill-violet" : "pill-indigo" },
              highlight: true,
            };
          }
          return n.node_kind === "and" ? { tag: { text: "AND", cls: "pill-violet" } } : {};
        },
      });
      return;
    }
    if (beam) {
      const ids = step.frontier_ids;
      renderCardStrip(els.frontierList, ids, nodes, {
        head: 6,
        tail: 4,
        emptyText: "Beam đang rỗng.",
        labelFor: (i) => infoLabel(nodes[ids[i]], algorithm),
        optsFor: (id, i) => {
          if (ev === "goal_late" && id === step.cur_id) return { cls: "card-new", tag: { text: "ĐÍCH!", cls: "pill-emerald" }, highlight: true };
          if (ev === "beam_select") return { cls: "card-new", tag: { text: `#${i + 1} GIỮ`, cls: "pill-emerald" }, highlight: i === 0 };
          if (ev === "beam_init") return { cls: "card-front", tag: { text: `k=${i + 1}`, cls: "pill-indigo" } };
          if (i === 0) return { cls: "card-front", tag: { text: "TỐT NHẤT", cls: "pill-amber" } };
          return { tag: { text: `hạng ${i + 1}`, cls: "pill-sky" } };
        },
      });
      return;
    }
    if (local) {
      const ids = step.frontier_ids;
      renderCardStrip(els.frontierList, ids, nodes, {
        head: 1,
        tail: 1,
        emptyText: "Chưa khởi tạo trạng thái current.",
        labelFor: (i) => infoLabel(nodes[ids[i]], algorithm),
        optsFor: () => {
          if (ev === "goal_late") return { cls: "card-new", tag: { text: "ĐÍCH!", cls: "pill-emerald" }, highlight: true };
          if (ev === "hc_local_max" || ev === "sa_cooled") return { cls: "card-collision", tag: { text: "DỪNG", cls: "pill-orange" }, highlight: true };
          if (ev === "hc_move" || ev === "sa_accept") return { cls: "card-new", tag: { text: "VỪA LEO LÊN", cls: "pill-emerald" }, highlight: true };
          if (ev === "sa_accept_worse") return { cls: "card-front", tag: { text: "CHẤP NHẬN XẤU", cls: "pill-amber" }, highlight: true };
          return { cls: "card-front", tag: { text: "current", cls: "pill-indigo" } };
        },
      });
      return;
    }
    const popId = ev === "dequeue" && !rec ? step.cur_id : null;
    const staleId = ev === "skip_stale" ? step.cur_id : null;
    const newId = rec
      ? ev === "dequeue" ? step.cur_id : null
      : ev === "enqueue" || ev === "init" || ev === "replace" ? step.candidate_id : null;
    const topId = rec && ["cutoff", "return_end", "backup", "dead_end"].includes(ev) ? step.cur_id : null;
    const REC_GHOSTS = {
      got_cutoff: { cls: "card-popped", tag: { text: "TRẢ VỀ cutoff ↑", cls: "pill-orange" } },
      got_failure: { cls: "card-popped", tag: { text: "TRẢ VỀ failure ↑", cls: "pill-neutral" } },
      unwind: { cls: "card-popped", tag: { text: "TRẢ VỀ lời giải ↑", cls: "pill-emerald" } },
      update_f: { cls: "card-popped", tag: { text: "QUAY LUI ↑ (f được ghi nhớ)", cls: "pill-orange" } },
    };
    const dupId = ["skip_frontier", "skip_seen", "skip_reached"].includes(ev) ? step.collision_id : null;
    const rivalId = ["dup_frontier", "better", "not_better", "cheaper"].includes(ev) ? step.collision_id : null;
    const ids = step.frontier_ids;
    const nextIdx = dfs ? ids.length - 1 : 0;
    const labelOf = (id) => (bf ? infoLabel(nodes[id], algorithm) : rbfs ? infoLabel(nodes[id], algorithm, step) : null);

    const ghostSpec =
      rec && REC_GHOSTS[ev] && step.candidate_id !== null
        ? { id: step.candidate_id, ...REC_GHOSTS[ev] }
        : popId !== null
        ? { id: popId, cls: "card-popped", tag: { text: "POP ↓", cls: "pill-amber" } }
        : staleId !== null
        ? { id: staleId, cls: "card-collision", tag: { text: "NÚT CŨ ✕", cls: "pill-rose" } }
        : null;
    const ghost = ghostSpec
      ? createNodeCard(nodes[ghostSpec.id], {
          cls: ghostSpec.cls, tag: ghostSpec.tag, clickable: false, cost, label: labelOf(ghostSpec.id),
        })
      : null;

    renderCardStrip(els.frontierList, ids, nodes, {
      head: QUEUE_HEAD,
      tail: QUEUE_TAIL,
      cost,
      prepend: dfs ? null : ghost,
      append: dfs ? ghost : null,
      emptyText: `${labels.container} ${ghost ? "vừa cạn." : "đang rỗng."}`,
      labelFor: rbfs
        ? (i) => (step.rbfs_frames && step.rbfs_frames[i] ? `f=${step.rbfs_frames[i].f}` : null)
        : bf
        ? (i) => infoLabel(nodes[ids[i]], algorithm)
        : isRec(algorithm) && step.frame_limits
        ? (i) => `l=${step.frame_limits[i]}`
        : null,
      optsFor: (id, i) => {
        if (rec) {
          if (id === newId) return { cls: "card-new", tag: { text: "VỪA GỌI", cls: "pill-emerald" }, highlight: true };
          if (id === topId) {
            const tag =
              ev === "cutoff" ? { text: "CUTOFF", cls: "pill-orange" }
              : ev === "backup" ? { text: "QUAY LUI", cls: "pill-orange" }
              : ev === "dead_end" ? { text: "BẾ TẮC", cls: "pill-rose" }
              : { text: "SẮP TRẢ VỀ", cls: "pill-neutral" };
            return { cls: "card-front", tag, highlight: true };
          }
          return i === ids.length - 1 && !ghost ? { cls: "card-front", tag: { text: labels.next, cls: "pill-amber" } } : {};
        }
        const q = activePredictQuestion();
        if (q && q.type === "pop") {
          if (!q.answered) return { cls: "predict-choice" };
          if (id === q.answerId) return { cls: "predict-right", tag: { text: "ĐÁP ÁN", cls: "pill-emerald" }, highlight: true };
          if (id === q.choice) return { cls: "predict-wrong", tag: { text: "BẠN CHỌN", cls: "pill-rose" }, highlight: true };
          return {};
        }
        if (id === dupId) return { cls: "card-collision", tag: { text: "TRÙNG!", cls: "pill-rose" }, highlight: true };
        if (id === rivalId) {
          if (ev === "better") return { cls: "card-collision", tag: { text: "g CAO HƠN → BỊ THAY", cls: "pill-rose" }, highlight: true };
          if (ev === "cheaper") return { cls: "card-collision", tag: { text: "g CAO HƠN → SẼ THÀNH NÚT CŨ", cls: "pill-rose" }, highlight: true };
          if (ev === "not_better") return { cls: "card-front", tag: { text: "GIỮ NÚT NÀY", cls: "pill-emerald" }, highlight: true };
          return { cls: "card-front", tag: { text: "CÙNG TRẠNG THÁI", cls: "pill-amber" }, highlight: true };
        }
        if (id === newId) {
          const text = ev === "replace" ? `THAY #${step.collision_id}` : "MỚI";
          return { cls: "card-new", tag: { text, cls: "pill-emerald" }, highlight: true };
        }
        const node = nodes[id];
        if (node.superseded_step !== null && node.superseded_step !== undefined && node.superseded_step <= step.index) {
          return { cls: "card-stale", tag: { text: "CŨ", cls: "pill-neutral" } };
        }
        if (i === nextIdx && popId === null && staleId === null) return { cls: "card-front", tag: { text: labels.next, cls: "pill-amber" } };
        return {};
      },
    });
  }

  function renderExploredStrip(step, nodes, cfg, algorithm) {
    const ev = step.event_type;
    const local = isLocal(algorithm);
    const beam = isBeam(algorithm);
    const andOr = isAndOr(algorithm);
    const rbfs = isRbfs(algorithm);
    const bf = isBF(algorithm);
    const stack = isRec(algorithm) || rbfs || andOr;
    const newId = ev === "explore" || (bf && ev === "check_late") ? step.cur_id : null;
    const dupId = ev === "skip_explored" ? step.collision_id : null;
    const ids = step.explored_ids;
    renderCardStrip(els.exploredList, ids, nodes, {
      head: 0,
      tail: EXPLORED_TAIL,
      cost: isUcs(algorithm),
      labelFor: bf || rbfs || local ? (i) => infoLabel(nodes[ids[i]], algorithm, rbfs ? step : null) : null,
      emptyText: beam
        ? "Chưa vòng nào loại trạng thái."
        : local
        ? "Chưa di chuyển khỏi trạng thái xuất phát."
        : andOr
        ? "Chưa có nút OR/AND nào hoàn tất."
        : rbfs
        ? "Chưa nhánh nào phải quay lui."
        : isRec(algorithm)
        ? "Chưa có lời gọi nào trả về."
        : bf
        ? "Chưa nút nào được mở rộng."
        : cfg.graph_search ? "Chưa có trạng thái nào được mở rộng xong." : "Tree Search: không có tập explored!",
      optsFor: (id, i) => {
        if (beam) {
          return ev === "beam_select" ? { cls: "card-stale" } : {};
        }
        if (local) {
          if (i === ids.length - 1 && ["hc_move", "sa_accept", "sa_accept_worse"].includes(ev)) {
            return { cls: "card-new", tag: { text: "VỪA RỜI", cls: "pill-sky" }, highlight: true };
          }
          return {};
        }
        if (andOr) {
          if (id === step.cur_id && ["ao_or_solved", "ao_or_fail", "ao_and_solved", "ao_and_fail"].includes(ev)) {
            const ok = ev.endsWith("solved");
            return { cls: ok ? "card-new" : "card-stale", tag: { text: ok ? "SOLVED" : "FAIL", cls: ok ? "pill-emerald" : "pill-rose" }, highlight: true };
          }
          return {};
        }
        if (stack) {
          return id === step.candidate_id && ["got_cutoff", "got_failure", "unwind", "update_f"].includes(ev)
            ? { cls: "card-new", tag: { text: "VỪA XONG", cls: "pill-emerald" }, highlight: true }
            : {};
        }
        if (id === dupId) return { cls: "card-collision", tag: { text: "TRÙNG!", cls: "pill-rose" }, highlight: true };
        if (id === newId) return { cls: "card-new", tag: { text: "MỚI", cls: "pill-emerald" }, highlight: true };
        if (ev === "shorter" && id === step.collision_id) {
          return { cls: "card-front", tag: { text: "TẦNG CAO HƠN → MỞ LẠI", cls: "pill-amber" }, highlight: true };
        }
        return {};
      },
    });
  }

  function renderSeenStrip(step, nodes, cfg, algorithm) {
    const bf = isBF(algorithm);
    const show = (isIt(algorithm) || bf) && cfg.graph_search;
    els.seenBlock.classList.toggle("hidden", !show);
    if (!show) return;
    const ev = step.event_type;
    const ids = step.seen_ids || [];
    els.seenCountBadge.textContent = String(ids.length);
    renderCardStrip(els.seenList, ids, nodes, {
      head: 4,
      tail: 6,
      labelFor: algorithm === "astar" ? (i) => `g=${nodes[ids[i]].path_cost}` : algorithm === "greedy" ? (i) => `h=${nodes[ids[i]].h}` : null,
      emptyText: ev === "leave_seen" ? "seen vừa cạn." : bf ? "reached chưa được tạo." : "seen chưa được tạo.",
      optsFor: (id) => {
        if ((ev === "update_seen" || ev === "update_reached") && id === step.candidate_id) {
          return { cls: "card-new", tag: { text: "MỚI", cls: "pill-emerald" }, highlight: true };
        }
        if (ev === "skip_seen" && id === step.collision_id) {
          return { cls: "card-collision", tag: { text: "ĐANG CHỜ ≤ TẦNG", cls: "pill-rose" }, highlight: true };
        }
        if (ev === "skip_reached" && id === step.collision_id) {
          return {
            cls: "card-collision",
            tag: { text: algorithm === "astar" ? "ĐÃ CÓ, g ≤ MỚI" : "ĐÃ CÓ TRONG reached", cls: "pill-rose" },
            highlight: true,
          };
        }
        if (ev === "cheaper" && id === step.collision_id) {
          return { cls: "card-front", tag: { text: "g CAO HƠN → BỊ GHI ĐÈ", cls: "pill-amber" }, highlight: true };
        }
        return {};
      },
    });
  }

  function renderRbfsPanel(step, nodes, algorithm) {
    const show = isRbfs(algorithm);
    els.rbfsBlock.classList.toggle("hidden", !show);
    if (!show) return;
    const frames = step.rbfs_frames || [];
    const top = frames[frames.length - 1];
    els.rbfsCountBadge.textContent = String(frames.length);
    els.rbfsInfo.innerHTML = "";
    if (!top) {
      els.rbfsList.innerHTML = "";
      els.rbfsList.appendChild(makePlaceholder("Chưa có khung nào (ngăn xếp lời gọi đang rỗng)."));
      return;
    }
    const chip = (text, cls = "var-chip") => {
      const el = document.createElement("span");
      el.className = cls;
      el.textContent = text;
      els.rbfsInfo.appendChild(el);
    };
    chip(`node = #${top.id}`);
    chip(`node.f = ${top.f}`);
    chip(`f_limit = ${top.f_limit}`);
    if (top.best !== null && top.best !== undefined) chip(`best = #${top.best}`);
    if (top.alt !== null && top.alt !== undefined) chip(`alternative = ${top.alt}`);
    const tail = frames.slice(-5);
    const trail = (frames.length > tail.length ? "… → " : "") + tail.map((fr) => `#${fr.id}[f=${fr.f}, giới hạn ${fr.f_limit}]`).join(" → ");
    chip(`Đường đi: ${trail}`, "meta-muted");

    const ev = step.event_type;
    const ids = top.succ.map((sc) => sc.id);
    const fOf = new Map(top.succ.map((sc) => [sc.id, sc.f]));
    renderCardStrip(els.rbfsList, ids, nodes, {
      head: 6,
      tail: 2,
      labelFor: (i) => `f=${fOf.get(ids[i]) === null ? "?" : fOf.get(ids[i])}`,
      emptyText: "successors = [] (chưa có nút con nào)",
      optsFor: (id, i) => {
        if (id === step.candidate_id && ["add_succ", "set_f"].includes(ev)) {
          return { cls: "card-new", tag: { text: ev === "add_succ" ? "MỚI" : "TÍNH f", cls: "pill-emerald" }, highlight: true };
        }
        if (top.best !== null && top.best !== undefined && id === top.best && fOf.get(id) !== null) {
          const isBackup = ev === "backup" || ev === "dead_end";
          return {
            cls: isBackup ? "card-collision" : "card-front",
            tag: { text: isBackup ? "best.f > f_limit" : "best", cls: isBackup ? "pill-orange" : "pill-amber" },
            highlight: true,
          };
        }
        if (top.alt !== null && top.alt !== undefined && i === 1 && ids.length > 1) {
          return { tag: { text: "alternative", cls: "pill-sky" } };
        }
        return {};
      },
    });
  }

  function renderLocalChart(trace, stepIdx) {
    const svg = els.localChartSvg;
    svg.innerHTML = "";
    const steps = trace.steps || [];
    if (!steps.length) return;
    const isSa = trace.algorithm === "simulated_annealing";
    const isBm = trace.algorithm === "local_beam";
    const W = 640;
    const H = 120;
    const padL = 42;
    const padR = 16;
    const padT = 12;
    const padB = 22;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;

    const values = steps.map((s) => {
      const p = s.local_panel;
      return p && p.value !== null && p.value !== undefined ? p.value : 0;
    });
    const meanValues = isBm
      ? steps.map((s) => {
          const p = s.local_panel;
          return p && p.mean_value !== null && p.mean_value !== undefined ? p.mean_value : 0;
        })
      : [];
    const minVal = Math.min(-1, ...values, ...meanValues);
    const maxVal = Math.max(0, ...values, ...meanValues);
    const span = Math.max(1, maxVal - minVal);

    const xOf = (i) => padL + (steps.length <= 1 ? 0 : (i / (steps.length - 1)) * plotW);
    const yOf = (v) => padT + ((maxVal - v) / span) * plotH;

    for (const v of [maxVal, Math.round((maxVal + minVal) / 2), minVal]) {
      const y = yOf(v);
      svg.appendChild(svgEl("line", { x1: padL, x2: W - padR, y1: y, y2: y, stroke: "#e2e8f0" }));
      const lbl = svgEl("text", { x: padL - 6, y: y + 3, "text-anchor": "end", "font-size": 9.5, "font-family": "var(--font-mono)", fill: "#64748b" });
      lbl.textContent = String(v);
      svg.appendChild(lbl);
    }

    if (isSa) {
      const t0 = (trace.sa_config && trace.sa_config.t0) || 2.0;
      const tempPts = steps.map((s, i) => {
        const temp = s.local_panel && s.local_panel.temp !== null && s.local_panel.temp !== undefined ? s.local_panel.temp : t0;
        const norm = Math.max(0, Math.min(1, temp / t0));
        const y = padT + (1 - norm) * plotH;
        return `${xOf(i).toFixed(1)},${y.toFixed(1)}`;
      }).join(" ");
      svg.appendChild(svgEl("polyline", { fill: "none", stroke: "#f97316", "stroke-width": 1.6, "stroke-dasharray": "4 3", points: tempPts }));
    }
    if (isBm) {
      const meanPts = meanValues.map((v, i) => `${xOf(i).toFixed(1)},${yOf(v).toFixed(1)}`).join(" ");
      svg.appendChild(svgEl("polyline", { fill: "none", stroke: "#f59e0b", "stroke-width": 1.8, "stroke-dasharray": "4 3", points: meanPts }));
    }

    const valPts = values.map((v, i) => `${xOf(i).toFixed(1)},${yOf(v).toFixed(1)}`).join(" ");
    svg.appendChild(svgEl("polyline", { fill: "none", stroke: "#4f46e5", "stroke-width": 2.2, points: valPts }));

    const curX = xOf(stepIdx);
    svg.appendChild(svgEl("line", { x1: curX, x2: curX, y1: padT, y2: padT + plotH, stroke: "#0f172a", "stroke-width": 1.3, "stroke-dasharray": "3 2" }));
    svg.appendChild(svgEl("circle", { cx: curX, cy: yOf(values[stepIdx]), r: 4, fill: "#4f46e5", stroke: "#ffffff", "stroke-width": 1.5 }));

    const xLbl = svgEl("text", { x: W / 2, y: H - 5, "text-anchor": "middle", "font-size": 9.5, fill: "#64748b" });
    xLbl.textContent = isSa
      ? `VALUE(current) = ${values[stepIdx]} · Nhiệt độ T (cam nét đứt) · click để nhảy bước`
      : isBm
      ? `VALUE tốt nhất = ${values[stepIdx]} · TB beam = ${meanValues[stepIdx]} · click để nhảy bước`
      : `VALUE(current) = ${values[stepIdx]} (tối đa = 0 tại đích) · click để nhảy bước`;
    svg.appendChild(xLbl);
  }

  function renderLocalPanel(step, trace, algorithm) {
    const show = isLocal(algorithm);
    els.localBlock.classList.toggle("hidden", !show);
    if (!show) return;
    const panel = step.local_panel || {};
    const isSa = algorithm === "simulated_annealing";
    const isBm = algorithm === "local_beam";
    const ev = step.event_type;
    els.localTitle.textContent = isSa ? "trạng thái tôi luyện" : isBm ? "tập ứng viên từ beam" : "láng giềng đang xét";
    els.localKind.textContent = isSa
      ? "nhiệt độ T, chênh lệch ΔE và xác suất e^(ΔE/T)"
      : isBm
      ? "gom láng giềng không trùng của cả k trạng thái rồi giữ top k"
      : "duyệt tất cả láng giềng của current để chọn VALUE cao nhất";
    els.localChartLegend.classList.remove("hidden");
    els.localPrimaryLegend.textContent = isBm ? "VALUE tốt nhất" : "VALUE(current)";
    els.localMeanLegend.classList.toggle("hidden", !isBm);
    els.localTempLegend.classList.toggle("hidden", !isSa);
    els.localInfo.innerHTML = "";

    const chip = (text, cls = "var-chip") => {
      const el = document.createElement("span");
      el.className = cls;
      el.textContent = text;
      els.localInfo.appendChild(el);
    };

    if (isBm) {
      const candidates = panel.candidates || [];
      els.localCountBadge.textContent = String(candidates.length);
      chip(`vòng = ${panel.step ?? 0}`);
      chip(`k = ${panel.k ?? 3}`);
      chip(`seed = ${panel.seed ?? 42}`);
      chip(`tốt nhất = ${panel.value ?? 0}`);
      chip(`TB = ${panel.mean_value ?? 0}`);
      chip(`thấp nhất = ${panel.worst_value ?? 0}`);
      els.localList.classList.remove("hidden");
      const ids = candidates.map((c) => c.id);
      const valMap = new Map(candidates.map((c) => [c.id, c.value]));
      const keptMap = new Map(candidates.map((c) => [c.id, c.kept]));
      renderCardStrip(els.localList, ids, trace.nodes, {
        head: 8,
        tail: 4,
        labelFor: (i) => `v=${valMap.get(ids[i])}`,
        emptyText: "Chưa sinh ứng viên nào trong vòng này.",
        optsFor: (id) => {
          const kept = keptMap.get(id);
          if (kept === true) return { cls: "card-new", tag: { text: "GIỮ", cls: "pill-emerald" }, highlight: true };
          if (kept === false) return { cls: "card-collision", tag: { text: "LOẠI", cls: "pill-rose" } };
          if (id === step.candidate_id && ev === "gen_child") return { cls: "card-front", tag: { text: "MỚI", cls: "pill-amber" }, highlight: true };
          return {};
        },
      });
    } else if (isSa) {
      els.localCountBadge.textContent = `t=${panel.t ?? 0}`;
      chip(`current = #${panel.current_id ?? 0}`);
      chip(`VALUE = ${panel.value ?? 0} (h = ${panel.h ?? 0})`);
      if (panel.temp !== null && panel.temp !== undefined) chip(`T = ${Number(panel.temp).toFixed(4)}`);
      if (panel.delta_e !== null && panel.delta_e !== undefined) {
        chip(`ΔE = ${panel.delta_e > 0 ? "+" : ""}${panel.delta_e}`);
      }
      if (panel.prob !== null && panel.prob !== undefined) chip(`p = e^(ΔE/T) = ${Number(panel.prob).toFixed(3)}`);
      if (panel.roll !== null && panel.roll !== undefined) chip(`u = ${Number(panel.roll).toFixed(3)}`);
      const worse = step.metrics.accepted_worse || 0;
      const rej = step.metrics.rejected_moves || 0;
      chip(`nhận bước xấu: ${worse} · từ chối: ${rej}`, "meta-muted");
      els.localList.classList.add("hidden");
    } else {
      const neighbors = panel.neighbors || [];
      els.localCountBadge.textContent = String(neighbors.length);
      chip(`current = #${panel.current_id ?? 0}`);
      chip(`VALUE(current) = ${panel.value ?? 0} (h = ${panel.h ?? 0})`);
      if (panel.best_id !== null && panel.best_id !== undefined) {
        chip(`best_neighbor = #${panel.best_id} (VALUE = ${panel.best_value})`);
      } else {
        chip("best_neighbor = None", "meta-muted");
      }
      els.localList.classList.remove("hidden");
      const ids = neighbors.map((nb) => nb.id);
      const valOf = new Map(neighbors.map((nb) => [nb.id, nb.value]));
      renderCardStrip(els.localList, ids, trace.nodes, {
        head: 6,
        tail: 2,
        labelFor: (i) => `v=${valOf.get(ids[i])}`,
        emptyText: "Chưa sinh láng giềng nào trong lượt này.",
        optsFor: (id) => {
          if (id === panel.best_id) {
            const stuck = ev === "hc_local_max";
            return {
              cls: stuck ? "card-collision" : "card-front",
              tag: { text: stuck ? "best ≤ current" : "best_neighbor", cls: stuck ? "pill-orange" : "pill-amber" },
              highlight: true,
            };
          }
          if (id === step.candidate_id && ev === "hc_not_better") {
            return { cls: "card-collision", tag: { text: "≤ best", cls: "pill-rose" }, highlight: true };
          }
          if (id === step.candidate_id && (ev === "gen_child" || ev === "hc_better")) {
            return { cls: "card-new", tag: { text: "ĐANG XÉT", cls: "pill-emerald" }, highlight: true };
          }
          return { cls: "card-stale" };
        },
      });
    }

    els.localChartWrap.classList.remove("hidden");
    renderLocalChart(trace, step.index);
  }

  function formatAoState(st) {
    if (!st) return "—";
    if (!Array.isArray(st)) {
      const pos = ROOM_NAMES[st.robot] || st.robot;
      const rooms = st.dirt.map((d, i) => `${ROOM_NAMES[i]}:${d ? "Bẩn" : "Sạch"}`).join(", ");
      return `(${pos}, ${rooms})`;
    }
    return "[" + st.map((row) => row.join(" ")).join(" | ") + "]";
  }

  function buildAoPlanDom(plan, trace) {
    const wrap = document.createElement("div");
    wrap.className = "ao-tree";
    if (!plan) return wrap;
    if (plan.type === "goal") {
      const g = document.createElement("span");
      g.className = "ao-goal-chip";
      g.textContent = `Đạt GOAL (#${plan.node_id})`;
      wrap.appendChild(g);
      return wrap;
    }
    if (plan.type === "percept_split") {
      const bWrap = document.createElement("div");
      bWrap.className = "ao-branches";
      for (const b of (plan.branches || [])) {
        const bItem = document.createElement("div");
        bItem.className = "ao-branch";
        const cond = document.createElement("span");
        cond.className = "ao-cond";
        cond.textContent = `Nếu cảm biến thấy ${b.percept} (#${b.node_id}):`;
        bItem.append(cond, buildAoPlanDom(b.plan, trace));
        bWrap.appendChild(bItem);
      }
      wrap.appendChild(bWrap);
      return wrap;
    }
    const row = document.createElement("div");
    row.className = "ao-step";
    const chip = document.createElement("button");
    chip.type = "button";
    chip.className = "btn btn-secondary btn-xs";
    chip.textContent = `${MOVE_ARROWS[plan.action] || "→"} ${plan.action} (AND #${plan.node_id})`;
    chip.addEventListener("click", () => selectPinnedNode(plan.node_id));
    row.appendChild(chip);
    wrap.appendChild(row);

    const branches = plan.branches || [];
    if (branches.length === 1) {
      wrap.appendChild(buildAoPlanDom(branches[0].plan, trace));
    } else if (branches.length > 1) {
      const bWrap = document.createElement("div");
      bWrap.className = "ao-branches";
      for (const b of branches) {
        const bItem = document.createElement("div");
        bItem.className = "ao-branch";
        const cond = document.createElement("span");
        cond.className = "ao-cond";
        cond.textContent = b.percept
          ? `Nếu cảm biến thấy ${b.percept} (#${b.node_id}):`
          : `Nếu ${formatAoState(b.state)} (#${b.node_id}):`;
        bItem.append(cond, buildAoPlanDom(b.plan, trace));
        bWrap.appendChild(bItem);
      }
      wrap.appendChild(bWrap);
    }
    return wrap;
  }

  function renderAndOrPanel(step, trace, algorithm) {
    const show = isAndOr(algorithm);
    els.andOrBlock.classList.toggle("hidden", !show);
    if (!show) return;
    const panel = step.and_or_panel || {};
    const outcomes = panel.outcomes || [];
    els.andOrCountBadge.textContent = String(outcomes.length);
    els.andOrInfo.innerHTML = "";
    const chip = (text, cls = "var-chip") => {
      const el = document.createElement("span");
      el.className = cls;
      el.textContent = text;
      els.andOrInfo.appendChild(el);
    };
    chip(panel.nondeterministic ? "Môi trường bất định (Erratic Vacuum)" : "Môi trường tất định");
    chip(`độ sâu path = ${panel.path_len ?? 0} / ${panel.max_depth ?? trace.depth_limit}`);
    chip(`ngăn xếp = ${(panel.stack || []).length}`);

    const ids = outcomes.map((o) => o.id);
    const statusMap = new Map(outcomes.map((o) => [o.id, o.status]));
    renderCardStrip(els.andOrList, ids, trace.nodes, {
      head: 6,
      tail: 2,
      labelFor: (i) => {
        const st = statusMap.get(ids[i]);
        return st === "solved" ? "✓ ok" : st === "failed" ? "✗ lỗi" : "chờ";
      },
      emptyText: "Hiện chưa đứng trong lời gọi AND_Search nào.",
      optsFor: (id) => {
        const st = statusMap.get(id);
        if (st === "solved") return { cls: "card-new", tag: { text: "ĐÃ GIẢI", cls: "pill-emerald" } };
        if (st === "failed") return { cls: "card-collision", tag: { text: "THẤT BẠI", cls: "pill-rose" }, highlight: true };
        if (id === step.candidate_id) return { cls: "card-front", tag: { text: "ĐANG XÉT", cls: "pill-amber" }, highlight: true };
        return {};
      },
    });

    const plan = panel.conditional_plan || (step.event_type === "goal_late" ? trace.conditional_plan : null);
    els.andOrPlanBox.classList.toggle("hidden", !plan);
    els.andOrPlanBox.innerHTML = "";
    if (plan) {
      const head = document.createElement("div");
      head.className = "ao-plan-head";
      head.textContent = `Kế hoạch có điều kiện (độ sâu tệ nhất: ${trace.plan_depth ?? 0} hành động):`;
      els.andOrPlanBox.append(head, buildAoPlanDom(plan, trace));
    }
  }

  function renderBeliefPanel(step, trace, algorithm) {
    const show = isBelief(algorithm);
    els.beliefBlock.classList.toggle("hidden", !show);
    if (!show) return;
    const panel = step.belief_panel || {};
    const po = isPo(algorithm);
    els.beliefTitle.textContent = po
      ? "nhóm cảm biến & kế hoạch có điều kiện"
      : "bảng chuyển trạng thái PREDICT(b, action)";
    els.beliefKind.textContent = po
      ? "phân tách belief theo cảm biến sau mỗi hành động"
      : "xem từng trạng thái khả dĩ dịch chuyển / va tường / gộp trùng";

    const groups = panel.percept_groups || [];
    const trans = panel.transitions || [];
    els.beliefCountBadge.textContent = String(po ? (groups.length || panel.size || 0) : (trans.length || panel.size || 0));

    els.beliefInfo.innerHTML = "";
    const chip = (text, cls = "var-chip") => {
      const el = document.createElement("span");
      el.className = cls;
      el.textContent = text;
      els.beliefInfo.appendChild(el);
    };
    const m = step.metrics || {};
    if (m.initial_belief_size) chip(`|b₀| = ${m.initial_belief_size}`);
    if (panel.size !== undefined) chip(`|b| hiện tại = ${panel.size}`);
    if (panel.from_size !== undefined && panel.to_size !== undefined) {
      const diff = panel.to_size - panel.from_size;
      chip(`${panel.from_size} → ${panel.to_size}${diff < 0 ? ` (giảm ${-diff})` : ""}`, diff < 0 ? "var-chip pill-emerald" : "var-chip");
    }
    if (panel.wall_count) chip(`va tường: ${panel.wall_count}`, "var-chip pill-amber");
    if (panel.merged_count) chip(`gộp trùng: ${panel.merged_count}`, "var-chip pill-emerald");
    if (po && panel.solved_count !== undefined) chip(`đã solved: ${panel.solved_count}`, "var-chip pill-emerald");
    if (panel.propagated_ids && panel.propagated_ids.length) {
      chip(`lan truyền mở khóa: ${panel.propagated_ids.map((id) => "#" + id).join(", ")}`, "var-chip pill-emerald");
    }

    els.beliefPerceptGroups.classList.toggle("hidden", !groups.length);
    els.beliefPerceptGroups.innerHTML = "";
    for (const g of groups) {
      const card = document.createElement("div");
      card.className = "belief-pcard" + (g.status === "solved" ? " is-solved" : g.status === "failed" ? " is-failed" : "");
      const top = document.createElement("div");
      top.className = "belief-pcard-top";
      top.textContent = `Cảm biến: ${g.percept}`;
      const sub = document.createElement("span");
      sub.className = "meta-muted";
      sub.textContent = `${g.size} trạng thái${g.node_id !== undefined ? ` · #${g.node_id}` : ""} · ${g.status === "solved" ? "✓ solved" : g.status === "failed" ? "✗ fail" : "chờ"}`;
      card.append(top, sub);
      els.beliefPerceptGroups.appendChild(card);
    }

    els.beliefTransWrap.classList.toggle("hidden", !trans.length);
    els.beliefTransWrap.innerHTML = "";
    if (trans.length) {
      const table = document.createElement("table");
      table.className = "belief-trans-table";
      const thead = document.createElement("thead");
      const hr = document.createElement("tr");
      ["Trạng thái trước", "Hành động", "Kết quả sau", "Ghi chú"].forEach((t) => {
        const th = document.createElement("th");
        th.textContent = t;
        hr.appendChild(th);
      });
      if (po) {
        const th = document.createElement("th");
        th.textContent = "Cảm biến";
        hr.appendChild(th);
      }
      thead.appendChild(hr);
      table.appendChild(thead);
      const tbody = document.createElement("tbody");
      trans.slice(0, 24).forEach((r) => {
        const tr = document.createElement("tr");
        if (r.status === "merged") tr.className = "is-merged";
        else if (r.status === "wall") tr.className = "is-wall";
        else if (r.is_goal) tr.className = "is-goal";
        const note = r.status === "wall" ? "VA TƯỜNG" : r.status === "merged" ? `GỘP (×${r.merged_count})` : r.is_goal ? "ĐÍCH" : "di chuyển";
        [r.from_label, panel.action || "—", r.to_label, note].forEach((val) => {
          const td = document.createElement("td");
          td.textContent = val;
          tr.appendChild(td);
        });
        if (po) {
          const td = document.createElement("td");
          td.textContent = r.percept || "—";
          tr.appendChild(td);
        }
        tbody.appendChild(tr);
      });
      table.appendChild(tbody);
      els.beliefTransWrap.appendChild(table);
    }

    const plan = po ? (panel.conditional_plan || (step.event_type === "goal_late" ? trace.conditional_plan : null)) : null;
    els.beliefPlanBox.classList.toggle("hidden", !plan);
    els.beliefPlanBox.innerHTML = "";
    if (plan) {
      const head = document.createElement("div");
      head.className = "ao-plan-head";
      head.textContent = `Kế hoạch có điều kiện (${algorithm === "po_bfs" ? "PO-BFS" : "PO-DFS"}, độ sâu tệ nhất = ${trace.plan_depth ?? "?"}):`;
      els.beliefPlanBox.append(head, buildAoPlanDom(plan, trace));
    }
  }

  function renderCspPanel(step, trace, algorithm) {
    const show = isCsp(algorithm) && Boolean(trace.csp_map);
    els.cspBlock.classList.toggle("hidden", !show);
    if (!show) return;

    const map = trace.csp_map;
    const panel = step.csp_panel || {};
    const assignment = panel.assignment || {};
    const domains = panel.domains || {};
    const origDomains = panel.original_domains || {};
    const palette = map.palette || {};
    const colors = map.colors || [];
    const stats = panel.stats || {};

    els.cspTitle.textContent = `${map.title || "Map Coloring"} (${colors.length} màu)`;
    els.cspCountBadge.textContent = `${Object.keys(assignment).length}/${map.variables.length}`;

    els.cspInfo.innerHTML = "";
    const chip = (text, cls = "var-chip") => {
      const el = document.createElement("span");
      el.className = cls;
      el.textContent = text;
      els.cspInfo.appendChild(el);
    };
    chip(`phép gán: ${stats.assigns ?? 0}`);
    chip(`quay lui: ${stats.backtracks ?? 0}`, (stats.backtracks || 0) > 0 ? "var-chip pill-amber" : "var-chip");
    chip(`kiểm tra: ${stats.checks ?? 0}`);
    chip(`cắt tỉa miền: ${stats.pruned ?? 0}`, (stats.pruned || 0) > 0 ? "var-chip pill-emerald" : "var-chip");

    const svg = els.cspMapSvg;
    svg.innerHTML = "";
    const defs = svgEl("defs");
    const marker = svgEl("marker", { id: "csp-arc-arrow", viewBox: "0 0 10 10", refX: 8, refY: 5, markerWidth: 7, markerHeight: 7, orient: "auto" });
    marker.appendChild(svgEl("path", { d: "M 0 0 L 10 5 L 0 10 z", fill: "#7c3aed" }));
    defs.appendChild(marker);
    svg.appendChild(defs);

    const pos = map.positions || {};
    const conflict = panel.conflict_edge || null;
    const arc = panel.active_arc || null;
    const sameEdge = (e, pair) => pair && ((e[0] === pair[0] && e[1] === pair[1]) || (e[0] === pair[1] && e[1] === pair[0]));

    for (const [u, v] of (map.edges || [])) {
      const pu = pos[u];
      const pv = pos[v];
      if (!pu || !pv) continue;
      const isConflict = sameEdge([u, v], conflict);
      const isArc = sameEdge([u, v], arc);
      const line = svgEl("line", {
        x1: pu[0], y1: pu[1], x2: pv[0], y2: pv[1],
        stroke: isConflict ? "#e11d48" : isArc ? "#7c3aed" : "#cbd5e1",
        "stroke-width": isConflict ? 4 : isArc ? 3 : 2,
      });
      if (isConflict) line.setAttribute("stroke-dasharray", "6 4");
      svg.appendChild(line);
      if (isConflict) {
        const mx = (pu[0] + pv[0]) / 2;
        const my = (pu[1] + pv[1]) / 2;
        svg.appendChild(svgEl("circle", { cx: mx, cy: my, r: 10, fill: "#e11d48" }));
        const t = svgEl("text", { x: mx, y: my + 4, "text-anchor": "middle", "font-size": 12, "font-weight": 800, fill: "#ffffff" });
        t.textContent = "≠";
        svg.appendChild(t);
      }
    }

    if (arc && pos[arc[0]] && pos[arc[1]]) {
      const p1 = pos[arc[0]];
      const p2 = pos[arc[1]];
      const dx = p2[0] - p1[0];
      const dy = p2[1] - p1[1];
      const dist = Math.hypot(dx, dy) || 1;
      const sx = p1[0] + (dx / dist) * 28;
      const sy = p1[1] + (dy / dist) * 28;
      const ex = p2[0] - (dx / dist) * 30;
      const ey = p2[1] - (dy / dist) * 30;
      svg.appendChild(svgEl("line", {
        x1: sx, y1: sy, x2: ex, y2: ey,
        stroke: "#7c3aed", "stroke-width": 3, "marker-end": "url(#csp-arc-arrow)",
      }));
    }

    for (const v of (map.variables || [])) {
      const pt = pos[v];
      if (!pt) continue;
      const assignedColor = assignment[v];
      const isWipeout = panel.wipeout_var === v;
      const isActive = panel.active_var === v;
      const fill = assignedColor ? (palette[assignedColor] || "#4f46e5") : isWipeout ? "#ffe4e6" : "#f8fafc";
      const stroke = isWipeout ? "#e11d48" : isActive ? "#4f46e5" : assignedColor ? "#0f172a" : "#94a3b8";
      const sw = isWipeout || isActive ? 3.5 : assignedColor ? 2.2 : 1.8;

      const g = svgEl("g");
      if (isActive || isWipeout) {
        g.appendChild(svgEl("circle", {
          cx: pt[0], cy: pt[1], r: 29, fill: "none",
          stroke: isWipeout ? "#e11d48" : "#6366f1", "stroke-width": 2, "stroke-dasharray": "4 3",
        }));
      }
      g.appendChild(svgEl("circle", { cx: pt[0], cy: pt[1], r: 24, fill, stroke, "stroke-width": sw }));
      const lbl = svgEl("text", {
        x: pt[0], y: pt[1] + 5, "text-anchor": "middle", "font-size": 12.5, "font-weight": 800,
        "font-family": "var(--font-mono)", fill: assignedColor ? "#ffffff" : isWipeout ? "#be123c" : "#0f172a",
      });
      lbl.textContent = v;
      g.appendChild(lbl);

      const rem = domains[v] || [];
      if (!assignedColor) {
        if (!rem.length) {
          const emp = svgEl("text", { x: pt[0], y: pt[1] + 38, "text-anchor": "middle", "font-size": 12, "font-weight": 800, fill: "#e11d48" });
          emp.textContent = "∅";
          g.appendChild(emp);
        } else {
          const span = (rem.length - 1) * 12;
          rem.forEach((c, idx) => {
            g.appendChild(svgEl("circle", {
              cx: pt[0] - span / 2 + idx * 12, cy: pt[1] + 35, r: 4.5,
              fill: palette[c] || "#64748b", stroke: "#ffffff", "stroke-width": 1,
            }));
          });
        }
      }
      const title = svgEl("title");
      title.textContent = `${(map.labels && map.labels[v]) || v}: ${assignedColor || "chưa gán"} | miền còn: [${rem.join(", ")}]`;
      g.appendChild(title);
      svg.appendChild(g);
    }

    els.cspDomainTableWrap.innerHTML = "";
    const tbl = document.createElement("table");
    tbl.className = "csp-domain-table";
    const thead = document.createElement("thead");
    const hrow = document.createElement("tr");
    const thVar = document.createElement("th");
    thVar.textContent = "Biến";
    hrow.appendChild(thVar);
    for (const c of colors) {
      const th = document.createElement("th");
      th.textContent = c;
      hrow.appendChild(th);
    }
    thead.appendChild(hrow);
    tbl.appendChild(thead);

    const tbody = document.createElement("tbody");
    const prunedNow = panel.pruned_now || null;
    for (const v of (map.variables || [])) {
      const tr = document.createElement("tr");
      if (panel.active_var === v) tr.classList.add("is-active");
      if (panel.wipeout_var === v) tr.classList.add("is-wipeout");
      const tdV = document.createElement("td");
      tdV.textContent = v;
      tr.appendChild(tdV);
      const remSet = new Set(domains[v] || []);
      for (const c of colors) {
        const td = document.createElement("td");
        const dot = document.createElement("span");
        const isAssigned = assignment[v] === c;
        const isJustPruned = prunedNow && prunedNow.var === v && prunedNow.val === c;
        const isAvailable = remSet.has(c);
        dot.className = "csp-dot" + (isAssigned ? " is-assigned" : "") + (isJustPruned ? " is-just-pruned" : !isAvailable ? " is-pruned" : "");
        dot.style.background = palette[c] || "#64748b";
        dot.textContent = isAssigned ? "✓" : isJustPruned || !isAvailable ? "✕" : "";
        td.appendChild(dot);
        tr.appendChild(td);
      }
      tbody.appendChild(tr);
    }
    tbl.appendChild(tbody);
    els.cspDomainTableWrap.appendChild(tbl);

    const showQueue = algorithm === "csp_mac" || algorithm === "csp_ac3";
    els.cspArcQueueWrap.classList.toggle("hidden", !showQueue);
    if (showQueue) {
      const q = panel.arc_queue || [];
      els.cspArcCount.textContent = String(panel.arc_queue_total ?? q.length);
      els.cspArcQueue.innerHTML = "";
      if (!q.length) {
        const em = document.createElement("span");
        em.className = "meta-muted";
        em.textContent = "Hàng đợi cung đang rỗng.";
        els.cspArcQueue.appendChild(em);
      } else {
        for (const [a, b] of q) {
          const pill = document.createElement("span");
          pill.className = "csp-arc-pill";
          pill.textContent = `${a} → ${b}`;
          els.cspArcQueue.appendChild(pill);
        }
      }
    }
  }

  function renderAdvPanel(step, trace, algorithm) {
    const show = isAdv(algorithm);
    els.advBlock.classList.toggle("hidden", !show);
    if (!show) return;
    const panel = step.adv_panel || {};
    const m = step.metrics || {};
    els.advTitle.textContent = trace.game_title || "Trò chơi đối kháng";
    els.advCountBadge.textContent = `${m.leaves_eval ?? 0} lá`;

    els.advInfo.innerHTML = "";
    const chip = (text, cls = "var-chip") => {
      const el = document.createElement("span");
      el.className = cls;
      el.textContent = text;
      els.advInfo.appendChild(el);
    };
    chip(`nút mở: ${m.expanded ?? 0}`);
    chip(`lá đã chấm: ${m.leaves_eval ?? 0}`);
    if (algorithm === "alpha_beta") {
      chip(`✂ nhánh cắt: ${m.pruned_branches ?? 0}`, (m.pruned_branches || 0) > 0 ? "var-chip pill-rose" : "var-chip");
    }
    if (panel.v !== undefined) chip(`v hiện tại = ${panel.v}`, "var-chip pill-indigo");
    if (trace.root_value !== null && trace.root_value !== undefined && step.event_type === "goal_late") {
      chip(`v* = ${trace.root_value} · chọn '${trace.best_action || "—"}'`, "var-chip pill-emerald");
    }

    const showWin = algorithm === "alpha_beta" && (panel.alpha !== undefined || panel.beta !== undefined);
    els.advWindowBar.classList.toggle("hidden", !showWin);
    els.advWindowBar.classList.toggle("is-cutoff", Boolean(panel.cutoff));
    if (showWin) {
      els.advWindowBar.textContent = panel.cutoff === "beta"
        ? `✂ β-CUTOFF: v = ${panel.v} ≥ β = ${panel.beta} (cửa sổ [α=${panel.alpha}, β=${panel.beta}]) → dừng xét các nhánh còn lại!`
        : panel.cutoff === "alpha"
        ? `✂ α-CUTOFF: v = ${panel.v} ≤ α = ${panel.alpha} (cửa sổ [α=${panel.alpha}, β=${panel.beta}]) → dừng xét các nhánh còn lại!`
        : `Cửa sổ Alpha-Beta: α = ${panel.alpha ?? "−∞"}  ·  v = ${panel.v ?? "—"}  ·  β = ${panel.beta ?? "+∞"}`;
    }
  }

  function getLineageIds(nodeId) {
    if (!state.trace || nodeId === null || nodeId === undefined) return [];
    const nodes = state.trace.nodes;
    const ids = [];
    let curr = nodes[nodeId];
    while (curr) {
      ids.push(curr.id);
      curr = curr.parent_id !== null ? nodes[curr.parent_id] : null;
    }
    ids.reverse();
    return ids;
  }

  function selectPinnedNode(nodeId) {
    if (state.trace && state.trace.compare) return;

    const q = activePredictQuestion();
    if (q && !q.answered) {
      if (q.type === "pop" && state.trace.steps[state.currentStep].frontier_ids.includes(nodeId)) {
        answerPredict(nodeId);
      } else {
        flashCaption();
      }
      return;
    }

    state.pinnedNodeId = nodeId;
    renderPinnedNode();
    if (state.pinnedNodeId !== null) {
      els.pinnedNodeBar.scrollIntoView({ block: "nearest", behavior: "smooth" });
    }
    renderSearchTree();
  }

  function renderPinnedNode() {
    if (!state.trace || state.pinnedNodeId === null || !state.trace.nodes[state.pinnedNodeId]) {
      els.pinnedNodeBar.classList.add("hidden");
      return;
    }
    const node = state.trace.nodes[state.pinnedNodeId];
    els.pinnedNodeBar.classList.remove("hidden");
    const notes = [];
    if (node.is_duplicate) notes.push(`Bị cắt — trùng #${node.duplicate_of} ở ${dupWhere(node.duplicate_reason)}`);
    if (isLimited(state.trace.algorithm) && isCutoffAt(state.trace, node.id, state.currentStep)) notes.push("chạm giới hạn: cutoff");
    if (node.superseded_by !== null && node.superseded_by !== undefined) notes.push(`bị thay bởi #${node.superseded_by}`);
    if (node.replaces !== null && node.replaces !== undefined) notes.push(`thay thế #${node.replaces}`);
    els.pinnedTitle.textContent = `Chi tiết nút #${node.id}${notes.length ? ` (${notes.join("; ")})` : ""}`;
    renderState(els.pinnedBoard, node.state, {
      targetBoard: state.trace.target_board,
      movedTile: node.moved_tile,
      changed: node.changed,
      isCollision: node.is_duplicate,
    });

    els.pinnedMeta.innerHTML = "";
    const metaItems = [
      `depth=${node.depth}`,
      `g=${node.path_cost}`,
      `action=${node.action || "ROOT"}`,
      `parent=${node.parent_id !== null ? "#" + node.parent_id : "None"}`,
    ];
    if (node.value !== undefined && node.value !== null) {
      metaItems.push(`VALUE=${node.value}`, `h=${node.h}`);
    } else if (node.h !== undefined && node.h !== null) {
      metaItems.push(`h=${node.h}`, `f=${node.f}`);
    }
    if (node.manhattan !== undefined && node.manhattan !== null) {
      metaItems.push(`h₁(Manhattan)=${node.manhattan}`, `h₀(Misplaced)=${node.misplaced}`, `inversions=${node.inversions}`);
    }
    for (const m of metaItems) {
      const sp = document.createElement("span");
      sp.className = "var-chip";
      sp.textContent = m;
      els.pinnedMeta.appendChild(sp);
    }

    const lineage = getLineageIds(node.id);
    els.pinnedLineage.textContent = "Đường từ gốc: " + lineage.map((id) => {
      const n = state.trace.nodes[id];
      return n.action ? `${MOVE_ARROWS[n.action]} #${id}` : `#${id}`;
    }).join("  ");

    els.jumpCreatedBtn.disabled = node.created_step === null || node.created_step === undefined;
    els.jumpExpandedBtn.disabled = node.expanded_step === null || node.expanded_step === undefined;
  }

  function lineageOf(trace, nodeId) {
    const ids = [];
    let curr = trace.nodes[nodeId];
    while (curr) {
      ids.push(curr.id);
      curr = curr.parent_id !== null ? trace.nodes[curr.parent_id] : null;
    }
    return ids.reverse();
  }

  function cutoffInfo(trace) {
    if (!trace._cut) {
      const cuts = new Map();
      const opens = new Map();
      const push = (map, id, i) => {
        if (!map.has(id)) map.set(id, []);
        map.get(id).push(i);
      };
      trace.steps.forEach((s, i) => {
        if (s.event_type === "cutoff") push(cuts, s.cur_id, i);
        else if (s.event_type === "limit_ok") push(opens, s.cur_id, i);
      });
      trace._cut = { cuts, opens };
    }
    return trace._cut;
  }

  function isCutoffAt(trace, id, stepIdx) {
    const { cuts, opens } = cutoffInfo(trace);
    const list = cuts.get(id);
    if (!list) return false;
    let last = -1;
    for (const i of list) {
      if (i <= stepIdx) last = i;
      else break;
    }
    if (last < 0) return false;
    const later = opens.get(id);
    if (later) for (const i of later) if (i > last && i <= stepIdx) return false;
    return true;
  }

  const dupWhere = (reason) =>
    reason === "cycle"
      ? "tổ tiên trên đường đi (chu trình)"
      : reason === "seen"
      ? "seen (đã thấy ở tầng ≤)"
      : reason === "reached"
      ? "reached (đã từng được sinh)"
      : reason;

  function expandRanks(trace) {
    if (!trace._ranks) {
      const expanded = trace.nodes
        .filter((n) => n.expanded_step !== null && n.expanded_step !== undefined)
        .sort((a, b) => a.expanded_step - b.expanded_step);
      trace._ranks = new Map(expanded.map((n, i) => [n.id, i + 1]));
    }
    return trace._ranks;
  }

  function fitTransform(svg, bounds) {
    const rect = svg.getBoundingClientRect();
    const vw = rect.width || 640;
    const vh = rect.height || 320;
    const bw = Math.max(bounds.width, 200);
    const bh = Math.max(bounds.height, 160);
    const scale = Math.min(1.15, Math.max(0.1, Math.min((vw - 24) / bw, (vh - 24) / bh)));
    return { scale, x: Math.max(12, (vw - bw * scale) / 2), y: 12 };
  }

  const SVG_NS = "http://www.w3.org/2000/svg";
  function svgEl(tag, attrs = {}) {
    const el = document.createElementNS(SVG_NS, tag);
    for (const [key, val] of Object.entries(attrs)) el.setAttribute(key, String(val));
    return el;
  }

  function drawSearchTree(svg, trace, stepIdx, o = {}) {
    svg.innerHTML = "";
    const step = trace.steps[stepIdx];
    const nodes = trace.nodes;
    const showPruned = o.showPruned !== false;
    const ucs = isUcs(trace.algorithm);
    const inf = isInf(trace.algorithm);
    const local = isLocal(trace.algorithm);
    const andOr = isAndOr(trace.algorithm);
    const belief = isBelief(trace.algorithm);
    const po = isPo(trace.algorithm);
    const adv = isAdv(trace.algorithm);
    const costAware = ucs || inf;
    const rec = isLimited(trace.algorithm) || andOr || po;
    const isSuperseded = (n) => n.superseded_step !== null && n.superseded_step !== undefined && stepIdx >= n.superseded_step;
    const isRejectedNow = (n) => Boolean(n.local_rejected) && stepIdx >= (n.resolved_step ?? n.created_step);

    const isDupNow = (n) => n.is_duplicate && stepIdx >= (n.resolved_step ?? n.created_step);
    const visibleNodes = nodes.filter((n) => n.created_step <= stepIdx && (showPruned || !isDupNow(n)));

    const MAX_TREE_NODES = 280;
    const capped = visibleNodes.length > MAX_TREE_NODES;
    const drawNodes = capped ? visibleNodes.slice(0, MAX_TREE_NODES) : visibleNodes;
    const drawIdSet = new Set(drawNodes.map((n) => n.id));

    const childrenMap = new Map();
    for (const n of drawNodes) childrenMap.set(n.id, []);
    for (const n of drawNodes) {
      if (n.parent_id !== null && childrenMap.has(n.parent_id)) childrenMap.get(n.parent_id).push(n.id);
    }

    const NODE_DX = 64;
    const LEVEL_DY = 74;
    const PAD_X = 48;
    const PAD_Y = 44;
    const pos = new Map();
    let leafCursor = 0;

    function layout(nodeId) {
      const kids = childrenMap.get(nodeId) || [];
      const depth = nodes[nodeId].depth;
      if (kids.length === 0) {
        const x = PAD_X + leafCursor * NODE_DX;
        leafCursor += 1;
        pos.set(nodeId, { x, y: PAD_Y + depth * LEVEL_DY });
        return x;
      }
      const xs = kids.map((k) => layout(k));
      const midX = (xs[0] + xs[xs.length - 1]) / 2;
      pos.set(nodeId, { x: midX, y: PAD_Y + depth * LEVEL_DY });
      return midX;
    }
    const roots = drawNodes.filter((n) => n.parent_id === null);
    for (const root of roots) layout(root.id);

    let maxX = 400;
    let maxY = 260;
    for (const pt of pos.values()) {
      if (pt.x + PAD_X > maxX) maxX = pt.x + PAD_X;
      if (pt.y + PAD_Y > maxY) maxY = pt.y + PAD_Y;
    }
    const bounds = { width: maxX, height: maxY };
    const tf = o.transform || fitTransform(svg, bounds);
    const showText = tf.scale >= 0.4;

    const gRoot = svgEl("g", { transform: `translate(${tf.x}, ${tf.y}) scale(${tf.scale})` });
    svg.appendChild(gRoot);

    const frontierSet = new Set(step.frontier_ids);
    const exploredSet = new Set(step.explored_ids);
    const solutionSet = new Set(step.solution_ids || []);
    const pinnedLineage = new Set(o.pinnedId !== null && o.pinnedId !== undefined ? lineageOf(trace, o.pinnedId) : []);
    const ranks = expandRanks(trace);

    const maxDepthDrawn = drawNodes.reduce((acc, n) => Math.max(acc, n.depth), 0);
    for (let d = 0; d <= maxDepthDrawn; d++) {
      const y = PAD_Y + d * LEVEL_DY;
      gRoot.appendChild(svgEl("line", { x1: 10, x2: maxX - 10, y1: y, y2: y, stroke: "#e2e8f0", "stroke-dasharray": "3 4" }));
      if (showText) {
        const dLbl = svgEl("text", { x: 12, y: y - 6, "font-size": 10, "font-family": "var(--font-mono)", fill: "#94a3b8" });
        dLbl.textContent = `d=${d}`;
        gRoot.appendChild(dLbl);
      }
    }

    for (const n of drawNodes) {
      if (n.parent_id === null || !pos.has(n.parent_id) || !pos.has(n.id)) continue;
      const p1 = pos.get(n.parent_id);
      const p2 = pos.get(n.id);
      const isSolEdge = solutionSet.has(n.id) && solutionSet.has(n.parent_id);
      const isPinEdge = pinnedLineage.has(n.id) && pinnedLineage.has(n.parent_id);
      const line = svgEl("line", {
        x1: p1.x, y1: p1.y, x2: p2.x, y2: p2.y,
        stroke: isSolEdge ? "#059669" : isPinEdge ? "#4f46e5" : isDupNow(n) ? "#fda4af" : "#cbd5e1",
        "stroke-width": isSolEdge || isPinEdge ? 2.6 : 1.4,
      });
      if (isDupNow(n)) line.setAttribute("stroke-dasharray", "4 3");
      gRoot.appendChild(line);

      if (n.action && showText) {
        const lbl = svgEl("text", { x: (p1.x + p2.x) / 2 + 4, y: (p1.y + p2.y) / 2 + 3, "font-size": 10, fill: isSolEdge ? "#047857" : "#64748b" });
        lbl.textContent = (MOVE_ARROWS[n.action] || "") + (costAware ? n.step_cost : "");
        gRoot.appendChild(lbl);
      }
    }

    for (const n of drawNodes) {
      const pt = pos.get(n.id);
      if (!pt) continue;
      const g = svgEl("g", { class: o.interactive ? "tree-node-g" : "" });
      if (o.interactive) {
        g.addEventListener("click", (e) => {
          e.stopPropagation();
          selectPinnedNode(n.id);
        });
      }

      let fill = "#ffffff";
      let stroke = "#94a3b8";
      let textFill = "#0f172a";
      let sw = 1.6;
      let dashed = false;

      if (solutionSet.has(n.id)) {
        fill = "#10b981"; stroke = "#047857"; textFill = "#ffffff"; sw = 2.2;
      } else if (n.id === step.cur_id) {
        fill = "#4f46e5"; stroke = "#312e81"; textFill = "#ffffff"; sw = 2.4;
      } else if (n.id === step.collision_id) {
        fill = "#ffe4e6"; stroke = "#e11d48"; textFill = "#9f1239"; sw = 2.5;
      } else if (rec && !frontierSet.has(n.id) && isCutoffAt(trace, n.id, stepIdx)) {
        fill = "#fff7ed"; stroke = "#f97316"; textFill = "#9a3412"; sw = 2; dashed = true;
      } else if (isSuperseded(n) || (local && isRejectedNow(n))) {
        fill = "#f1f5f9"; stroke = "#94a3b8"; textFill = "#64748b"; dashed = true;
      } else if (isDupNow(n)) {
        fill = "#fff1f2"; stroke = "#f43f5e"; textFill = "#be123c"; dashed = true;
      } else if (n.id === step.candidate_id && n.parent_id !== null && (step.event_type === "enqueue" || step.event_type === "replace")) {
        fill = "#ecfdf5"; stroke = "#10b981"; textFill = "#065f46"; sw = 2.2;
      } else if (n.id === step.candidate_id && n.parent_id !== null) {
        fill = "#fef9c3"; stroke = "#eab308"; textFill = "#713f12"; sw = 2.2;
      } else if (frontierSet.has(n.id)) {
        fill = "#fffbeb"; stroke = "#f59e0b"; textFill = "#92400e"; sw = 1.8;
      } else if (exploredSet.has(n.id)) {
        fill = "#f0f9ff"; stroke = "#0ea5e9"; textFill = "#075985";
      }
      if (n.id === o.pinnedId) sw = 3;

      const isAndNode = (andOr || po) && n.node_kind === "and";
      if (adv) {
        if (n.pruned) {
          fill = "#fff1f2"; stroke = "#f43f5e"; textFill = "#be123c"; dashed = true;
        }
        if (n.node_kind === "max") {
          const poly = svgEl("polygon", {
            points: `${pt.x},${pt.y - 19} ${pt.x - 20},${pt.y + 15} ${pt.x + 20},${pt.y + 15}`,
            fill, stroke, "stroke-width": sw,
          });
          if (dashed) poly.setAttribute("stroke-dasharray", "3 2");
          g.appendChild(poly);
        } else if (n.node_kind === "min") {
          const poly = svgEl("polygon", {
            points: `${pt.x - 20},${pt.y - 15} ${pt.x + 20},${pt.y - 15} ${pt.x},${pt.y + 19}`,
            fill, stroke, "stroke-width": sw,
          });
          if (dashed) poly.setAttribute("stroke-dasharray", "3 2");
          g.appendChild(poly);
        } else if (n.node_kind === "leaf") {
          const rect = svgEl("rect", {
            x: pt.x - 16, y: pt.y - 14, width: 32, height: 28, rx: 5,
            fill, stroke, "stroke-width": sw,
          });
          if (dashed) rect.setAttribute("stroke-dasharray", "3 2");
          g.appendChild(rect);
        } else {
          const circle = svgEl("circle", { cx: pt.x, cy: pt.y, r: 17, fill, stroke, "stroke-width": sw });
          if (dashed) circle.setAttribute("stroke-dasharray", "3 2");
          g.appendChild(circle);
        }
      } else if (isAndNode) {
        if (!solutionSet.has(n.id) && n.id !== step.cur_id) {
          fill = "#f5f3ff"; stroke = "#7c3aed"; textFill = "#5b21b6";
        }
        const rect = svgEl("rect", {
          x: pt.x - 20, y: pt.y - 13, width: 40, height: 26, rx: 6,
          fill, stroke, "stroke-width": sw,
        });
        if (dashed) rect.setAttribute("stroke-dasharray", "3 2");
        g.appendChild(rect);
      } else if (belief) {
        const rect = svgEl("rect", {
          x: pt.x - 22, y: pt.y - 14, width: 44, height: 28, rx: 12,
          fill, stroke, "stroke-width": sw,
        });
        if (dashed) rect.setAttribute("stroke-dasharray", "3 2");
        g.appendChild(rect);
      } else {
        const circle = svgEl("circle", { cx: pt.x, cy: pt.y, r: 17, fill, stroke, "stroke-width": sw });
        if (dashed) circle.setAttribute("stroke-dasharray", "3 2");
        g.appendChild(circle);
      }

      if (showText) {
        const text = svgEl("text", {
          x: pt.x, y: pt.y + 4, "text-anchor": "middle", "font-size": isAndNode ? 9 : belief ? 9.5 : 10.5, "font-weight": 700,
          "font-family": "var(--font-mono)", fill: textFill,
        });
        text.textContent = adv
          ? (n.pruned ? "✂" : n.adv_value !== null && n.adv_value !== undefined ? String(n.adv_value) : `#${n.id}`)
          : isAndNode
          ? `AND`
          : belief
          ? `|b|=${n.belief_size ?? (n.state && n.state.count) ?? "?"}`
          : isDupNow(n)
          ? `#${n.id}✕`
          : `#${n.id}`;
        if (isSuperseded(n)) text.setAttribute("text-decoration", "line-through");
        g.appendChild(text);
        if (adv && tf.scale >= 0.5) {
          const gl = svgEl("text", { x: pt.x, y: pt.y + 28, "text-anchor": "middle", "font-size": 8, "font-family": "var(--font-mono)", fill: n.pruned ? "#e11d48" : "#64748b" });
          const pTxt = n.prob !== null && n.prob !== undefined && trace.algorithm === "expectimax" ? `${Math.round(n.prob * 100)}% ` : "";
          gl.textContent = n.pruned ? "cắt tỉa" : `${pTxt}${n.action || (n.state && n.state.label) || ""}`;
          g.appendChild(gl);
        } else if (isAndNode && tf.scale >= 0.5) {
          const gl = svgEl("text", { x: pt.x, y: pt.y + 25, "text-anchor": "middle", "font-size": 8.5, "font-family": "var(--font-mono)", fill: "#6d28d9" });
          gl.textContent = `${n.action || "SPLIT"}${n.outcome_total > 1 ? ` (×${n.outcome_total})` : ""}`;
          g.appendChild(gl);
        } else if (belief && tf.scale >= 0.5) {
          const gl = svgEl("text", { x: pt.x, y: pt.y + 26, "text-anchor": "middle", "font-size": 8, "font-family": "var(--font-mono)", fill: "#64748b" });
          gl.textContent = n.percept_text ? n.percept_text : `#${n.id}`;
          g.appendChild(gl);
        } else if ((costAware || local) && tf.scale >= 0.5) {
          const gl = svgEl("text", { x: pt.x, y: pt.y + 29, "text-anchor": "middle", "font-size": 8.5, "font-family": "var(--font-mono)", fill: "#64748b" });
          gl.textContent = local ? `v=${n.value}` : !inf ? `g=${n.path_cost}` : trace.algorithm === "greedy" ? `h=${n.h}` : `f=${n.f}`;
          g.appendChild(gl);
        }

        if (n.expanded_step !== null && n.expanded_step !== undefined && n.expanded_step <= stepIdx && ranks.has(n.id)) {
          g.appendChild(svgEl("circle", { cx: pt.x + 14, cy: pt.y - 14, r: 7.5, fill: "#0f172a" }));
          const rk = svgEl("text", { x: pt.x + 14, y: pt.y - 11, "text-anchor": "middle", "font-size": 8, "font-weight": 700, fill: "#ffffff" });
          rk.textContent = String(ranks.get(n.id));
          g.appendChild(rk);
        }
      }

      const title = svgEl("title");
      title.textContent = isDupNow(n)
        ? `Nút #${n.id} (BỊ CẮT - trùng #${n.duplicate_of} ở ${dupWhere(n.duplicate_reason)})`
        : `Nút #${n.id} | tầng ${n.depth} | ${n.action || "ROOT"}${costAware ? ` | g=${n.path_cost}` : ""}${inf ? ` | h=${n.h} | f=g+h=${n.f}` : ""}${ranks.has(n.id) && n.expanded_step <= stepIdx ? ` | mở rộng thứ ${ranks.get(n.id)}` : ""}${n.manhattan != null ? " | Manhattan=" + n.manhattan : ""}`;
      g.appendChild(title);
      gRoot.appendChild(g);
    }

    if (capped) {
      const note = svgEl("text", { x: 14, y: 20, "font-size": 11, fill: "#b45309" });
      note.textContent = `Cây có ${visibleNodes.length} nút (đang hiển thị ${MAX_TREE_NODES} nút đầu tiên để giữ tốc độ mượt).`;
      svg.appendChild(note);
    }
    return { bounds, transform: tf };
  }

  function renderSearchTree() {
    const svg = els.treeSvg;
    const trace = state.trace;
    if (!trace || !trace.steps.length || trace.compare) {
      svg.innerHTML = "";
      return;
    }
    const res = drawSearchTree(svg, trace, state.currentStep, {
      transform: state.treeAutoFit ? null : state.treeTransform,
      pinnedId: state.pinnedNodeId,
      showPruned: els.showPrunedToggle.checked,
      interactive: true,
    });
    state.treeBounds = res.bounds;
    if (state.treeAutoFit) state.treeTransform = res.transform;
  }

  function fitTreeToViewport() {
    state.treeAutoFit = true;
    renderSearchTree();
  }

  const VG = { cols: ["TT", "FT", "FF", "TF"], x0: 75, dx: 135, yA: 78, yB: 168, w: 84, h: 46 };
  const VG_ACTIONS = ["Trái", "Phải", "Hút bụi"];
  const VG_KEYS = [0, 1].flatMap((r) => VG.cols.map((c) => `${r}${c}`));
  const VG_COLORS = { gray: "#94a3b8", indigo: "#4f46e5", emerald: "#10b981", rose: "#f43f5e", sol: "#059669" };

  const vgKey = (st) => `${st.robot}${st.dirt[0] ? "T" : "F"}${st.dirt[1] ? "T" : "F"}`;
  function vgPos(key) {
    const col = VG.cols.indexOf(key.slice(1));
    return { x: VG.x0 + col * VG.dx, y: key[0] === "0" ? VG.yA : VG.yB };
  }
  function vgNext(key, action) {
    let r = Number(key[0]);
    let a = key[1] === "T";
    let b = key[2] === "T";
    if (action === "Trái") r = 0;
    else if (action === "Phải") r = 1;
    else if (r === 0) a = false;
    else b = false;
    return `${r}${a ? "T" : "F"}${b ? "T" : "F"}`;
  }

  function vgEdge(from, action) {
    const to = vgNext(from, action);
    const p1 = vgPos(from);
    const p2 = vgPos(to);
    const { w, h } = VG;
    if (action === "Phải") {
      const x = p1.x - 14;
      return { d: `M ${x} ${p1.y + h / 2} L ${x} ${p2.y - h / 2}`, lx: x - 5, ly: (p1.y + p2.y) / 2 + 3, anchor: "end", label: "Phải" };
    }
    if (action === "Trái") {
      const x = p1.x + 14;
      return { d: `M ${x} ${p1.y - h / 2} L ${x} ${p2.y + h / 2}`, lx: x + 5, ly: (p1.y + p2.y) / 2 + 3, anchor: "start", label: "Trái" };
    }
    if (Math.abs(p1.x - p2.x) <= VG.dx + 1) {
      const sign = p2.x > p1.x ? 1 : -1;
      return { d: `M ${p1.x + (sign * w) / 2} ${p1.y} L ${p2.x - (sign * w) / 2} ${p2.y}`, lx: (p1.x + p2.x) / 2, ly: p1.y - 7, anchor: "middle", label: "🧹" };
    }
    const down = key0(from) === "1";
    const y0 = p1.y + (down ? h / 2 : -h / 2);
    const bow = down ? 48 : -48;
    return { d: `M ${p1.x} ${y0} C ${p1.x} ${y0 + bow}, ${p2.x} ${y0 + bow}, ${p2.x} ${y0}`, lx: (p1.x + p2.x) / 2, ly: y0 + (down ? 38 : -32), anchor: "middle", label: "🧹" };
  }
  const key0 = (key) => key[0];

  function drawVacuumGraph(svg, trace, stepIdx) {
    svg.innerHTML = "";
    svg.setAttribute("viewBox", "0 0 560 240");
    const step = trace.steps[stepIdx];
    const nodes = trace.nodes;
    const ev = step.event_type;
    const isBeliefTrace = Boolean(trace.belief_search);
    if (isBeliefTrace) {
      const curNode = step.cur_id !== null && step.cur_id !== undefined ? nodes[step.cur_id] : null;
      const candNode = step.candidate_id !== null && step.candidate_id !== undefined && CHILD_EVENTS.has(ev) ? nodes[step.candidate_id] : null;
      const curKeys = new Set(curNode && isBeliefState(curNode.state) ? curNode.state.states.map(vgKey) : []);
      const candKeys = new Set(candNode && isBeliefState(candNode.state) ? candNode.state.states.map(vgKey) : []);
      for (const [row, y, label] of [[0, VG.yA, "Robot ở A"], [1, VG.yB, "Robot ở B"]]) {
        svg.appendChild(svgEl("rect", { x: 2, y: y - 42, width: 556, height: 84, rx: 10, fill: row === 0 ? "#f8fafc" : "#f1f5f9" }));
        const t = svgEl("text", { x: 13, y, "text-anchor": "middle", "font-size": 10, fill: "#94a3b8", "font-weight": 700, transform: `rotate(-90 13 ${y})` });
        t.textContent = label;
        svg.appendChild(t);
      }
      const hdr = svgEl("text", { x: 548, y: 15, "text-anchor": "end", "font-size": 10.5, "font-weight": 700, fill: "#4f46e5" });
      hdr.textContent = `Đang tin có thể ở: ${curKeys.size} / 8 trạng thái`;
      svg.appendChild(hdr);
      for (const key of VG_KEYS) {
        const pt = vgPos(key);
        const robot = Number(key[0]);
        const dirty = [key[1] === "T", key[2] === "T"];
        const isGoal = !dirty[0] && !dirty[1];
        const inCur = curKeys.has(key);
        const inCand = candKeys.has(key);
        let fill = "#ffffff";
        let stroke = "#cbd5e1";
        let sw = 1.4;
        let opacity = inCur || inCand ? 1 : 0.35;
        if (inCand) { fill = "#ecfdf5"; stroke = "#10b981"; sw = 2.6; }
        if (inCur) { fill = "#eef2ff"; stroke = "#4f46e5"; sw = 3.2; }
        const g = svgEl("g", { opacity: String(opacity) });
        if (isGoal) g.appendChild(svgEl("rect", { x: pt.x - VG.w / 2 - 4, y: pt.y - VG.h / 2 - 4, width: VG.w + 8, height: VG.h + 8, rx: 11, fill: "none", stroke: "#10b981", "stroke-width": 1.6, "stroke-dasharray": "4 3" }));
        g.appendChild(svgEl("rect", { x: pt.x - VG.w / 2, y: pt.y - VG.h / 2, width: VG.w, height: VG.h, rx: 8, fill, stroke, "stroke-width": sw }));
        [0, 1].forEach((i) => {
          const cx = pt.x - VG.w / 2 + 4 + i * 38;
          const cy = pt.y - VG.h / 2 + 4;
          g.appendChild(svgEl("rect", { x: cx, y: cy, width: 36, height: VG.h - 8, rx: 5, fill: dirty[i] ? "#fdf6e7" : "#ecfdf5", stroke: dirty[i] ? "#d4a76a" : "#a7f3d0" }));
          const nm = svgEl("text", { x: cx + 3, y: cy + 9, "font-size": 8, fill: "#94a3b8", "font-weight": 700 });
          nm.textContent = i === 0 ? "A" : "B";
          g.appendChild(nm);
          if (robot === i) {
            const r = svgEl("text", { x: cx + 5, y: cy + 29, "font-size": 15 });
            r.textContent = "🤖";
            g.appendChild(r);
          }
          const d = svgEl("text", { x: cx + (robot === i ? 22 : 12), y: cy + 28, "font-size": 13 });
          d.textContent = dirty[i] ? "🟤" : "✨";
          g.appendChild(d);
        });
        svg.appendChild(g);
      }
      return;
    }
    const keyOf = (id) => vgKey(nodes[id].state);
    const exploredKeys = new Set(step.explored_ids.map(keyOf));
    const frontierKeys = new Set(step.frontier_ids.map(keyOf));
    const curKey = step.cur_id !== null && step.cur_id !== undefined ? keyOf(step.cur_id) : null;

    const childShown = step.candidate_id !== null && step.candidate_id !== undefined && CHILD_EVENTS.has(ev);
    let active = null;
    if (childShown) {
      const cand = nodes[step.candidate_id];
      const from = keyOf(cand.parent_id);
      const tone =
        ev.startsWith("skip") || ev === "not_better"
          ? "rose"
          : ["enqueue", "goal_early", "replace", "better"].includes(ev)
          ? "emerald"
          : "indigo";
      active = { from, action: cand.action, to: keyOf(cand.id), tone };
    }
    const candKey = active ? active.to : null;

    const solEdges = new Set();
    const sol = step.solution_ids || [];
    for (let i = 1; i < sol.length; i++) solEdges.add(`${keyOf(sol[i - 1])}|${nodes[sol[i]].action}`);

    const counts = {};
    const minRank = {};
    const ranks = expandRanks(trace);
    for (const n of nodes) {
      if (n.created_step > stepIdx) continue;
      const k = vgKey(n.state);
      counts[k] = (counts[k] || 0) + 1;
      if (n.expanded_step !== null && n.expanded_step !== undefined && n.expanded_step <= stepIdx) {
        minRank[k] = Math.min(minRank[k] ?? Infinity, ranks.get(n.id));
      }
    }

    const defs = svgEl("defs");
    for (const [name, color] of Object.entries(VG_COLORS)) {
      const m = svgEl("marker", { id: `vgm-${name}`, viewBox: "0 0 10 10", refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: "auto-start-reverse" });
      m.appendChild(svgEl("path", { d: "M 0 0 L 10 5 L 0 10 z", fill: color }));
      defs.appendChild(m);
    }
    svg.appendChild(defs);

    for (const [row, y, label] of [[0, VG.yA, "Robot ở A"], [1, VG.yB, "Robot ở B"]]) {
      svg.appendChild(svgEl("rect", { x: 2, y: y - 42, width: 556, height: 84, rx: 10, fill: row === 0 ? "#f8fafc" : "#f1f5f9" }));
      const t = svgEl("text", { x: 13, y, "text-anchor": "middle", "font-size": 10, fill: "#94a3b8", "font-weight": 700, transform: `rotate(-90 13 ${y})` });
      t.textContent = label;
      svg.appendChild(t);
    }

    for (const key of VG_KEYS) {
      for (const action of VG_ACTIONS) {
        if (vgNext(key, action) === key) continue;
        const e = vgEdge(key, action);
        const isSol = solEdges.has(`${key}|${action}`);
        const isActive = active && active.from === key && active.action === action;
        const color = isSol ? "sol" : isActive ? active.tone : "gray";
        const path = svgEl("path", {
          d: e.d, fill: "none", stroke: VG_COLORS[color],
          "stroke-width": isSol ? 3.5 : isActive ? 3 : 1.5,
          "marker-end": `url(#vgm-${color})`,
        });
        if (isActive && active.tone === "rose") path.setAttribute("stroke-dasharray", "5 3");
        svg.appendChild(path);
        const lbl = svgEl("text", { x: e.lx, y: e.ly, "text-anchor": e.anchor, "font-size": e.label === "🧹" ? 12 : 9, fill: VG_COLORS[color === "gray" ? "gray" : color], "font-weight": isActive || isSol ? 700 : 400 });
        lbl.textContent = e.label;
        svg.appendChild(lbl);
      }
    }

    for (const key of VG_KEYS) {
      const loops = VG_ACTIONS.filter((a) => vgNext(key, a) === key);
      if (!loops.length) continue;
      const pt = vgPos(key);
      const up = key[0] === "0";
      const y = pt.y + (up ? -VG.h / 2 - 10 : VG.h / 2 + 12);
      const hot = active && active.from === key && active.to === key;
      const txt = `↺ ${loops.map((a) => (a === "Trái" ? "←" : a === "Phải" ? "→" : "🧹")).join(" ")}`;
      svg.appendChild(svgEl("rect", { x: pt.x - 29, y: y - 10, width: 58, height: 16, rx: 8, fill: hot ? "#ffe4e6" : "#ffffff", stroke: hot ? "#f43f5e" : "#cbd5e1" }));
      const t = svgEl("text", { x: pt.x, y: y + 2, "text-anchor": "middle", "font-size": 10, fill: hot ? "#be123c" : "#64748b", "font-weight": hot ? 700 : 400 });
      t.textContent = txt;
      svg.appendChild(t);
    }

    for (const key of VG_KEYS) {
      const pt = vgPos(key);
      const robot = Number(key[0]);
      const dirty = [key[1] === "T", key[2] === "T"];
      const isGoal = !dirty[0] && !dirty[1];
      let fill = "#ffffff";
      let stroke = "#cbd5e1";
      let sw = 1.6;
      if (exploredKeys.has(key)) { fill = "#f0f9ff"; stroke = "#0ea5e9"; }
      else if (frontierKeys.has(key)) { fill = "#fffbeb"; stroke = "#f59e0b"; }
      if (candKey === key) { stroke = VG_COLORS[active.tone]; sw = 3; }
      if (curKey === key) { stroke = "#4f46e5"; fill = "#eef2ff"; sw = 3.4; }

      const g = svgEl("g");
      if (isGoal) g.appendChild(svgEl("rect", { x: pt.x - VG.w / 2 - 4, y: pt.y - VG.h / 2 - 4, width: VG.w + 8, height: VG.h + 8, rx: 11, fill: "none", stroke: "#10b981", "stroke-width": 1.4, "stroke-dasharray": "4 3" }));
      g.appendChild(svgEl("rect", { x: pt.x - VG.w / 2, y: pt.y - VG.h / 2, width: VG.w, height: VG.h, rx: 8, fill, stroke, "stroke-width": sw }));
      [0, 1].forEach((i) => {
        const cx = pt.x - VG.w / 2 + 4 + i * 38;
        const cy = pt.y - VG.h / 2 + 4;
        g.appendChild(svgEl("rect", { x: cx, y: cy, width: 36, height: VG.h - 8, rx: 5, fill: dirty[i] ? "#fdf6e7" : "#ecfdf5", stroke: dirty[i] ? "#d4a76a" : "#a7f3d0" }));
        const nm = svgEl("text", { x: cx + 3, y: cy + 9, "font-size": 8, fill: "#94a3b8", "font-weight": 700 });
        nm.textContent = i === 0 ? "A" : "B";
        g.appendChild(nm);
        if (robot === i) {
          const r = svgEl("text", { x: cx + 5, y: cy + 29, "font-size": 15 });
          r.textContent = "🤖";
          g.appendChild(r);
        }
        const d = svgEl("text", { x: cx + (robot === i ? 22 : 12), y: cy + 28, "font-size": 13 });
        d.textContent = dirty[i] ? "🟤" : "✨";
        g.appendChild(d);
      });
      if (isGoal) {
        const flag = svgEl("text", { x: pt.x + VG.w / 2 - 2, y: pt.y + VG.h / 2 + 14, "text-anchor": "end", "font-size": 11 });
        flag.textContent = "🎯";
        g.appendChild(flag);
      }
      if ((counts[key] || 0) > 1) {
        g.appendChild(svgEl("rect", { x: pt.x - VG.w / 2 - 4, y: pt.y - VG.h / 2 - 8, width: 26, height: 15, rx: 7, fill: "#64748b" }));
        const c = svgEl("text", { x: pt.x - VG.w / 2 + 9, y: pt.y - VG.h / 2 + 3, "text-anchor": "middle", "font-size": 9, "font-weight": 700, fill: "#ffffff" });
        c.textContent = `×${counts[key]}`;
        g.appendChild(c);
      }
      if (minRank[key] !== undefined) {
        g.appendChild(svgEl("circle", { cx: pt.x + VG.w / 2, cy: pt.y - VG.h / 2, r: 8, fill: "#0f172a" }));
        const rk = svgEl("text", { x: pt.x + VG.w / 2, y: pt.y - VG.h / 2 + 3, "text-anchor": "middle", "font-size": 8.5, "font-weight": 700, fill: "#ffffff" });
        rk.textContent = String(minRank[key]);
        g.appendChild(rk);
      }
      const title = svgEl("title");
      title.textContent = `Robot ở ${robot === 0 ? "A" : "B"} · phòng A ${dirty[0] ? "bẩn" : "sạch"} · phòng B ${dirty[1] ? "bẩn" : "sạch"}${counts[key] ? ` · ${counts[key]} nút trong cây` : ""}`;
      g.appendChild(title);
      svg.appendChild(g);
    }
  }

  function renderMemoryChart() {
    const svg = els.memoryChartSvg;
    svg.innerHTML = "";
    if (!state.trace || !state.trace.steps.length) return;

    const steps = state.trace.steps;
    const W = 640;
    const H = 210;
    const padL = 42;
    const padR = 16;
    const padT = 16;
    const padB = 26;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;

    let maxVal = 1;
    for (const s of steps) {
      maxVal = Math.max(maxVal, s.metrics.frontier_size, s.metrics.explored_size);
    }

    const NS = "http://www.w3.org/2000/svg";
    const xOf = (i) => padL + (steps.length <= 1 ? 0 : (i / (steps.length - 1)) * plotW);
    const yOf = (v) => padT + plotH - (v / maxVal) * plotH;

    for (let g = 0; g <= 4; g++) {
      const v = Math.round((maxVal * g) / 4);
      const y = yOf(v);
      const line = document.createElementNS(NS, "line");
      line.setAttribute("x1", String(padL));
      line.setAttribute("x2", String(W - padR));
      line.setAttribute("y1", String(y));
      line.setAttribute("y2", String(y));
      line.setAttribute("stroke", "#e2e8f0");
      svg.appendChild(line);

      const lbl = document.createElementNS(NS, "text");
      lbl.setAttribute("x", String(padL - 6));
      lbl.setAttribute("y", String(y + 3));
      lbl.setAttribute("text-anchor", "end");
      lbl.setAttribute("font-size", "10");
      lbl.setAttribute("font-family", "var(--font-mono)");
      lbl.setAttribute("fill", "#64748b");
      lbl.textContent = String(v);
      svg.appendChild(lbl);
    }

    const frontierPts = steps.map((s, i) => `${xOf(i).toFixed(1)},${yOf(s.metrics.frontier_size).toFixed(1)}`).join(" ");
    const exploredPts = steps.map((s, i) => `${xOf(i).toFixed(1)},${yOf(s.metrics.explored_size).toFixed(1)}`).join(" ");

    const pExp = document.createElementNS(NS, "polyline");
    pExp.setAttribute("fill", "none");
    pExp.setAttribute("stroke", "#0ea5e9");
    pExp.setAttribute("stroke-width", "2.2");
    pExp.setAttribute("points", exploredPts);
    svg.appendChild(pExp);

    const pFr = document.createElementNS(NS, "polyline");
    pFr.setAttribute("fill", "none");
    pFr.setAttribute("stroke", "#f59e0b");
    pFr.setAttribute("stroke-width", "2.2");
    pFr.setAttribute("points", frontierPts);
    svg.appendChild(pFr);

    const curX = xOf(state.currentStep);
    const curMetrics = steps[state.currentStep].metrics;
    const cursor = document.createElementNS(NS, "line");
    cursor.setAttribute("x1", String(curX));
    cursor.setAttribute("x2", String(curX));
    cursor.setAttribute("y1", String(padT));
    cursor.setAttribute("y2", String(padT + plotH));
    cursor.setAttribute("stroke", "#4f46e5");
    cursor.setAttribute("stroke-width", "1.5");
    cursor.setAttribute("stroke-dasharray", "3 2");
    svg.appendChild(cursor);

    for (const [val, color] of [
      [curMetrics.frontier_size, "#f59e0b"],
      [curMetrics.explored_size, "#0ea5e9"],
    ]) {
      const dot = document.createElementNS(NS, "circle");
      dot.setAttribute("cx", String(curX));
      dot.setAttribute("cy", String(yOf(val)));
      dot.setAttribute("r", "4");
      dot.setAttribute("fill", color);
      dot.setAttribute("stroke", "#ffffff");
      dot.setAttribute("stroke-width", "1.5");
      svg.appendChild(dot);
    }

    const xAxisLbl = document.createElementNS(NS, "text");
    xAxisLbl.setAttribute("x", String(W / 2));
    xAxisLbl.setAttribute("y", String(H - 6));
    xAxisLbl.setAttribute("text-anchor", "middle");
    xAxisLbl.setAttribute("font-size", "10");
    xAxisLbl.setAttribute("fill", "#64748b");
    xAxisLbl.textContent = `Bước ${state.currentStep} / ${steps.length - 1} (click lên biểu đồ để nhảy bước)`;
    svg.appendChild(xAxisLbl);
  }

  function renderSolutionStrip() {
    if (!state.trace || !state.trace.solution_ids || isAndOr(state.trace.algorithm)) {
      els.solutionStripCard.classList.add("hidden");
      return;
    }
    els.solutionStripCard.classList.remove("hidden");
    els.solutionStrip.innerHTML = "";
    const solIds = state.trace.solution_ids;
    solIds.forEach((id, idx) => {
      const node = state.trace.nodes[id];
      const card = document.createElement("div");
      card.className = "node-card" + (idx === solIds.length - 1 ? " card-new" : "");
      card.tabIndex = 0;

      const top = document.createElement("div");
      top.className = "node-card-top";
      top.innerHTML = `<span>B${idx}${idx === solIds.length - 1 ? " (GOAL)" : ""}</span><span>#${id}</span>`;
      const mini = buildMiniBoard(node.state);
      const foot = document.createElement("div");
      foot.className = "node-card-foot";
      foot.textContent = node.action ? `${MOVE_ARROWS[node.action]} ${node.action} · g${node.path_cost}` : "Xuất phát";

      card.append(top, mini, foot);
      card.addEventListener("click", () => {
        stopPlayback();
        state.currentStep = node.resolved_step ?? node.created_step;
        selectPinnedNode(id);
        renderStep();
      });
      els.solutionStrip.appendChild(card);
    });
  }

  const FOCUS_ZONES = {
    init_root: ["cur"],
    check_root: ["cur"],
    init: ["frontier"],
    init_explored: ["explored"],
    init_best: [],
    check_stale: ["frontier", "cur"],
    skip_stale: ["frontier", "cur"],
    dup_frontier: ["check", "child", "frontier"],
    better: ["check", "child", "frontier"],
    not_better: ["check", "child", "frontier"],
    replace: ["frontier", "child"],
    update_best: ["check", "child"],
    dequeue: ["frontier", "cur"],
    check_late: ["cur"],
    explore: ["explored", "cur"],
    gen_child: ["child"],
    check_pass: ["check", "child"],
    skip_explored: ["check", "child", "explored"],
    skip_frontier: ["check", "child", "frontier"],
    check_goal: ["check", "child"],
    enqueue: ["frontier", "child"],
    goal_early: ["check", "child"],
    goal_late: ["cur"],
    goal_init: ["cur"],
    limit_reached: [],
    failure: [],
    ids_iter: ["frontier", "cur"],
    init_seen: ["seen"],
    leave_seen: ["seen", "cur"],
    update_seen: ["seen", "child"],
    skip_seen: ["check", "child", "seen"],
    shorter: ["check", "child", "explored"],
    ids_call: [],
    limit_ok: ["check", "cur"],
    init_cutoff: ["cur"],
    cutoff: ["check", "cur"],
    skip_cycle: ["check", "child"],
    got_cutoff: ["frontier", "child"],
    got_failure: ["frontier", "child"],
    unwind: ["frontier", "child"],
    return_end: ["frontier", "cur"],
    ids_next: ["explored"],
    ids_done: ["cur"],
    cutoff_result: [],
    init_reached: ["seen"],
    update_reached: ["seen", "child"],
    skip_reached: ["check", "child", "seen"],
    cheaper: ["check", "child", "seen"],
    init_succ: ["rbfs"],
    add_succ: ["rbfs", "child"],
    set_f: ["rbfs", "child"],
    pick_best: ["rbfs", "child"],
    get_alt: ["rbfs", "child"],
    backup: ["rbfs", "check", "frontier"],
    dead_end: ["rbfs", "check", "frontier"],
    update_f: ["rbfs", "frontier"],
    hc_better: ["local", "check", "child"],
    hc_set_best: ["local", "child"],
    hc_not_better: ["local", "check", "child"],
    hc_improve: ["local", "check", "child"],
    hc_move: ["frontier", "cur", "explored"],
    hc_local_max: ["local", "check", "cur"],
    sa_temp: ["local", "cur"],
    sa_cooled: ["local", "cur"],
    sa_delta: ["local", "check", "child"],
    sa_accept: ["frontier", "cur", "local"],
    sa_accept_worse: ["frontier", "cur", "local", "check"],
    sa_reject: ["local", "check", "child"],
    beam_init: ["frontier", "local"],
    beam_round: ["frontier", "local"],
    beam_select: ["frontier", "local", "explored"],
    ao_or_call: ["frontier", "cur"],
    ao_goal: ["cur", "check", "andor"],
    ao_try_action: ["cur", "andor", "child"],
    ao_or_solved: ["frontier", "cur", "andor"],
    ao_or_fail: ["frontier", "cur"],
    ao_and_call: ["frontier", "andor"],
    ao_and_branch: ["andor", "child"],
    ao_and_fail: ["andor", "check", "frontier"],
    ao_and_solved: ["andor", "frontier"],
    belief_shrink: ["belief", "child", "frontier"],
    po_propagate: ["belief", "frontier"],
    csp_select: ["csp", "cur"],
    csp_conflict: ["csp", "check"],
    csp_assign: ["csp", "frontier", "cur"],
    csp_prune: ["csp", "check"],
    csp_arc: ["csp"],
    csp_wipeout: ["csp", "check"],
    csp_undo: ["csp", "frontier", "explored"],
    csp_backtrack: ["csp", "frontier", "check"],
    adv_call: ["adv", "frontier", "cur"],
    adv_leaf: ["adv", "cur"],
    adv_update: ["adv", "cur", "child"],
    adv_prune: ["adv", "check"],
    adv_return: ["adv", "frontier", "explored"],
  };

  const ROOT_EVENTS = new Set([
    "init_root", "check_root", "init", "init_explored", "init_best", "ids_iter", "init_seen", "ids_call", "init_reached",
  ]);
  const CHILD_EVENTS = new Set([
    "gen_child", "check_pass", "check_goal", "skip_explored", "skip_frontier", "enqueue", "goal_early",
    "dup_frontier", "better", "not_better", "replace", "update_best", "skip_cycle", "got_cutoff", "got_failure",
    "unwind", "skip_seen", "shorter", "update_seen", "skip_reached", "cheaper", "update_reached", "add_succ", "set_f",
    "pick_best", "get_alt", "backup", "limit_ok", "update_f", "dead_end",
    "hc_better", "hc_set_best", "hc_not_better", "hc_improve", "sa_delta", "sa_reject",
    "ao_try_action", "ao_and_branch", "ao_and_fail",
    "belief_shrink",
  ]);

  function applyFocus(eventType) {
    const zones = new Set(FOCUS_ZONES[eventType] || []);
    if (zones.size && isCsp(state.algorithm)) zones.add("csp");
    if (zones.size && isAdv(state.algorithm)) zones.add("adv");
    document.querySelectorAll("[data-zone]").forEach((el) => {
      el.classList.toggle("zone-focus", zones.has(el.dataset.zone));
    });
    els.stage.classList.toggle("has-focus", zones.size > 0);
  }

  const CHECK_ICONS = { idle: "·", pass: "✓", fail: "✗", hit: "🎯", skipped: "–" };
  const CHECK_DEFAULT_HTML = {
    explored: "<code>child</code> đã có trong <code>explored</code> ?",
    frontier: "<code>child</code> đã có trong <code>frontier</code> ?",
    goal: "<code>child</code> là <b>đích</b> ?",
  };
  const CHECK_UCS_HTML = {
    ucs: {
      explored: "<code>child</code> đã có trong <code>explored</code> ?",
      frontier: "<code>child</code> đã có trong <code>frontier</code> ?",
      goal: "nếu đã có: <code>g(child)</code> &lt; <code>g</code> của nút cũ ?",
    },
    ucs_fast: {
      explored: "<code>child</code> đã có trong <code>explored</code> ?",
      frontier: "<code>child</code> mới, hoặc <code>g(child)</code> &lt; <code>best_cost</code> ?",
      goal: "",
    },
  };
  const CHECK_REC_HTML = {
    explored: "<code>is_goal(node)</code> ?",
    frontier: "<code>limit == 0</code> ?",
    goal: "<code>is_cycle(child)</code> ? (trùng một tổ tiên)",
  };
  const CHECK_ANSWERS = {
    default: { explored: ["KHÔNG", "CÓ"], frontier: ["KHÔNG", "CÓ"], goal: ["KHÔNG", "CÓ"] },
    ucs: { explored: ["KHÔNG", "CÓ"], frontier: ["KHÔNG", "CÓ"], goal: ["CÓ", "KHÔNG"] },
    ucs_fast: { explored: ["KHÔNG", "CÓ"], frontier: ["CÓ", "KHÔNG"], goal: ["KHÔNG", "CÓ"] },
    rec: { explored: ["KHÔNG", "CÓ"], frontier: ["KHÔNG", "CÓ"], goal: ["KHÔNG", "CÓ"] },
  };

  function setCheckRow(el, status, html, answers) {
    el.dataset.state = status === "hit" ? "pass" : status;
    el.querySelector(".check-icon").textContent = CHECK_ICONS[status];
    el.querySelector(".check-text").innerHTML = html;
    const chip = el.querySelector(".check-answer");
    if (!chip) return;
    // answers là cặp [đạt, hỏng] hoặc một chuỗi ghi sẵn câu trả lời của đúng bước này
    chip.textContent =
      typeof answers === "string" && answers
        ? answers
        : status === "pass" ? answers[0] : status === "fail" ? answers[1] : status === "hit" ? "CÓ" : status === "skipped" ? "bỏ qua" : "—";
  }

  function renderChecklistRec(step, cfg) {
    els.chkExplored.classList.remove("hidden");
    els.chkFrontier.classList.remove("hidden");
    els.chkGoal.classList.toggle("hidden", !cfg.graph_search);
    const st = { explored: "idle", frontier: "idle", goal: "idle" };
    let verdict = null;
    const wait = (text) => ({ cls: "verdict-wait", text });
    const bad = (text, soi) => ({ cls: "verdict-bad", text, soi });
    const good = (text) => ({ cls: "verdict-good", text });
    const inCall = () => {
      st.explored = "pass";
      st.frontier = "pass";
    };
    switch (step.event_type) {
      case "ids_iter":
        verdict = wait("Vòng lặp mới: bắt đầu lại từ nút gốc");
        break;
      case "dequeue":
        verdict = wait("Vừa vào lời gọi mới — sắp kiểm tra đích và limit…");
        break;
      case "check_late":
        st.explored = "pass";
        verdict = wait("Chưa phải đích → xét limit");
        break;
      case "goal_late":
        st.explored = "hit";
        verdict = good("is_goal(node) đúng — tìm thấy lời giải!");
        break;
      case "cutoff":
        st.explored = "pass";
        st.frontier = "fail";
        verdict = wait("limit = 0 → return cutoff (hết lượt đi sâu)");
        break;
      case "limit_ok":
      case "init_cutoff":
        inCall();
        verdict = wait("limit > 0 → mở rộng nút này");
        break;
      case "gen_child":
        inCall();
        verdict = wait("Vừa sinh nút con — sắp kiểm tra chu trình…");
        break;
      case "check_pass":
        inCall();
        st.goal = "pass";
        verdict = wait("Không trùng tổ tiên → gọi đệ quy với limit - 1");
        break;
      case "skip_cycle":
        inCall();
        st.goal = "fail";
        verdict = bad("✗ BỎ QUA nút con (chu trình)", step.collision_id);
        break;
      case "got_cutoff":
        inCall();
        st.goal = "pass";
        verdict = wait("Con trả về cutoff → ghi nhớ cutoff_occurred");
        break;
      case "got_failure":
        inCall();
        st.goal = "pass";
        verdict = wait("Con trả về failure → thử nước kế tiếp");
        break;
      case "unwind":
        inCall();
        st.goal = "pass";
        verdict = good("Con trả về lời giải → chuyển lên trên");
        break;
      case "return_end":
        inCall();
        verdict = wait("Hết các nước đi → return cutoff hoặc failure");
        break;
      case "ids_next":
        verdict = wait("cutoff → IDS tăng giới hạn rồi lặp lại");
        break;
      case "ids_done":
        verdict = good("IDS trả về lời giải");
        break;
      case "cutoff_result":
        verdict = wait("DLS trả về cutoff: chưa kết luận");
        break;
      default:
        break;
    }
    setCheckRow(els.chkExplored, st.explored, CHECK_REC_HTML.explored, CHECK_ANSWERS.rec.explored);
    setCheckRow(els.chkFrontier, st.frontier, CHECK_REC_HTML.frontier, CHECK_ANSWERS.rec.frontier);
    setCheckRow(els.chkGoal, st.goal, CHECK_REC_HTML.goal, CHECK_ANSWERS.rec.goal);
    renderVerdict(verdict, true);
  }

  const CHECK_IT_HTML = {
    pop: [
      "<code>cur_node</code> là <b>đích</b> ?",
      "<code>cur_node.depth == limit</code> ? (chạm giới hạn)",
      "",
    ],
    child: [
      "<code>child</code> đã có trong <code>explored</code> ở tầng ≤ ?",
      "<code>child</code> đã có trong <code>seen</code> ở tầng ≤ ?",
      "",
    ],
  };
  const IT_CHILD_EVENTS = new Set(["gen_child", "check_pass", "shorter", "skip_explored", "skip_seen", "update_seen", "enqueue"]);
  const NO_NO = ["KHÔNG", "CÓ"];

  function renderChecklistIt(step, cfg) {
    const graph = cfg.graph_search;
    const phase = IT_CHILD_EVENTS.has(step.event_type) ? "child" : "pop";
    const st = ["idle", "idle", "idle"];
    let verdict = null;
    const wait = (text) => ({ cls: "verdict-wait", text });
    const bad = (text, soi) => ({ cls: "verdict-bad", text, soi });
    const good = (text) => ({ cls: "verdict-good", text });

    switch (step.event_type) {
      case "ids_iter":
      case "ids_call":
        verdict = wait("Vòng lặp mới: frontier, explored, seen bắt đầu lại từ rỗng");
        break;
      case "dequeue":
        verdict = wait("Vừa pop — sắp kiểm tra đích và giới hạn…");
        break;
      case "leave_seen":
        verdict = wait("Nút đã rời frontier nên bị xóa khỏi seen");
        break;
      case "check_late":
        st[0] = "pass";
        verdict = wait(graph ? "Chưa phải đích → ghi explored rồi xét giới hạn" : "Chưa phải đích → xét giới hạn");
        break;
      case "goal_late":
        st[0] = "hit";
        verdict = good("is_goal(cur_node) đúng — tìm thấy lời giải!");
        break;
      case "explore":
        st[0] = "pass";
        verdict = wait("Đã ghi explored — sắp xét giới hạn");
        break;
      case "cutoff":
        st[0] = "pass";
        st[1] = "fail";
        verdict = wait("tầng = limit → ghi cutoff_occurred, KHÔNG mở rộng");
        break;
      case "limit_ok":
        st[0] = "pass";
        st[1] = "pass";
        verdict = wait("tầng < limit → mở rộng nút này");
        break;
      case "gen_child":
        verdict = wait(graph ? "Vừa sinh nút con — sắp kiểm tra explored rồi seen…" : "Vừa sinh nút con (Tree Search: không kiểm tra trùng)");
        break;
      case "skip_explored":
        st[0] = "fail";
        st[1] = "skipped";
        verdict = bad("✗ BỎ QUA nút con (đã xét xong ở tầng ≤)", step.collision_id);
        break;
      case "shorter":
        st[0] = "pass";
        verdict = wait("Có trong explored nhưng ở tầng SÂU hơn → đường này ngắn hơn, nhận lại");
        break;
      case "check_pass":
        if (step.code_tag === "check_explored") {
          st[0] = "pass";
          verdict = wait("Chưa có trong explored → kiểm tra seen");
        } else {
          st[0] = "pass";
          st[1] = "pass";
          verdict = wait("Chưa có trong seen → ghi seen rồi push");
        }
        break;
      case "skip_seen":
        st[0] = "pass";
        st[1] = "fail";
        verdict = bad("✗ BỎ QUA nút con (đang chờ ở tầng ≤)", step.collision_id);
        break;
      case "update_seen":
        st[0] = "pass";
        st[1] = "pass";
        verdict = wait("Đã ghi seen — sắp push nút con");
        break;
      case "enqueue":
        if (graph) {
          st[0] = "pass";
          st[1] = "pass";
        }
        verdict = good("✓ ĐÃ PUSH lên đỉnh ngăn xếp");
        break;
      case "return_end":
        verdict = wait("Frontier rỗng → trả về cutoff hoặc failure");
        break;
      case "ids_next":
        verdict = wait("cutoff → IDS tăng giới hạn rồi lặp lại");
        break;
      case "ids_done":
        verdict = good("IDS trả về lời giải");
        break;
      case "cutoff_result":
        verdict = wait("DLS trả về cutoff: chưa kết luận");
        break;
      default:
        break;
    }

    const rows = [els.chkExplored, els.chkFrontier, els.chkGoal];
    rows.forEach((row, i) => {
      const hidden = i === 2 || (phase === "child" && !graph);
      row.classList.toggle("hidden", hidden);
      setCheckRow(row, st[i], CHECK_IT_HTML[phase][i], NO_NO);
    });
    renderVerdict(verdict, true);
  }

  function renderVerdict(verdict, ucsLike) {
    els.checkVerdict.innerHTML = "";
    if (!verdict) return;
    const span = document.createElement("span");
    span.className = verdict.cls;
    span.textContent = verdict.text;
    els.checkVerdict.appendChild(span);
    if (verdict.soi !== undefined && verdict.soi !== null) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn btn-secondary btn-xs";
      btn.textContent = ucsLike ? `Soi nút #${verdict.soi}` : `Soi nút trùng #${verdict.soi}`;
      btn.addEventListener("click", () => selectPinnedNode(verdict.soi));
      els.checkVerdict.appendChild(btn);
    }
  }

  const BF_POP_EVENTS = new Set(["dequeue", "check_stale", "skip_stale", "check_late", "goal_late"]);
  const BF_CHILD_EVENTS = new Set(["gen_child", "check_pass", "skip_reached", "cheaper", "update_reached", "enqueue"]);

  // Hiện đúng số dòng của bảng kiểm tra: mỗi dòng {html, status}; các dòng dư bị ẩn.
  function applyCheckRows(rows) {
    [els.chkExplored, els.chkFrontier, els.chkGoal].forEach((row, i) => {
      const spec = rows[i];
      row.classList.toggle("hidden", !spec);
      if (spec) setCheckRow(row, spec.status, spec.html, NO_NO);
    });
  }

  function renderChecklistBF(step, cfg, algorithm) {
    const graph = cfg.graph_search;
    const astar = algorithm === "astar";
    const ev = step.event_type;
    const wait = (text) => ({ cls: "verdict-wait", text });
    const bad = (text, soi) => ({ cls: "verdict-bad", text, soi });
    const good = (text) => ({ cls: "verdict-good", text });
    let rows = [];
    let verdict = null;

    if (BF_CHILD_EVENTS.has(ev)) {
      if (!graph) {
        verdict =
          ev === "enqueue"
            ? good(`✓ ĐÃ THÊM vào hàng đợi ưu tiên (xếp theo ${astar ? "f = g + h" : "h"})`)
            : wait("Tree Search: không có reached, nút con nào cũng được thêm vào hàng đợi");
      } else {
        const inReached = { html: "<code>child.state</code> đã có trong <code>reached</code> ?", status: "idle" };
        const notCheaper = { html: "<code>reached[child]</code> ≤ <code>child.g</code> ? (đường mới không rẻ hơn)", status: "idle" };
        const replaced = step.candidate_id !== null && state.trace.nodes[step.candidate_id].replaces !== null
          && state.trace.nodes[step.candidate_id].replaces !== undefined;
        switch (ev) {
          case "gen_child":
            verdict = wait("Vừa sinh nút con — sắp kiểm tra reached…");
            break;
          case "check_pass":
            inReached.status = "pass";
            verdict = wait("Trạng thái MỚI (chưa có trong reached) → ghi reached rồi thêm vào");
            break;
          case "skip_reached":
            inReached.status = "fail";
            notCheaper.status = astar ? "fail" : "skipped";
            verdict = bad(astar ? "✗ BỎ QUA nút con (reached đã có g ≤)" : "✗ BỎ QUA nút con (trạng thái đã được sinh)", step.collision_id);
            break;
          case "cheaper":
            inReached.status = "fail";
            notCheaper.status = "pass";
            verdict = wait("Đã có trong reached nhưng đường này RẺ hơn → nhận lại, ghi đè reached");
            break;
          case "update_reached":
            inReached.status = replaced ? "fail" : "pass";
            notCheaper.status = astar ? (replaced ? "pass" : "skipped") : "skipped";
            verdict = wait("Đã ghi reached — sắp thêm nút con vào hàng đợi");
            break;
          case "enqueue":
            inReached.status = replaced ? "fail" : "pass";
            notCheaper.status = astar ? (replaced ? "pass" : "skipped") : "skipped";
            verdict = good("✓ ĐÃ THÊM vào hàng đợi ưu tiên (xếp theo " + (astar ? "f = g + h)" : "h)"));
            break;
          default:
            break;
        }
        rows = astar ? [inReached, notCheaper] : [inReached];
      }
    } else {
      const stale = { html: "<code>reached[cur_node.state]</code> &lt; <code>cur_node.g</code> ? (nút cũ)", status: "idle" };
      const isGoal = { html: "<code>cur_node</code> là <b>đích</b> ?", status: "idle" };
      switch (ev) {
        case "dequeue":
          verdict = wait(`Vừa pop nút có ${astar ? "f" : "h"} nhỏ nhất${astar && graph ? " — sắp kiểm tra nút cũ" : " — sắp kiểm tra đích"}…`);
          break;
        case "check_stale":
          stale.status = "pass";
          verdict = wait("Không phải nút cũ → kiểm tra đích");
          break;
        case "skip_stale":
          stale.status = "fail";
          isGoal.status = "skipped";
          verdict = bad("✗ NÚT CŨ → bỏ qua (continue)", step.collision_id);
          break;
        case "check_late":
          stale.status = "pass";
          isGoal.status = "pass";
          verdict = wait("Chưa phải đích → mở rộng nút này");
          break;
        case "goal_late":
          stale.status = "pass";
          isGoal.status = "hit";
          verdict = good("cur_node LÀ ĐÍCH — tìm thấy lời giải!");
          break;
        case "failure":
          verdict = wait("Frontier rỗng → return failure");
          break;
        default:
          break;
      }
      rows = astar && graph ? [stale, isGoal] : [isGoal];
    }
    applyCheckRows(rows);
    renderVerdict(verdict, true);
  }

  function renderChecklistRbfs(step, cfg) {
    const graph = cfg.graph_search;
    const ev = step.event_type;
    const wait = (text) => ({ cls: "verdict-wait", text });
    const good = (text) => ({ cls: "verdict-good", text });
    const bad = (text, soi) => ({ cls: "verdict-bad", text, soi });
    let rows = [];
    let verdict = null;
    const f = (step.rbfs_frames || []).slice(-1)[0];
    const limits = f ? `best.f ${"≤"} f_limit = ${f.f_limit}` : "";

    if (["dequeue", "check_late", "goal_late"].includes(ev) || (ev === "dead_end" && step.code_tag === "check_empty")) {
      const goalRow = { html: "<code>node</code> là <b>đích</b> ?", status: "idle" };
      if (ev === "check_late") goalRow.status = "pass";
      if (ev === "goal_late") goalRow.status = "hit";
      rows = [goalRow];
      verdict =
        ev === "dequeue" ? wait("Vừa gọi rbfs(node, f_limit) — sắp kiểm tra đích…")
        : ev === "check_late" ? wait("Chưa phải đích → sinh các nút con")
        : ev === "goal_late" ? good("node LÀ ĐÍCH — tìm thấy lời giải!")
        : bad("✗ không có nút con nào → return failure, ∞");
    } else if (["init_succ", "gen_child", "check_pass", "skip_cycle", "add_succ"].includes(ev)) {
      if (!graph) {
        verdict = wait("Không kiểm tra chu trình: nút con nào cũng được thêm vào successors");
      } else {
        const row = { html: "<code>child.state</code> đã nằm trên đường đi hiện tại ?", status: "idle" };
        if (ev === "check_pass" || ev === "add_succ") row.status = "pass";
        if (ev === "skip_cycle") row.status = "fail";
        rows = [row];
        verdict =
          ev === "skip_cycle" ? bad("✗ BỎ QUA nút con (trùng nút trên đường đi)", step.collision_id)
          : ev === "add_succ" ? good("✓ ĐÃ THÊM vào successors")
          : wait("Sinh nút con — kiểm tra có tạo chu trình không…");
      }
    } else {
      const inf = { html: "<code>best.f</code> = ∞ ? (mọi nhánh con đều bế tắc)", status: "idle" };
      const over = { html: "<code>best.f</code> &gt; <code>f_limit</code> ?", status: "idle" };
      switch (ev) {
        case "set_f":
          verdict = wait("Đặt f = max(g + h, node.f) cho từng successor");
          break;
        case "pick_best":
          verdict = wait("Chọn successor có f nhỏ nhất — sắp so với f_limit");
          break;
        case "dead_end":
          inf.status = "fail";
          verdict = bad("✗ best.f = ∞ → return failure, ∞", step.candidate_id);
          break;
        case "backup":
          inf.status = "pass";
          over.status = "fail";
          verdict = bad("✗ best.f > f_limit → QUAY LUI (return failure, best.f)", step.candidate_id);
          break;
        case "limit_ok":
          inf.status = "pass";
          over.status = "pass";
          verdict = wait(limits ? `${limits} → còn đi tiếp xuống best` : "Còn đi tiếp xuống best");
          break;
        case "get_alt":
          inf.status = "pass";
          over.status = "pass";
          verdict = wait("alternative = f tốt nhì → giới hạn truyền xuống = min(f_limit, alternative)");
          break;
        case "update_f":
          verdict = wait("Lời gọi con thất bại: best.f được cập nhật bằng giá trị nó trả về");
          break;
        case "got_failure":
          verdict = wait("result là failure → lặp lại, chọn lại best");
          break;
        case "unwind":
          verdict = good("Lời gọi con trả về lời giải → chuyển lên trên");
          break;
        case "failure":
          verdict = bad("Khung gốc trả về failure");
          break;
        default:
          break;
      }
      rows = [inf, over];
    }
    applyCheckRows(rows);
    renderVerdict(verdict, true);
  }

  function renderChecklistLocal(step, algorithm) {
    const ev = step.event_type;
    const panel = step.local_panel || {};
    const wait = (text) => ({ cls: "verdict-wait", text });
    const good = (text) => ({ cls: "verdict-good", text });
    const bad = (text, soi) => ({ cls: "verdict-bad", text, soi });
    let rows = [];
    let verdict = null;

    if (algorithm === "local_beam") {
      const k = panel.k ?? 3;
      const inTop = { html: `<code>child</code> nằm trong top <b>k = ${k}</b> theo <code>VALUE</code> ?`, status: "idle" };
      const isGoalRow = { html: "<code>child</code> là <b>đích</b> ?", status: "idle" };
      switch (ev) {
        case "beam_init":
          verdict = wait(`Đã khởi tạo ${k} trạng thái ngẫu nhiên trong beam`);
          break;
        case "check_late":
          isGoalRow.status = "pass";
          verdict = wait("Chưa có trạng thái đích trong beam ban đầu → bắt đầu vòng lặp");
          break;
        case "beam_round":
          verdict = wait("Gom toàn bộ láng giềng không trùng từ cả k trạng thái");
          break;
        case "gen_child":
          verdict = wait("Vừa sinh ứng viên mới — kiểm tra đích ngay");
          break;
        case "beam_select":
          inTop.status = "hit";
          isGoalRow.status = "pass";
          verdict = good(`✓ Đã chọn top ${k} ứng viên có VALUE cao nhất cho vòng kế tiếp`);
          break;
        case "goal_late":
          isGoalRow.status = "hit";
          verdict = good("🎯 Một trạng thái trong beam / ứng viên ĐÃ ĐẠT ĐÍCH!");
          break;
        case "hc_local_max":
          verdict = bad("Không còn láng giềng nào để mở rộng!");
          break;
        default:
          break;
      }
      rows = [isGoalRow, inTop];
    } else if (algorithm === "hill_climbing") {
      const betterBest = { html: "<code>VALUE(neighbor)</code> &gt; <code>VALUE(best_neighbor)</code> ?", status: "idle" };
      const betterCur = { html: "<code>VALUE(best_neighbor)</code> &gt; <code>VALUE(current)</code> ?", status: "idle" };
      switch (ev) {
        case "init_root":
          verdict = wait("Khởi tạo current tại trạng thái xuất phát");
          break;
        case "init_best":
          verdict = wait("Bắt đầu duyệt các láng giềng của current…");
          break;
        case "gen_child":
          verdict = wait("Sinh láng giềng mới — so sánh VALUE với best_neighbor");
          break;
        case "hc_better":
        case "hc_set_best":
          betterBest.status = "hit";
          verdict = good("✓ Láng giềng này tốt hơn → cập nhật best_neighbor");
          break;
        case "hc_not_better":
          betterBest.status = "pass";
          verdict = bad("✗ Không tốt hơn best_neighbor → bỏ qua", step.collision_id);
          break;
        case "hc_improve":
          betterCur.status = "hit";
          verdict = good("✓ best_neighbor tốt hơn current → chuẩn bị leo lên");
          break;
        case "hc_move":
          betterCur.status = "hit";
          verdict = good("✓ Đã di chuyển current lên láng giềng tốt nhất");
          break;
        case "goal_late":
          betterCur.status = "pass";
          verdict = good("🎯 Không còn láng giềng tốt hơn và current LÀ ĐÍCH!");
          break;
        case "hc_local_max":
          betterCur.status = "fail";
          verdict = bad("⚠ best_neighbor ≤ current → kẹt ở cực trị địa phương / plateau!");
          break;
        default:
          break;
      }
      rows = [betterBest, betterCur];
    } else {
      const pTxt = panel.prob !== null && panel.prob !== undefined ? ` (p = ${Number(panel.prob).toFixed(3)}, u = ${panel.roll !== null && panel.roll !== undefined ? Number(panel.roll).toFixed(3) : "?"})` : "";
      const isBetter = { html: "<code>ΔE = VALUE(next) - VALUE(current)</code> &gt; 0 ?", status: "idle" };
      const probRow = { html: `nếu xấu hơn: <code>u &lt; e^(ΔE / T)</code> ?${pTxt}`, status: "idle" };
      switch (ev) {
        case "init_root":
          verdict = wait("Khởi tạo current và lịch giảm nhiệt T = T₀ · α^t");
          break;
        case "sa_temp":
          verdict = wait(`Giảm nhiệt độ sang T = ${panel.temp !== undefined ? Number(panel.temp).toFixed(4) : "?"}`);
          break;
        case "sa_cooled":
          verdict = bad("❄ T ≤ min_temp → hệ đã nguội hẳn, dừng tìm kiếm");
          break;
        case "gen_child":
          verdict = wait("Đã chọn NGẪU NHIÊN 1 láng giềng — chuẩn bị tính ΔE");
          break;
        case "sa_delta":
          if ((panel.delta_e ?? 0) > 0) {
            isBetter.status = "hit";
            verdict = good("ΔE > 0 (tốt hơn) → chắc chắn sẽ nhận");
          } else {
            isBetter.status = "pass";
            verdict = wait("ΔE ≤ 0 (không tốt hơn) → tung xác suất p = e^(ΔE / T)");
          }
          break;
        case "sa_accept":
          isBetter.status = "hit";
          probRow.status = "skipped";
          verdict = good("✓ ΔE > 0 → NHẬN luôn trạng thái mới!");
          break;
        case "sa_accept_worse":
          isBetter.status = "pass";
          probRow.status = "hit";
          verdict = good("✓ u < p → CHẤP NHẬN bước xấu để thoát cực trị!");
          break;
        case "sa_reject":
          isBetter.status = "pass";
          probRow.status = "fail";
          verdict = bad("✗ u ≥ p → TỪ CHỐI, giữ nguyên current");
          break;
        case "goal_late":
          verdict = good("🎯 current LÀ ĐÍCH — tìm thấy lời giải!");
          break;
        default:
          break;
      }
      rows = [isBetter, probRow];
    }
    applyCheckRows(rows);
    renderVerdict(verdict, true);
  }

  function renderChecklistAndOr(step) {
    const ev = step.event_type;
    const panel = step.and_or_panel || {};
    const wait = (text) => ({ cls: "verdict-wait", text });
    const good = (text) => ({ cls: "verdict-good", text });
    const bad = (text, soi) => ({ cls: "verdict-bad", text, soi });
    const goalRow = { html: "<code>is_goal(state)</code> ?", status: "idle" };
    const cycleRow = { html: "<code>state in path</code> hoặc chạm <code>max_depth</code> ?", status: "idle" };
    const andRow = { html: "<b>Tất cả</b> nhánh kết quả của nút AND đều giải được ?", status: "idle" };
    let verdict = null;
    switch (ev) {
      case "init_root":
        verdict = wait("Bắt đầu AND_OR_Graph_Search từ trạng thái gốc");
        break;
      case "ao_or_call":
        verdict = wait("Vào lời gọi OR_Search — kiểm tra đích, chu trình, độ sâu…");
        break;
      case "ao_goal":
        goalRow.status = "hit";
        verdict = good("✓ Trạng thái này LÀ ĐÍCH → return []");
        break;
      case "skip_cycle":
        goalRow.status = "pass";
        cycleRow.status = "fail";
        verdict = bad("✗ Trùng tổ tiên trên đường đi (chu trình) → return failure", step.collision_id);
        break;
      case "cutoff":
        goalRow.status = "pass";
        cycleRow.status = "fail";
        verdict = bad(`✗ Chạm giới hạn độ sâu ${panel.max_depth ?? ""} → return failure`);
        break;
      case "ao_try_action":
        goalRow.status = "pass";
        cycleRow.status = "pass";
        verdict = wait("Tạo nút AND cho hành động đang thử — cần giải đủ mọi kết quả");
        break;
      case "ao_and_call":
      case "ao_and_branch":
        verdict = wait("Đang gọi OR_Search đệ quy cho từng nhánh kết quả của nút AND");
        break;
      case "ao_and_fail":
        andRow.status = "fail";
        verdict = bad("✗ Một nhánh thất bại → cả nút AND trả về failure!");
        break;
      case "ao_and_solved":
        andRow.status = "hit";
        verdict = good("✓ Mọi nhánh kết quả của nút AND đều đã giải được!");
        break;
      case "ao_or_solved":
        andRow.status = "hit";
        verdict = good("✓ Nút OR đã tìm được hành động giải quyết mọi nhánh!");
        break;
      case "ao_or_fail":
        verdict = bad("✗ Không hành động nào từ nút OR này thành công");
        break;
      case "goal_late":
        goalRow.status = "hit";
        andRow.status = "hit";
        verdict = good("🎯 Đã xây xong kế hoạch có điều kiện hoàn chỉnh!");
        break;
      case "failure":
        verdict = bad("✗ Không tìm thấy kế hoạch có điều kiện trong giới hạn hiện tại");
        break;
      default:
        break;
    }
    applyCheckRows([goalRow, cycleRow, andRow]);
    renderVerdict(verdict, true);
  }

  function renderChecklistBelief(step, algorithm) {
    const po = isPo(algorithm);
    const p = step.belief_panel || {};
    els.chkExplored.classList.remove("hidden");
    els.chkFrontier.classList.remove("hidden");
    els.chkGoal.classList.remove("hidden");
    const goalOk = step.event_type === "goal_late" || step.event_type === "ao_goal";
    const shrink = step.event_type === "belief_shrink";
    const prop = step.event_type === "po_propagate";
    setCheckRow(
      els.chkExplored,
      goalOk ? "hit" : "idle",
      "Mọi trạng thái trong belief đều là <b>đích</b> ?",
      goalOk ? "ĐÚNG" : ""
    );
    setCheckRow(
      els.chkFrontier,
      shrink ? "pass" : step.event_type === "skip_explored" ? "fail" : "idle",
      "PREDICT(b, action) có thu gọn belief ?",
      p.delta < 0 ? `${p.from_size}→${p.to_size}` : ""
    );
    setCheckRow(
      els.chkGoal,
      prop ? "hit" : po ? "pass" : "idle",
      po ? "Cảm biến phân tách thành nhóm ?" : "Belief chưa từng xuất hiện ?",
      po && p.percept_groups ? `${p.percept_groups.length} nhóm` : ""
    );
    els.checkVerdict.textContent = prop
      ? "Lan truyền ngược: các belief tổ tiên đã có lời giải!"
      : shrink
      ? "Tuyệt vời! Số trạng thái khả dĩ giảm xuống."
      : "";
  }

  function renderChecklistCsp(step, algorithm) {
    const p = step.csp_panel || {};
    els.chkExplored.classList.remove("hidden");
    els.chkFrontier.classList.remove("hidden");
    els.chkGoal.classList.remove("hidden");
    const isConflict = step.event_type === "csp_conflict";
    const isAssign = step.event_type === "csp_assign";
    const isPrune = step.event_type === "csp_prune";
    const isWipe = step.event_type === "csp_wipeout";
    const isGoal = step.event_type === "goal_late";
    setCheckRow(
      els.chkExplored,
      isConflict ? "fail" : isAssign ? "pass" : "idle",
      "Màu thử có xung đột hàng xóm đã gán ?",
      isConflict ? "CÓ" : isAssign ? "KHÔNG" : ""
    );
    setCheckRow(
      els.chkFrontier,
      isWipe ? "fail" : isPrune ? "pass" : "idle",
      algorithm === "csp_bt" ? "Backtracking thuần: không cắt miền trước" : "Miền các biến chưa gán còn khác rỗng ?",
      isWipe ? "RỖNG ∅" : isPrune ? "ĐÃ CẮT" : ""
    );
    setCheckRow(
      els.chkGoal,
      isGoal ? "hit" : "idle",
      "Đã gán hợp lệ toàn bộ biến ?",
      isGoal ? "ĐẠT ĐÍCH" : ""
    );
    els.checkVerdict.textContent = isWipe
      ? "Rỗng miền → quay lui sớm ngay lập tức!"
      : isConflict
      ? "Xung đột màu kề → thử màu tiếp theo."
      : "";
  }

  function renderChecklistAdv(step, algorithm) {
    const p = step.adv_panel || {};
    els.chkExplored.classList.remove("hidden");
    els.chkFrontier.classList.remove("hidden");
    els.chkGoal.classList.remove("hidden");
    const isLeaf = step.event_type === "adv_leaf";
    const isPrune = step.event_type === "adv_prune";
    const isGoal = step.event_type === "goal_late";
    setCheckRow(
      els.chkExplored,
      isLeaf ? "pass" : "idle",
      "Trạng thái hiện tại là nút lá (terminal) ?",
      isLeaf ? `v=${p.v}` : ""
    );
    setCheckRow(
      els.chkFrontier,
      isPrune ? "fail" : "idle",
      algorithm === "alpha_beta" ? "Cắt tỉa (v ≥ β ở MAX hoặc v ≤ α ở MIN) ?" : algorithm === "expectimax" ? "Tính kỳ vọng Σ p · v tại nút CHANCE" : "Duyệt đủ mọi nhánh con",
      isPrune ? "✂ CẮT" : ""
    );
    setCheckRow(
      els.chkGoal,
      isGoal ? "hit" : "idle",
      "Đã tính xong giá trị tối ưu v* tại gốc ?",
      isGoal ? `v*=${p.v}` : ""
    );
    els.checkVerdict.textContent = isPrune
      ? "Alpha-Beta cắt tỉa nhánh thừa không ảnh hưởng quyết định!"
      : isGoal
      ? `Nước đi tối ưu: ${p.best_action || "—"}`
      : "";
  }

  function renderChecklist(step, cfg, algorithm) {
    if (isAdv(algorithm)) {
      renderChecklistAdv(step, algorithm);
      return;
    }
    if (isCsp(algorithm)) {
      renderChecklistCsp(step, algorithm);
      return;
    }
    if (isBelief(algorithm)) {
      renderChecklistBelief(step, algorithm);
      return;
    }
    if (isAndOr(algorithm)) {
      renderChecklistAndOr(step);
      return;
    }
    if (isLocal(algorithm)) {
      renderChecklistLocal(step, algorithm);
      return;
    }
    if (isBF(algorithm)) {
      renderChecklistBF(step, cfg, algorithm);
      return;
    }
    if (isRbfs(algorithm)) {
      renderChecklistRbfs(step, cfg);
      return;
    }
    if (isRec(algorithm)) {
      renderChecklistRec(step, cfg);
      return;
    }
    if (isIt(algorithm)) {
      renderChecklistIt(step, cfg);
      return;
    }
    const ucs = isUcs(algorithm);
    const fast = algorithm === "ucs_fast";
    const rows = ucs ? CHECK_UCS_HTML[algorithm] : CHECK_DEFAULT_HTML;
    const answers = CHECK_ANSWERS[ucs ? algorithm : "default"];
    els.chkExplored.classList.toggle("hidden", !cfg.graph_search);
    els.chkFrontier.classList.toggle("hidden", !cfg.graph_search);
    els.chkGoal.classList.toggle("hidden", ucs ? fast : !cfg.early_goal_test);

    const st = { explored: "idle", frontier: "idle", goal: "idle" };
    let goalHtml = null;
    let verdict = null;
    const wait = (text) => ({ cls: "verdict-wait", text });
    const bad = (text, soi) => ({ cls: "verdict-bad", text, soi });
    const good = (text) => ({ cls: "verdict-good", text });

    switch (step.event_type) {
      case "gen_child":
        verdict = wait("Vừa sinh nút con — sắp kiểm tra…");
        break;
      case "check_pass":
        st.explored = "pass";
        st.frontier = fast ? "idle" : "pass";
        verdict = wait(fast ? "Chưa explored → kiểm tra best_cost" : "Là trạng thái MỚI");
        break;
      case "skip_explored":
        st.explored = "fail";
        st.frontier = "skipped";
        st.goal = "skipped";
        verdict = bad("✗ BỎ QUA nút con", step.collision_id);
        break;
      case "skip_frontier":
        st.explored = "pass";
        st.frontier = "fail";
        st.goal = "skipped";
        verdict = bad("✗ BỎ QUA nút con", step.collision_id);
        break;
      case "dup_frontier":
        st.explored = "pass";
        st.frontier = "fail";
        verdict = wait("Đã có trong frontier → so tiếp chi phí g");
        break;
      case "better":
        st.explored = "pass";
        st.frontier = fast ? "pass" : "fail";
        st.goal = "pass";
        verdict = wait(fast ? "Mới hoặc rẻ hơn → ghi best_cost rồi thêm vào" : "Rẻ hơn nút cũ → sẽ THAY nút cũ");
        break;
      case "not_better":
        st.explored = "pass";
        st.frontier = "fail";
        st.goal = "fail";
        verdict = bad("✗ BỎ QUA nút con (không rẻ hơn)", step.collision_id);
        break;
      case "update_best":
        st.explored = "pass";
        st.frontier = "pass";
        verdict = wait("Đã ghi best_cost mới");
        break;
      case "replace":
        st.explored = "pass";
        st.frontier = "fail";
        st.goal = "pass";
        verdict = good("✓ ĐÃ THAY nút cũ trong frontier");
        break;
      case "check_goal":
        st.explored = "pass";
        st.frontier = "pass";
        st.goal = "pass";
        verdict = wait("Chưa phải đích → sẽ enqueue");
        break;
      case "enqueue":
        st.explored = "pass";
        st.frontier = "pass";
        st.goal = ucs ? "skipped" : "pass";
        verdict = good(
          ucs ? "✓ ĐÃ THÊM vào frontier (xếp theo g)" : algorithm === "dfs" ? "✓ ĐÃ PUSH lên đỉnh ngăn xếp" : "✓ ĐÃ THÊM vào cuối hàng đợi"
        );
        break;
      case "goal_early":
        st.explored = "pass";
        st.frontier = "pass";
        st.goal = "hit";
        goalHtml = "<code>child</code> <b>LÀ ĐÍCH!</b>";
        verdict = good("Tìm thấy lời giải!");
        break;
      case "check_late":
        verdict = wait("cur_node chưa phải đích → tiếp tục mở rộng");
        break;
      case "check_stale":
        verdict = wait("Không phải nút cũ → mở rộng");
        break;
      case "skip_stale":
        verdict = bad("✗ NÚT CŨ → bỏ qua (continue)", step.collision_id);
        break;
      case "goal_late":
        verdict = good("cur_node LÀ ĐÍCH — tìm thấy lời giải!");
        break;
      case "dequeue":
      case "explore":
        verdict = wait("Chờ sinh nút con…");
        break;
      default:
        break;
    }

    setCheckRow(els.chkExplored, st.explored, rows.explored, answers.explored);
    setCheckRow(els.chkFrontier, st.frontier, rows.frontier, answers.frontier);
    setCheckRow(els.chkGoal, st.goal, goalHtml || rows.goal, answers.goal);
    renderVerdict(verdict, ucs);
  }

  const nodeBadge = (node, ucs, algorithm = "") =>
    isAndOr(algorithm)
      ? node.node_kind === "and"
        ? `AND #${node.id} · ${node.action || ""}`
        : `OR #${node.id} · d=${node.depth}`
      : isLocal(algorithm)
      ? `#${node.id} · VALUE=${node.value} (h=${node.h})`
      : isInf(algorithm)
      ? `#${node.id} · ${infoLabel(node, algorithm)}`
      : `#${node.id} · ${ucs ? `g=${node.path_cost}` : `d=${node.depth}`}`;

  function renderCostLegend(trace) {
    const costs = trace && trace.move_costs ? trace.move_costs : null;
    const show = Boolean(costs) && Object.keys(costs).length > 0 && (isUcs(trace.algorithm) || isInf(trace.algorithm));
    els.costLegend.classList.toggle("hidden", !show);
    if (!show) return;
    const groups = new Map();
    for (const [move, c] of Object.entries(costs)) {
      if (!groups.has(c)) groups.set(c, []);
      groups.get(c).push(MOVE_ARROWS[move] || move);
    }
    const text = [...groups.entries()].sort((a, b) => a[0] - b[0]).map(([c, arrows]) => `${arrows.join(" ")} = ${c}`);
    els.costLegend.textContent = `Chi phí: ${text.join(" · ")}`;
  }

  function renderWork(step, trace) {
    const nodes = trace.nodes;
    const ev = step.event_type;

    const local = isLocal(trace.algorithm);
    const andOr = isAndOr(trace.algorithm);
    const isRootPhase = !local && !andOr && ROOT_EVENTS.has(ev);
    let curNode = step.cur_id !== null ? nodes[step.cur_id] : null;
    if (isRootPhase) curNode = nodes[0];
    const candNode = step.candidate_id !== null ? nodes[step.candidate_id] : null;
    const childShown = Boolean(candNode) && CHILD_EVENTS.has(ev);
    const isDup = ["skip_explored", "skip_frontier", "not_better", "skip_cycle", "skip_seen", "skip_reached", "hc_not_better", "sa_reject", "ao_and_fail"].includes(ev);
    const ucs = isUcs(trace.algorithm) || isInf(trace.algorithm);
    const isGoalChild = ev === "goal_early";
    const isGoalCur = ev === "goal_late" || ev === "goal_init" || ev === "ao_goal";

    els.curLabel.textContent = andOr ? (curNode && curNode.node_kind === "and" ? "AND node" : "OR state") : isBeam(trace.algorithm) ? "beam (top)" : local ? "current" : isRootPhase ? "root" : "cur_node";
    const childLabelEl = els.candNodeBadge.previousElementSibling;
    if (childLabelEl) {
      childLabelEl.textContent =
        trace.algorithm === "hill_climbing" ? "neighbor"
          : trace.algorithm === "simulated_annealing" ? "next"
          : trace.algorithm === "local_beam" ? "ứng viên"
          : andOr ? "nhánh"
          : "child";
    }
    els.curNodeBadge.textContent = curNode ? nodeBadge(curNode, ucs, trace.algorithm) : "—";
    renderState(els.curBoardContainer, curNode ? curNode.state : null, {
      emptyText: "—",
      targetBoard: trace.target_board,
      movedTile: childShown ? candNode.moved_tile : null,
      changed: childShown ? candNode.changed : null,
      boardCls: ["dequeue", "hc_move", "sa_accept", "sa_accept_worse"].includes(ev) ? "board-popped" : isGoalCur ? "board-goal" : null,
    });

    if (childShown) {
      els.candNodeBadge.textContent = nodeBadge(candNode, ucs, trace.algorithm);
      els.candNodeBadge.className = `mono-pill ${isDup ? "pill-rose" : isGoalChild ? "pill-emerald" : "pill-indigo"}`;
      els.moveArrowBadge.textContent = MOVE_ARROWS[candNode.action] || "→";
      els.moveArrowBadge.className = `move-arrow-badge ${isDup ? "collision" : isGoalChild ? "goal" : "active"}`;
      els.moveLabel.textContent = candNode.action || "";
      renderState(els.candBoardContainer, candNode.state, {
        targetBoard: trace.target_board,
        movedTile: candNode.moved_tile,
        changed: candNode.changed,
        isCollision: isDup,
        boardCls: isDup ? "board-dup" : isGoalChild ? "board-goal" : ev === "enqueue" ? "board-new" : null,
      });
    } else {
      els.candNodeBadge.textContent = "—";
      els.candNodeBadge.className = "mono-pill pill-neutral";
      els.moveArrowBadge.textContent = "→";
      els.moveArrowBadge.className = "move-arrow-badge";
      els.moveLabel.textContent = "";
      renderState(els.candBoardContainer, null, { emptyText: "chưa sinh nút con" });
    }

    for (const el of [els.curBoardContainer, els.candBoardContainer]) {
      el.classList.remove("fx-arrive", "fx-drop", "fx-dup");
    }
    void els.curBoardContainer.offsetWidth;
    if (["dequeue", "hc_move", "sa_accept", "sa_accept_worse"].includes(ev)) els.curBoardContainer.classList.add("fx-arrive");
    if (ev === "gen_child") els.candBoardContainer.classList.add("fx-drop");
    if (isDup) els.candBoardContainer.classList.add("fx-dup");

    els.movesLabel.textContent =
      trace.algorithm === "hill_climbing"
        ? "for move in actions(current)"
        : trace.algorithm === "simulated_annealing"
        ? "next = random.choice(actions(current))"
        : trace.algorithm === "local_beam"
        ? "for s in beam: generate all successors"
        : andOr
        ? (curNode && curNode.node_kind === "and" ? "for sᵢ in results(state, action)" : "for action in actions(state)")
        : isIt(trace.algorithm)
        ? "for move in reversed(actions(cur_node))"
        : "for move in actions(cur_node)";
    els.movesRow.innerHTML = "";
    let moves = curNode && !isRootPhase && ev !== "skip_stale" ? curNode.actions || [] : [];
    if (isIt(trace.algorithm)) moves = moves.slice().reverse();
    if (!moves.length) {
      const none = document.createElement("span");
      none.className = "meta-muted";
      none.textContent = "—";
      els.movesRow.appendChild(none);
    } else {
      const activeIdx = childShown && candNode.action ? moves.indexOf(candNode.action) : -1;
      moves.forEach((m, i) => {
        const chip = document.createElement("span");
        chip.className = "move-chip" + (i === activeIdx ? " active" : i < activeIdx ? " done" : "");
        chip.textContent = `${MOVE_ARROWS[m] || ""} ${m}`;
        if (ucs && trace.move_costs && trace.move_costs[m] !== undefined) {
          const price = document.createElement("span");
          price.className = "chip-cost";
          price.textContent = `·${trace.move_costs[m]}`;
          chip.appendChild(price);
        }
        els.movesRow.appendChild(chip);
      });
    }

    renderChecklist(step, trace.config, trace.algorithm);
    renderCostLegend(trace);
  }

  function renderDepthTable(step, trace) {
    const box = els.depthTable;
    box.innerHTML = "";
    if (!trace || trace.compare || !step || !els.depthCard.open) return;
    const idx = step.index;
    const nodes = trace.nodes;
    const rec = isLimited(trace.algorithm);
    const stack = isRec(trace.algorithm) || isRbfs(trace.algorithm);
    const cost = isUcs(trace.algorithm);
    const inf = isInf(trace.algorithm);
    const local = isLocal(trace.algorithm);
    const isDupNow = (n) => n.is_duplicate && idx >= (n.resolved_step ?? n.created_step);

    const levels = new Map();
    let shown = 0;
    for (const n of nodes) {
      if (n.created_step > idx) continue;
      shown += 1;
      if (!levels.has(n.depth)) levels.set(n.depth, []);
      levels.get(n.depth).push(n.id);
    }
    els.depthSummary.textContent = `${shown} nút · ${levels.size} tầng`;

    const frontierSet = new Set(step.frontier_ids);
    const exploredSet = new Set(step.explored_ids);
    const solutionSet = new Set(step.solution_ids || []);

    const optsFor = (id) => {
      const n = nodes[id];
      if (solutionSet.has(id)) return { cls: "card-new", tag: { text: "LỜI GIẢI", cls: "pill-emerald" }, highlight: true };
      if (id === step.cur_id) return { cls: "card-current", tag: { text: "ĐANG XÉT", cls: "pill-indigo" }, highlight: true };
      if (id === step.candidate_id) return { cls: "card-front", tag: { text: "ĐANG THỬ", cls: "pill-neutral" }, highlight: true };
      if (isDupNow(n)) return { cls: "card-stale", tag: { text: "TRÙNG", cls: "pill-rose" } };
      if (local && n.local_rejected && idx >= (n.resolved_step ?? n.created_step)) {
        return { cls: "card-stale", tag: { text: "BỎ", cls: "pill-neutral" } };
      }
      if (rec && !frontierSet.has(id) && isCutoffAt(trace, id, idx)) {
        return { cls: "card-stale", tag: { text: "CUTOFF", cls: "pill-orange" } };
      }
      if (frontierSet.has(id)) return { cls: "card-front", tag: { text: stack ? "TRÊN NGĂN XẾP" : "ĐANG CHỜ", cls: "pill-amber" } };
      if (exploredSet.has(id)) return { tag: { text: "XONG", cls: "pill-sky" } };
      return {};
    };

    for (const depth of [...levels.keys()].sort((a, b) => a - b)) {
      const ids = levels.get(depth);
      const row = document.createElement("div");
      row.className = "depth-row" + (step.cur_id !== null && nodes[step.cur_id] && nodes[step.cur_id].depth === depth ? " depth-row-active" : "");
      const head = document.createElement("div");
      head.className = "depth-head";
      const dupCount = ids.filter((id) => isDupNow(nodes[id])).length;
      head.innerHTML = `<strong>Tầng ${depth}</strong><span>${ids.length} nút${dupCount ? ` · ${dupCount} bị cắt` : ""}</span>`;
      const strip = document.createElement("div");
      strip.className = "queue-strip depth-strip";
      renderCardStrip(strip, ids, nodes, {
        head: 6, tail: 4, cost, optsFor, emptyText: "—",
        labelFor: inf || local ? (i) => infoLabel(nodes[ids[i]], trace.algorithm, isRbfs(trace.algorithm) ? step : null) : null,
      });
      row.append(head, strip);
      box.appendChild(row);
    }
  }

  const KPI_DEFAULT_LABELS = ["Đã mở rộng", "Đã sinh", "Bị bỏ qua (trùng)", null, "Lời giải · nhánh TB", "Chi phí lời giải"];

  // CSP và trò chơi không có "nút trùng" hay "chi phí lời giải" nên dùng bộ số liệu của chính chúng
  function kpiItems(step, trace, algorithm) {
    const m = step.metrics;
    const done = state.currentStep >= trace.steps.length - 1;
    if (isCsp(algorithm)) {
      const assigned = Object.keys((step.csp_panel || {}).assignment || {}).length;
      const total = (trace.csp_map || { variables: [] }).variables.length;
      return [
        ["Đã gán", `${assigned} / ${total} vùng`],
        ["Phép gán", m.assigns ?? 0],
        ["Quay lui", m.backtracks ?? 0],
        ["Kiểm tra ràng buộc", m.checks ?? 0],
        ["Giá trị bị cắt", m.pruned ?? 0],
        ["Kết quả", !done ? "đang giải" : trace.status === "solved" ? "tô xong" : trace.status === "failure" ? "vô nghiệm" : "chạm giới hạn"],
      ];
    }
    const panel = step.adv_panel || {};
    const window_ = algorithm === "alpha_beta" ? `${panel.alpha ?? "—"} / ${panel.beta ?? "—"}` : "—";
    return [
      ["Nút đã mở", m.expanded ?? 0],
      ["Lá đã chấm", m.leaves_eval ?? 0],
      ["Nhánh bị cắt ✂", algorithm === "alpha_beta" ? m.pruned_branches ?? 0 : "không cắt"],
      ["α / β", window_],
      ["v của nút đang xét", panel.v ?? "—"],
      ["Giá trị gốc v* · nước đi", done && trace.status === "solved" ? `${trace.root_value} · ${trace.best_action || "—"}` : "chưa xong"],
    ];
  }

  function renderKpis(step, trace, algorithm) {
    const cards = [...document.querySelectorAll("#statbar .kpi-card")];
    const special = isCsp(algorithm) || isAdv(algorithm);
    const stageCol = els.stage.parentElement;
    stageCol.classList.toggle("focus-csp", isCsp(algorithm));
    stageCol.classList.toggle("focus-adv", isAdv(algorithm));
    if (special) {
      kpiItems(step, trace, algorithm).forEach(([label, value], i) => {
        cards[i].querySelector(".kpi-label").textContent = label;
        cards[i].querySelector(".kpi-val").textContent = String(value);
      });
      return;
    }
    cards.forEach((card, i) => {
      if (KPI_DEFAULT_LABELS[i]) card.querySelector(".kpi-label").textContent = KPI_DEFAULT_LABELS[i];
    });
    const m = step.metrics;
    els.kpiExpanded.textContent = String(m.expanded);
    els.kpiGenerated.textContent = String(m.generated);
    els.kpiSkipped.textContent = String(m.skipped_explored + m.skipped_frontier + (m.skipped_stale || 0));
    els.kpiMaxFrontier.textContent = String(m.max_frontier_size);
    const solLen = trace.summary.solution_length !== null ? `${trace.summary.solution_length} bước` : "chưa có";
    els.kpiSolutionBranch.textContent = `${solLen} · b≈${trace.summary.avg_branching_factor}`;
    els.kpiCost.textContent = trace.summary.solution_cost !== null && trace.summary.solution_cost !== undefined ? String(trace.summary.solution_cost) : "chưa có";
  }

  function renderStep() {
    const trace = state.trace;
    if (trace && trace.compare) {
      renderCompare();
      return;
    }
    if (!trace || !trace.steps.length) {
      const vac = state.problem === "vacuum";
      renderState(els.curBoardContainer, vac ? state.vacStart : state.startBoard, { targetBoard: state.targetBoard });
      renderState(els.candBoardContainer, null, { emptyText: "chưa sinh nút con" });
      renderGoal(
        vac
          ? { problem: "vacuum", goal_description: vacGoalText(state.vacStart.dirt.length) }
          : { problem: "npuzzle", target_board: state.targetBoard }
      );
      els.curLabel.textContent = "root";
      els.curNodeBadge.textContent = "—";
      els.candNodeBadge.textContent = "—";
      els.movesRow.innerHTML = "";
      els.frontierList.innerHTML = "";
      els.frontierList.appendChild(makePlaceholder(`${ALGO_LABELS[state.algorithm].container} đang rỗng.`));
      els.exploredList.innerHTML = "";
      els.exploredList.appendChild(makePlaceholder("Chưa có trạng thái nào được mở rộng xong."));
      els.seenBlock.classList.add("hidden");
      els.rbfsBlock.classList.add("hidden");
      els.localBlock.classList.add("hidden");
      els.andOrBlock.classList.add("hidden");
      els.movesLabel.textContent = "for move in actions(cur_node)";
      els.frontierCountBadge.textContent = "0";
      els.exploredCountBadge.textContent = "0";
      els.stepSlider.max = "0";
      els.stepSlider.value = "0";
      els.stepCounter.textContent = "0 / 0";
      els.eventBadge.textContent = "SẴN SÀNG";
      els.eventBadge.className = "status-pill pill-neutral";
      els.eventMessage.textContent = "Chưa có bước nào để hiển thị.";
      els.firstBtn.disabled = els.prevBtn.disabled = els.nextBtn.disabled = els.lastBtn.disabled = true;
      applyFocus(null);
      const emptyGraph = state.problem === "vacuum" && state.vacStart.dirt.length === 2;
      els.vizRow.classList.toggle("has-graph", emptyGraph);
      els.graphCard.classList.toggle("hidden", !emptyGraph);
      els.vacGraphSvg.innerHTML = "";
      renderCostLegend(null);
      renderSearchTree();
      els.depthTable.innerHTML = "";
      if (window.SearchDebugger) window.SearchDebugger.afterRender();
      return;
    }

    const totalSteps = trace.steps.length - 1;
    state.currentStep = Math.max(0, Math.min(state.currentStep, totalSteps));
    const step = trace.steps[state.currentStep];
    const nodes = trace.nodes;

    els.stepSlider.max = String(totalSteps);
    els.stepSlider.value = String(state.currentStep);
    els.stepCounter.textContent = `${state.currentStep} / ${totalSteps}`;

    const atStart = state.currentStep === 0;
    const atEnd = state.currentStep === totalSteps;
    els.firstBtn.disabled = atStart;
    els.prevBtn.disabled = atStart;
    els.nextBtn.disabled = atEnd;
    els.lastBtn.disabled = atEnd;

    const algorithm = trace.algorithm || state.algorithm;
    const badge = badgeFor(step.event_type, algorithm);
    els.eventBadge.textContent = badge.text;
    els.eventBadge.className = `status-pill ${badge.cls}`;
    els.eventMessage.textContent = step.message;
    applyFocus(step.event_type);

    const solv = trace.solvability;
    if (solv.solvable) {
      els.solvabilityChip.classList.add("hidden");
    } else {
      els.solvabilityChip.textContent = "Vô nghiệm ✕";
      els.solvabilityChip.className = "solvability-chip pill-rose";
    }

    syncPredictQuestion();
    renderGoal(trace);
    renderWork(step, trace);

    const limitText = algorithm === "dls" || algorithm === "dls_it" ? `l = ${trace.depth_limit}` : "l tăng dần";
    const hLabel = trace.heuristic ? ` · h: ${trace.heuristic.label}` : "";
    const saCfg = trace.sa_config;
    const bmCfg = trace.beam_config;
    els.modeSummaryTag.textContent = isAdv(algorithm)
      ? `${ALGO_LABELS[algorithm].name} · ${trace.game_mode === "tictactoe" ? "Tic-Tac-Toe 3×3" : "Cây trò chơi"}${trace.root_value !== null && trace.root_value !== undefined ? ` · v*=${trace.root_value}` : ""}`
      : isCsp(algorithm)
      ? `${ALGO_LABELS[algorithm].name} · ${trace.num_colors ?? 3} màu · chọn biến: ${(trace.csp_var_order || "static").toUpperCase()}`
      : isBelief(algorithm)
      ? `${ALGO_LABELS[algorithm].name} · |b₀|=${trace.initial_belief_size ?? "?"} · max_depth=${trace.depth_limit}${trace.sensor_mode && isPo(algorithm) ? ` · cảm biến=${trace.sensor_mode}` : ""}`
      : algorithm === "and_or"
      ? `AND-OR · ${trace.nondeterministic ? "bất định (Erratic)" : "tất định"} · max_depth=${trace.depth_limit}`
      : algorithm === "local_beam"
      ? `Local Beam · k=${bmCfg ? bmCfg.k : 3}, seed=${bmCfg ? bmCfg.seed : 42}${hLabel}`
      : algorithm === "hill_climbing"
      ? `Local Search · VALUE = -h · O(1) bộ nhớ${hLabel}`
      : algorithm === "simulated_annealing"
      ? `Local Search · T₀=${saCfg ? saCfg.t0 : 2}, α=${saCfg ? saCfg.alpha : 0.98}, seed=${saCfg ? saCfg.seed : 42}${hLabel}`
      : isBF(algorithm)
      ? `${trace.config.graph_search ? "Có reached" : "Tree Search"} · Late Goal · ưu tiên theo ${algorithm === "greedy" ? "h" : "f = g + h"}${hLabel}`
      : isRbfs(algorithm)
      ? `Đệ quy · ${trace.config.graph_search ? "có kiểm tra chu trình" : "không kiểm tra chu trình"} · f_limit${hLabel}`
      : isRec(algorithm)
      ? `Đệ quy · ${limitText} · ${trace.config.graph_search ? "có is_cycle" : "không is_cycle"}`
      : isIt(algorithm)
      ? `Không đệ quy · ${limitText} · ${trace.config.graph_search ? "có explored + seen" : "Tree Search"}`
      : isUcs(algorithm)
      ? "Graph · Late Goal · ưu tiên theo g"
      : `${trace.config.graph_search ? "Graph" : "Tree"} · ${trace.config.early_goal_test ? "Early Goal" : "Late Goal"}`;
    els.legendCutoff.classList.toggle("hidden", !isLimited(algorithm) && !isAndOr(algorithm) && !isBelief(algorithm));
    els.legendStale.classList.toggle("hidden", !isUcs(algorithm) && algorithm !== "astar");
    els.legendRejected.classList.toggle("hidden", !isLocal(algorithm));
    els.legendAndNode.classList.toggle("hidden", !isAndOr(algorithm) && !isPo(algorithm));
    els.legendCost.classList.toggle("hidden", !isUcs(algorithm) && !isInf(algorithm) && !isLocal(algorithm));
    els.legendCost.innerHTML = isLocal(algorithm)
      ? "<b>v</b> = VALUE = −h (đích = 0)"
      : isUcs(algorithm)
      ? "<b>g</b> = chi phí từ gốc"
      : algorithm === "greedy"
      ? "<b>h</b> = ước lượng còn lại"
      : "<b>g</b> + <b>h</b> = <b>f</b>";
    renderCodePanel(trace.source_lines, step.line, step.event_type, step.vars, step.message);

    els.frontierCountBadge.textContent = String(step.frontier_ids.length);
    els.exploredCountBadge.textContent = String(step.explored_ids.length);
    renderFrontierStrip(step, nodes, algorithm);
    renderExploredStrip(step, nodes, trace.config, algorithm);
    renderSeenStrip(step, nodes, trace.config, algorithm);
    renderRbfsPanel(step, nodes, algorithm);
    renderLocalPanel(step, trace, algorithm);
    renderAndOrPanel(step, trace, algorithm);
    renderBeliefPanel(step, trace, algorithm);
    renderCspPanel(step, trace, algorithm);
    renderAdvPanel(step, trace, algorithm);

    renderKpis(step, trace, algorithm);
    els.solvFormula.textContent = solv.formula;
    els.solvExplanation.textContent = solv.explanation;

    const showGraph = trace.problem === "vacuum" && trace.rooms === 2;
    els.vizRow.classList.toggle("has-graph", showGraph);
    els.graphCard.classList.toggle("hidden", !showGraph);
    renderSearchTree();
    renderDepthTable(step, trace);
    if (showGraph) drawVacuumGraph(els.vacGraphSvg, trace, state.currentStep);
    if (els.analysisCard.open) renderMemoryChart();
    renderPinnedNode();
    renderPredictPrompt();
    if (window.SearchDebugger) window.SearchDebugger.afterRender();
  }

  function showIterativeAlert(data, algoName, payload) {
    const sm = data.summary;
    const graph = data.config.graph_search;
    const mode = graph
      ? "Đang bật explored + seen (bản tối ưu)."
      : "Đang tắt explored + seen (Tree Search, chưa tối ưu): mọi nút con đều được push.";
    if (data.status === "cutoff") {
      showAlert(
        "warn",
        `DLS lặp trả về CUTOFF với giới hạn l = ${data.depth_limit}.`,
        "Frontier đã rỗng nhưng có nút bị cắt vì chạm giới hạn mà chưa thấy đích, nên chưa thể kết luận là vô nghiệm. Hãy tăng giới hạn l (trong Tùy chọn) hoặc dùng IDS lặp."
      );
    } else if (data.status === "failure") {
      showAlert("", `${algoName} trả về FAILURE: duyệt hết mà không nút nào bị cắt.`, data.solvability.explanation);
    } else if (data.status === "limit_reached") {
      showAlert(
        "warn",
        `${algoName} đã dừng ở giới hạn an toàn ${payload.max_nodes} nút mở rộng (hoặc dữ liệu từng bước quá lớn).`,
        graph
          ? "Giảm giới hạn l, hoặc tăng giới hạn an toàn trong Tùy chọn."
          : "Bạn đang tắt explored + seen: cây phình to vì cứ đi qua lại giữa các trạng thái cũ. Bật lại để so sánh."
      );
    } else if (data.status === "solved") {
      showAlert(
        graph ? "success" : "warn",
        `${algoName} tìm thấy lời giải ${sm.solution_length} bước${data.iterations ? ` ở vòng giới hạn l = ${data.iterations - 1}` : ""}.`,
        `Đã sinh ${sm.nodes_generated} nút, mở rộng ${sm.nodes_expanded} lần, ngăn xếp dài nhất ${sm.max_frontier_size}. ${mode}`
      );
    }
  }

  function showInformedAlert(data, algoName, payload) {
    const sm = data.summary;
    const graph = data.config.graph_search;
    const rbfs = Boolean(data.rbfs);
    const hName = data.heuristic ? ` Heuristic: ${data.heuristic.label}.` : "";
    const optionOff = rbfs
      ? "Đang tắt kiểm tra chu trình (đúng mã giả gốc)."
      : "Đang tắt reached (Tree Search): mọi nút con đều được thêm.";
    if (data.status === "solved") {
      const distinct = data.nodes.length;
      const detail = rbfs
        ? `Đã sinh ${sm.nodes_generated} lần (${distinct} nút khác nhau, ${sm.nodes_generated - distinct} lần là sinh lại nhánh đã quên), ` +
          `mở rộng ${sm.nodes_expanded} lần, ngăn xếp sâu nhất ${sm.max_frontier_size}.`
        : `Đã sinh ${sm.nodes_generated} nút, mở rộng ${sm.nodes_expanded} lần, hàng đợi dài nhất ${sm.max_frontier_size}.`;
      const note = data.algorithm === "greedy"
        ? " Greedy chỉ nhìn h nên lời giải có thể KHÔNG tối ưu: thử so sánh với A*."
        : "";
      showAlert(
        graph ? "success" : "warn",
        `${algoName} tìm thấy lời giải ${sm.solution_length} bước, chi phí ${sm.solution_cost}.`,
        `${detail}${hName}${note}${graph ? "" : " " + optionOff}`
      );
    } else if (data.status === "failure") {
      showAlert("", `${algoName} trả về FAILURE: không còn nhánh nào để thử.`, data.solvability.explanation);
    } else if (data.status === "limit_reached") {
      showAlert(
        "warn",
        `${algoName} đã dừng ở giới hạn an toàn ${payload.max_nodes} nút mở rộng (hoặc ngăn xếp quá sâu / dữ liệu quá lớn).`,
        graph
          ? "Tăng giới hạn an toàn trong Tùy chọn, hoặc thử heuristic mạnh hơn."
          : `${optionOff} Thuật toán cứ đi qua lại giữa các trạng thái cũ. Bật lại để so sánh.`
      );
    }
  }

  function showAndOrAlert(data, algoName, payload) {
    const sm = data.summary;
    const mode = data.nondeterministic ? "môi trường bất định (Erratic Vacuum World)" : "môi trường tất định";
    if (data.status === "solved") {
      showAlert(
        "success",
        `${algoName} tìm được kế hoạch có điều kiện (độ sâu tệ nhất ${data.plan_depth} hành động).`,
        `Chạy trên ${mode}, max_depth = ${data.depth_limit}. Đã sinh ${sm.nodes_generated} nút (OR + AND), mở rộng ${sm.nodes_expanded} nút OR.`
      );
    } else if (data.status === "failure") {
      showAlert(
        "warn",
        `${algoName} không tìm được kế hoạch trong giới hạn max_depth = ${data.depth_limit}.`,
        "Thử tăng giới hạn độ sâu l trong Tùy chọn rồi chạy lại."
      );
    } else if (data.status === "limit_reached") {
      showAlert(
        "warn",
        `${algoName} chạm giới hạn an toàn ${payload.max_nodes} nút mở rộng.`,
        "Giảm max_depth hoặc tăng giới hạn an toàn trong Tùy chọn."
      );
    }
  }

  function showLocalAlert(data, algoName, payload) {
    const sm = data.summary;
    const hName = data.heuristic ? ` Hàm đánh giá VALUE = −h (${data.heuristic.label}).` : "";
    const lastMetrics = data.steps.length ? data.steps[data.steps.length - 1].metrics : {};
    const saExtra =
      data.algorithm === "simulated_annealing"
        ? ` Đã chấp nhận ${lastMetrics.accepted_worse || 0} bước xấu/đi ngang và từ chối ${lastMetrics.rejected_moves || 0} bước.`
        : "";
    const isBm = data.algorithm === "local_beam";
    const memNote = isBm
      ? `giữ song song k = ${data.beam_config ? data.beam_config.k : 3} trạng thái.`
      : "chỉ giữ đúng 1 trạng thái trong bộ nhớ (O(1)).";
    const finalNode = data.final_node_id !== null && data.final_node_id !== undefined ? data.nodes[data.final_node_id] : null;
    if (data.status === "solved") {
      showAlert(
        "success",
        `${algoName} đạt ĐÍCH sau ${sm.solution_length} bước (chi phí ${sm.solution_cost}).`,
        `Đã xét ${sm.nodes_expanded} lượt, sinh ${sm.nodes_generated} nút, ${memNote}${saExtra}${hName}`
      );
    } else if (data.status === "local_max") {
      const valTxt = finalNode ? `VALUE = ${finalNode.value} (còn h = ${finalNode.h})` : "";
      showAlert(
        "warn",
        `${algoName} dừng ở cực trị địa phương / plateau (${valTxt}) — chưa đạt đích.`,
        `Không còn láng giềng nào có VALUE cao hơn current. Thử chuyển sang Simulated Annealing hoặc đổi heuristic mạnh hơn trong Tùy chọn.${hName}`
      );
    } else if (data.status === "cooled") {
      const valTxt = finalNode ? `VALUE = ${finalNode.value} (còn h = ${finalNode.h})` : "";
      showAlert(
        "warn",
        `${algoName} đã nguội hẳn (T ≤ min_temp) tại ${valTxt} mà chưa đạt đích.`,
        `Thử tăng T₀, tăng α gần 1 hơn, hoặc bấm "Seed mới" trong Tùy chọn.${saExtra}${hName}`
      );
    } else if (data.status === "limit_reached") {
      showAlert(
        "warn",
        `${algoName} chạm giới hạn an toàn ${payload.max_nodes} vòng lặp mà chưa đạt đích.`,
        `Tăng giới hạn an toàn, điều chỉnh T₀ / α, hoặc đổi seed trong Tùy chọn.${saExtra}${hName}`
      );
    }
  }

  async function runSearch(forceRun = false) {
    if (state.compare.enabled) return runCompare(forceRun);
    stopPlayback();
    hideAlert();
    state.pinnedNodeId = null;
    els.runBtn.disabled = true;
    els.runBtn.textContent = "Đang chạy...";

    try {
      const payload = buildPayload(forceRun);
      const edits = window.SearchWhatIf && window.SearchWhatIf.getEdits();
      if (edits) payload.program = edits;
      const algoName = ALGO_LABELS[state.algorithm].name;
      const data = await apiJson("/api/solve", {
        method: "POST",
        body: JSON.stringify(payload),
      });

      state.trace = data;
      state.currentStep = 0;
      state.treeAutoFit = true;
      resetPredictQuestions();
      if (window.SearchDebugger) window.SearchDebugger.onTrace();

      if (data.status === "unsolvable_blocked") {
        els.solvabilityChip.textContent = "Vô nghiệm ✕";
        els.solvabilityChip.className = "solvability-chip pill-rose";
        els.solvFormula.textContent = data.solvability.formula;
        els.solvExplanation.textContent = data.solvability.explanation;
        renderCodePanel(data.source_lines, 0, "failure", {});
        renderStep();
        showAlert(
          "",
          "Bảng này VÔ NGHIỆM (không thể đi tới đích)!",
          data.solvability.explanation,
          {
            label: `Vẫn chạy ${algoName} (giới hạn ${payload.max_nodes} nút)`,
            cls: "btn btn-danger btn-sm",
            onClick: () => runSearch(true),
          }
        );
        return;
      }

      if (data.status === "program_error") {
        showAlert("", "Chương trình đã sửa không chạy được", data.error.message);
      } else if (data.adversarial) {
        const st = data.adv_stats || {};
        showAlert(
          "success",
          `${algoName}: v* = ${data.root_value} · chọn nước đi '${data.best_action || "—"}'.`,
          `Đã mở ${st.expanded} nút, chấm ${st.leaves} lá` + (data.algorithm === "alpha_beta" ? `, cắt tỉa ✂ ${st.pruned} nhánh.` : ".")
        );
      } else if (data.csp) {
        const cs = data.csp_stats || {};
        if (data.status === "solved") {
          showAlert(
            "success",
            `${algoName} đã tô màu hợp lệ toàn bộ bản đồ (${data.num_colors} màu)!`,
            `Phép gán: ${cs.assigns} · Quay lui: ${cs.backtracks} · Kiểm tra ràng buộc: ${cs.checks} · Cắt tỉa miền: ${cs.pruned}.`
          );
        } else {
          showAlert(
            "warn",
            `${algoName} kết luận VÔ NGHIỆM với ${data.num_colors} màu.`,
            `Phép gán: ${cs.assigns} · Quay lui: ${cs.backtracks} · Kiểm tra ràng buộc: ${cs.checks} · Cắt tỉa miền: ${cs.pruned}. Thử chuyển sang 3 màu hoặc so sánh Backtracking vs Forward Check vs AC-3 (MAC).`
          );
        }
      } else if (data.belief_search) {
        const sm = data.summary;
        if (data.status === "solved") {
          showAlert(
            "success",
            `${algoName} giải được từ tập niềm tin |b₀| = ${data.initial_belief_size} (độ sâu ${sm.solution_length}).`,
            `Đã mở rộng ${sm.nodes_expanded} belief, sinh ${sm.nodes_generated} nút.`
          );
        } else {
          showAlert(
            "warn",
            `${algoName} không tìm được lời giải (max_depth = ${data.depth_limit}).`,
            data.problem === "npuzzle"
              ? "Thử tăng giới hạn độ sâu l hoặc đổi cảm biến sang 'Ô trống + ô bên phải' (nếu đang chọn 2 bảng cùng ô trống)."
              : "Thử tăng giới hạn độ sâu l trong Tùy chọn rồi chạy lại."
          );
        }
      } else if (data.and_or) {
        showAndOrAlert(data, algoName, payload);
      } else if (data.local_search) {
        showLocalAlert(data, algoName, payload);
      } else if (data.informed) {
        showInformedAlert(data, algoName, payload);
      } else if (data.iterative) {
        showIterativeAlert(data, algoName, payload);
      } else if (data.recursive && data.status === "cutoff") {
        showAlert(
          "warn",
          `DLS trả về CUTOFF với giới hạn l = ${data.depth_limit}.`,
          "Có nhánh bị cắt vì chạm giới hạn mà chưa thấy đích, nên chưa thể kết luận là vô nghiệm. Hãy tăng giới hạn l (trong Tùy chọn) hoặc dùng IDS để tự tăng dần."
        );
      } else if (data.recursive && data.status === "failure") {
        showAlert(
          "",
          `${algoName} trả về FAILURE: đã duyệt hết cây mà không nhánh nào bị cắt.`,
          data.solvability.explanation
        );
      } else if (data.recursive && data.status === "limit_reached") {
        showAlert(
          "warn",
          `${algoName} đã dừng ở giới hạn an toàn ${payload.max_nodes} nút mở rộng (hoặc dữ liệu từng bước quá lớn).`,
          data.config.graph_search
            ? "Giảm giới hạn l, hoặc tăng giới hạn an toàn trong Tùy chọn."
            : "Bạn đang tắt kiểm tra chu trình (đúng mã giả gốc nhưng chưa tối ưu): cây phình to vì cứ đi qua lại giữa các trạng thái cũ. Bật lại để so sánh."
        );
      } else if (data.recursive && data.status === "solved") {
        showAlert(
          data.config.graph_search ? "success" : "warn",
          `${algoName} tìm thấy lời giải ${data.summary.solution_length} bước${data.iterations ? ` ở vòng giới hạn l = ${data.iterations - 1}` : ""}.`,
          `Đã sinh ${data.summary.nodes_generated} nút, mở rộng ${data.summary.nodes_expanded} lần, ngăn xếp sâu nhất ${data.summary.max_frontier_size}.` +
            (data.config.graph_search ? " Đang bật kiểm tra chu trình (bản tối ưu)." : " Đang tắt kiểm tra chu trình (đúng mã giả gốc, chưa tối ưu).")
        );
      } else if (data.program && data.status === "limit_reached") {
        showAlert(
          "warn",
          `Bản đã sửa không dừng được: chạm giới hạn ${payload.max_nodes} nút mở rộng.`,
          "Thường là do thiếu một dòng chặn lặp (explored) hoặc dòng kiểm tra đích. Bước tới để xem nó lặp lại ở đâu."
        );
      } else if (data.program && data.status === "failure") {
        showAlert(
          "warn",
          "Bản đã sửa kết thúc mà không tìm thấy đích.",
          "Frontier cạn vì một dòng bạn đổi đã làm mất nút con. So với bản gốc ở bảng bên mã giả."
        );
      } else if (data.status === "limit_reached") {
        showAlert(
          "warn",
          `${algoName} đã dừng ở giới hạn an toàn ${payload.max_nodes} nút mở rộng.`,
          !data.config.graph_search
            ? "Bạn đang tắt Graph Search (Tree Search không lọc trùng), nên thuật toán cứ lặp lại các trạng thái cũ và cây phình to mãi. Hãy bước tới để quan sát vòng lặp!"
            : "Tăng giới hạn nút mở rộng (trong Tùy chọn) nếu muốn tìm tiếp tới đích."
        );
      } else if (data.status === "failure") {
        showAlert(
          "",
          `Frontier đã cạn — ${algoName} xác nhận bài toán KHÔNG CÓ LỜI GIẢI!`,
          data.solvability.explanation
        );
      } else if (data.status === "solved" && !data.config.graph_search) {
        showAlert(
          "warn",
          `Tìm thấy lời giải (${data.summary.solution_length} bước) ở chế độ Tree Search (không lọc trùng).`,
          `So sánh với Graph Search: đã sinh ${data.summary.nodes_generated} nút và đỉnh frontier là ${data.summary.max_frontier_size}.`
        );
      }

      renderSolutionStrip();
      renderStep();
      if (els.analysisCard.open) renderMemoryChart();
      if (window.SearchWhatIf) window.SearchWhatIf.onTrace(data);
    } catch (err) {
      showAlert("", "Không thể chạy thuật toán", err.message);
    } finally {
      els.runBtn.disabled = false;
      els.runBtn.textContent = "↻ Chạy lại";
    }
  }

  const ALGO_ORDER = [
    "bfs", "dfs", "ucs", "ucs_fast", "dls", "ids", "dls_it", "ids_it",
    "greedy", "astar", "rbfs", "hill_climbing", "simulated_annealing",
    "local_beam", "and_or",
  ];
  const ALGO_COLORS = {
    bfs: "#4f46e5", dfs: "#0d9488", ucs: "#ea580c", ucs_fast: "#9333ea",
    dls: "#0891b2", ids: "#db2777", dls_it: "#0369a1", ids_it: "#be185d",
    greedy: "#b45309", astar: "#15803d", rbfs: "#6d28d9",
    hill_climbing: "#d97706", simulated_annealing: "#e11d48",
    local_beam: "#0284c7", and_or: "#7c3aed",
    csp_bt: "#4f46e5", csp_fc: "#0d9488", csp_ac3: "#ea580c", csp_mac: "#9333ea",
    minimax: "#4f46e5", alpha_beta: "#15803d", expectimax: "#b45309",
  };
  const CSP_ORDER = ["csp_bt", "csp_fc", "csp_ac3", "csp_mac"];
  const ADV_ORDER = ["minimax", "alpha_beta", "expectimax"];
  // Mỗi loại bài toán chỉ so sánh được các thuật toán chạy được trên nó
  const compareList = () => (state.problem === "map_coloring" ? CSP_ORDER : state.problem === "adversarial" ? ADV_ORDER : ALGO_ORDER);
  const CMP_HEAD = 3;
  const CMP_TAIL = 4;

  function buildPayload(forceRun) {
    const t0Raw = Number(els.saT0Input.value);
    const alphaRaw = Number(els.saAlphaInput.value);
    const seedRaw = Math.round(Number(els.saSeedInput.value));
    const beamKRaw = Math.round(Number(els.beamKInput.value));
    const beamSeedRaw = Math.round(Number(els.beamSeedInput.value));
    const payload = {
      problem: state.problem,
      algorithm: state.algorithm,
      graph_search: els.graphSearchToggle.checked,
      early_goal_test: els.earlyGoalToggle.checked,
      max_nodes: Number(els.maxNodesInput.value) || 300,
      force_run: forceRun,
      depth_limit: Math.max(0, Math.min(30, Math.round(Number(els.depthLimitInput.value)))) || 0,
      sa_t0: Number.isFinite(t0Raw) ? Math.max(0.01, Math.min(1000, t0Raw)) : 2.0,
      sa_alpha: Number.isFinite(alphaRaw) ? Math.max(0.5, Math.min(0.9999, alphaRaw)) : 0.98,
      sa_seed: Number.isFinite(seedRaw) ? Math.max(0, Math.min(999999, seedRaw)) : 42,
      beam_k: Number.isFinite(beamKRaw) ? Math.max(1, Math.min(10, beamKRaw)) : 3,
      beam_seed: Number.isFinite(beamSeedRaw) ? Math.max(0, Math.min(999999, beamSeedRaw)) : 42,
      belief_mode: els.beliefModeSelect.value || (state.problem === "vacuum" ? "all" : "diff_blank"),
      sensor_mode: els.sensorModeSelect.value || "blank",
      csp_colors: Number(els.cspColorsSelect.value) || 3,
      csp_var_order: els.cspVarOrderSelect.value || "static",
    };
    if (els.heuristicSelect.value) payload.heuristic = els.heuristicSelect.value;
    if (state.problem === "vacuum") {
      payload.start_state = state.vacStart;
    } else if (state.problem === "map_coloring") {
      payload.map_id = state.mapId || "australia";
    } else if (state.problem === "adversarial") {
      payload.game_id = state.gameId || "aima_52";
    } else {
      payload.size = state.size;
      payload.start_board = state.startBoard;
      payload.target_board = state.targetBoard;
    }
    return payload;
  }

  const TICK_EVENTS = new Set(["dequeue", "hc_move", "sa_accept", "sa_accept_worse", "beam_select", "ao_or_call", "belief_shrink", "po_propagate", "csp_assign", "csp_backtrack", "csp_wipeout", "adv_call", "adv_leaf", "adv_prune"]);

  function deriveRun(algorithm, trace) {
    const steps = trace.steps;
    const dequeueIdx = [];
    steps.forEach((st, i) => {
      if (TICK_EVENTS.has(st.event_type)) dequeueIdx.push(i);
    });
    const n = dequeueIdx.length;
    const tickEnd = [n > 0 ? Math.max(0, dequeueIdx[0] - 1) : steps.length - 1];
    for (let k = 1; k <= n; k++) tickEnd.push((k < n ? dequeueIdx[k] : steps.length) - 1);
    const depthSeries = [0];
    for (let k = 1; k <= n; k++) depthSeries.push(trace.nodes[steps[dequeueIdx[k - 1]].cur_id].depth);
    const frontierSeries = tickEnd.map((idx) => steps[idx].frontier_ids.length);
    return { algorithm, trace, dequeueIdx, n, tickEnd, depthSeries, frontierSeries };
  }

  function resultLabel(status) {
    if (status === "solved") return { text: "✓ Tìm thấy", cls: "pill-emerald" };
    if (status === "local_max") return { text: "⚠ Kẹt cực trị / plateau", cls: "pill-amber" };
    if (status === "cooled") return { text: "❄ Đã nguội (chưa tới đích)", cls: "pill-amber" };
    if (status === "limit_reached") return { text: "⚠ Chạm giới hạn", cls: "pill-amber" };
    if (status === "cutoff") return { text: "⚠ Cutoff (chưa kết luận)", cls: "pill-amber" };
    return { text: "✕ Không có lời giải", cls: "pill-rose" };
  }

  const runKind = (r) => (r.trace.csp ? "csp" : r.trace.adversarial ? "adv" : "search");

  function cspAdvRows(kind) {
    if (kind === "csp") {
      const cs = (r) => r.trace.csp_stats || {};
      return [
        { label: "Kết quả", get: (r) => (r.trace.status === "solved" ? "✓ Tô xong" : r.trace.status === "failure" ? "✕ Vô nghiệm" : "⚠ Chạm giới hạn"), plain: true },
        { label: "Phép gán", get: (r) => cs(r).assigns, compare: true },
        { label: "Quay lui", get: (r) => cs(r).backtracks, compare: true },
        { label: "Kiểm tra ràng buộc", get: (r) => cs(r).checks, compare: true },
        { label: "Giá trị bị cắt khỏi miền", get: (r) => cs(r).pruned, compare: false },
      ];
    }
    const st = (r) => r.trace.adv_stats || {};
    return [
      { label: "Giá trị gốc v*", get: (r) => r.trace.root_value, compare: false },
      { label: "Nước đi chọn", get: (r) => r.trace.best_action, plain: true },
      { label: "Nút đã mở", get: (r) => st(r).expanded, compare: true },
      { label: "Lá đã chấm", get: (r) => st(r).leaves, compare: true },
      { label: "Nhánh bị cắt ✂", get: (r) => st(r).pruned, compare: false },
    ];
  }

  function cspAdvInsight(a, b) {
    const name = (r) => ALGO_LABELS[r.algorithm].name;
    const fewer = (label, va, vb) =>
      va === vb ? `Cả hai cùng ${va} ${label}.` : `${va < vb ? name(a) : name(b)} cần ít ${label} hơn (${Math.min(va, vb)} so với ${Math.max(va, vb)}).`;
    if (runKind(a) === "csp") {
      const [x, y] = [a.trace.csp_stats, b.trace.csp_stats];
      return [
        a.trace.status === "failure" && b.trace.status === "failure"
          ? "Cả hai đều kết luận bản đồ này vô nghiệm; khác nhau ở công sức bỏ ra để biết điều đó."
          : "Cả hai tìm ra cách tô hợp lệ; khác nhau ở công sức tìm kiếm.",
        fewer("phép gán", x.assigns, y.assigns),
        fewer("lần quay lui", x.backtracks, y.backtracks),
        fewer("lần kiểm tra ràng buộc", x.checks, y.checks),
        "Cắt tỉa miền (FC, AC-3, MAC) tốn thêm lần kiểm tra mỗi bước để đổi lấy ít nhánh sai hơn; trên bản đồ nhỏ chưa chắc đã lời.",
      ];
    }
    const [x, y] = [a.trace.adv_stats, b.trace.adv_stats];
    const lines = [];
    if (a.algorithm === "expectimax" || b.algorithm === "expectimax") {
      lines.push(
        `${name(a)} cho v* = ${a.trace.root_value}, ${name(b)} cho v* = ${b.trace.root_value}. Expectimax coi đối thủ chơi ngẫu nhiên (lấy kỳ vọng) thay vì chọn nước tệ nhất cho MAX, nên giá trị và nước đi có thể khác.`
      );
    } else {
      lines.push(`Cả hai cùng giá trị gốc v* = ${a.trace.root_value}: cắt tỉa Alpha-Beta không làm đổi kết quả Minimax.`);
    }
    lines.push(fewer("lá phải chấm", x.leaves, y.leaves));
    lines.push(fewer("nút phải mở", x.expanded, y.expanded));
    return lines;
  }

  function renderCompareSummary() {
    const runs = state.compare.runs;
    const bothSolved = runs.length === 2 && runs.every((r) => r.trace.status === "solved");
    const sm = (r) => r.trace.summary;
    const total = (r) => sm(r).skipped_explored + sm(r).skipped_frontier + (sm(r).skipped_stale || 0);
    const rows = [
      { label: "Kết quả", get: (r) => resultLabel(r.trace.status).text, plain: true },
      { label: "Độ dài lời giải (bước)", get: (r) => sm(r).solution_length, compare: true },
      { label: "Chi phí lời giải (g)", get: (r) => sm(r).solution_cost, compare: true },
      { label: "Nút đã mở rộng", get: (r) => sm(r).nodes_expanded, compare: true },
      { label: "Nút đã sinh", get: (r) => sm(r).nodes_generated, compare: true },
      { label: "Frontier lớn nhất", get: (r) => sm(r).max_frontier_size, compare: true },
      { label: "Nút bị bỏ qua", get: total, compare: false },
    ];

    const kind = runKind(runs[0]);
    const comparable = kind === "search" ? bothSolved : runs.every((r) => r.trace.status === runs[0].trace.status);
    const shownRows = kind === "search" ? rows : cspAdvRows(kind);
    let html = "<thead><tr><th></th>";
    for (const r of runs) html += `<th class="cmp-${r.algorithm}">${ALGO_LABELS[r.algorithm].name}</th>`;
    html += "</tr></thead><tbody>";
    for (const row of shownRows) {
      const vals = runs.map((r) => row.get(r));
      let bestIdx = -1;
      if (row.compare && comparable && vals[0] !== vals[1]) bestIdx = vals[0] < vals[1] ? 0 : 1;
      html += `<tr><td>${row.label}</td>`;
      vals.forEach((v, i) => {
        const shown = v === null || v === undefined ? "—" : v;
        html += `<td class="num${i === bestIdx ? " best" : ""}">${shown}</td>`;
      });
      html += "</tr>";
    }
    els.cmpSummary.innerHTML = html + "</tbody>";
  }

  function renderCompareInsight() {
    const [a, b] = state.compare.runs;
    const lines = [];
    const name = (r) => ALGO_LABELS[r.algorithm].name;
    const sm = (r) => r.trace.summary;

    if (runKind(a) !== "search") {
      els.cmpInsight.innerHTML = "";
      for (const text of cspAdvInsight(a, b)) {
        const li = document.createElement("li");
        li.textContent = text;
        els.cmpInsight.appendChild(li);
      }
      return;
    }

    for (const r of [a, b]) {
      const cfg = r.trace.config;
      if (r.trace.status === "limit_reached") {
        lines.push(
          cfg.graph_search || r.trace.local_search
            ? `${name(r)} chạm giới hạn ${cfg.max_nodes} vòng lặp mà chưa tìm thấy đích.`
            : `${name(r)} chạm giới hạn ${cfg.max_nodes} nút: Tree Search không nhớ trạng thái đã gặp nên cứ lặp lại mãi.`
        );
      } else if (r.trace.status === "local_max") {
        lines.push(`${name(r)} bị kẹt ở cực trị địa phương / plateau nên dừng sớm trước khi đạt đích.`);
      } else if (r.trace.status === "cooled") {
        lines.push(`${name(r)} giảm nhiệt độ về 0 trước khi chạm đích (thử tăng T₀, α hoặc đổi seed).`);
      } else if (r.trace.status === "failure") {
        lines.push(`${name(r)} đã duyệt hết mà không tìm thấy đích.`);
      }
    }

    if (a.trace.status === "solved" && b.trace.status === "solved") {
      const la = sm(a).solution_length;
      const lb = sm(b).solution_length;
      const ca = sm(a).solution_cost;
      const cb = sm(b).solution_cost;
      lines.push(
        la === lb
          ? `Cả hai cùng cho lời giải ${la} bước.`
          : `${la < lb ? name(a) : name(b)} cho lời giải ít bước hơn (${Math.min(la, lb)} so với ${Math.max(la, lb)} bước).`
      );
      if (ca === cb) {
        lines.push(`Cả hai cùng chi phí ${ca}.${[a, b].some((r) => isUcs(r.algorithm)) ? " UCS luôn tìm được lời giải có chi phí thấp nhất." : ""}${[a, b].some((r) => r.algorithm === "astar" || r.algorithm === "rbfs") ? " A* và RBFS cũng tối ưu khi heuristic chấp nhận được." : ""}`);
      } else {
        const cheaper = ca < cb ? a : b;
        const fewer = la < lb ? a : lb < la ? b : null;
        lines.push(
          fewer && fewer !== cheaper
            ? `${name(fewer)} ít bước hơn nhưng ĐẮT hơn: chi phí ${sm(fewer).solution_cost} so với ${sm(cheaper).solution_cost}. Ít bước chưa chắc rẻ hơn khi mỗi hành động có giá khác nhau.`
            : `${name(cheaper)} cho lời giải rẻ hơn: chi phí ${Math.min(ca, cb)} so với ${Math.max(ca, cb)}.`
        );
      }
      const ea = sm(a).nodes_expanded;
      const eb = sm(b).nodes_expanded;
      lines.push(
        ea === eb
          ? `Cả hai cùng mở rộng ${ea} nút.`
          : `${ea < eb ? name(a) : name(b)} mở rộng ít nút hơn (${Math.min(ea, eb)} so với ${Math.max(ea, eb)}), tức là nhanh hơn trong lần chạy này.`
      );
    } else if (a.trace.status === "solved" || b.trace.status === "solved") {
      const winner = a.trace.status === "solved" ? a : b;
      lines.push(`Chỉ ${name(winner)} tìm được lời giải (${sm(winner).solution_length} bước, chi phí ${sm(winner).solution_cost}).`);
    }

    const kinds = [a.algorithm, b.algorithm];
    if (kinds.includes("ucs") && kinds.includes("ucs_fast")) {
      const slide = a.algorithm === "ucs" ? a : b;
      const fast = slide === a ? b : a;
      lines.push(
        sm(slide).replaced === 0
          ? "Lần chạy này không có nút nào tìm được đường rẻ hơn tới một trạng thái đang chờ trong frontier, nên hai bản UCS chạy giống hệt nhau (bản tối ưu chỉ thêm vài dòng kiểm tra)."
          : `Bản slide thay ${sm(slide).replaced} nút trong frontier; bản tối ưu thêm nút mới, để ${sm(fast).replaced} nút cũ trong frontier và bỏ qua ${sm(fast).skipped_stale || 0} nút cũ khi pop.`
      );
    }

    const fa = sm(a).max_frontier_size;
    const fb = sm(b).max_frontier_size;
    lines.push(
      fa === fb
        ? `Cả hai cần frontier lớn nhất là ${fa} nút.`
        : `${fa < fb ? name(a) : name(b)} cần ít bộ nhớ hơn: frontier lớn nhất ${Math.min(fa, fb)} nút so với ${Math.max(fa, fb)}.`
    );

    els.cmpInsight.innerHTML = "";
    for (const text of lines) {
      const li = document.createElement("li");
      li.textContent = text;
      els.cmpInsight.appendChild(li);
    }
  }

  function buildCompareSides(problem, rooms) {
    const isVac = problem === "vacuum" && rooms === 2;
    els.cmpSides.innerHTML = "";
    state.compare.sides = state.compare.algos.map((algo) => {
      const labels = ALGO_LABELS[algo];
      const root = document.createElement("section");
      root.className = "cmp-side";
      root.style.setProperty("--algo-color", ALGO_COLORS[algo]);
      root.innerHTML = `
        <div class="cmp-head">
          <strong class="cmp-name">${labels.name}</strong>
          <span class="cmp-status status-pill pill-neutral">đang chạy</span>
          <span class="cmp-live"></span>
        </div>
        <div class="cmp-block">
          <div class="cmp-work-label">Cây tìm kiếm <span class="meta-muted">(số trong nút nhỏ = thứ tự mở rộng)</span></div>
          <svg class="cmp-tree"></svg>
        </div>
        <div class="cmp-block">
          <div class="block-head">
            <span class="block-title"><i class="dot dot-amber"></i>frontier <small>${labels.kind}</small> <span class="count-pill pill-amber cmp-fcount">0</span></span>
            <span class="queue-axis"><span class="axis-out">${labels.out}</span><span class="axis-in">${labels.in}</span></span>
          </div>
          <div class="queue-strip cmp-frontier"></div>
        </div>
        <div class="cmp-block">
          <div class="cmp-work-label"></div>
          ${isVac
            ? '<svg class="cmp-graph" viewBox="0 0 560 240"></svg>'
            : '<div class="cmp-boardwrap"><div class="puzzle-board cmp-board"></div></div>'}
        </div>
        <div class="cmp-solution hidden"></div>`;
      els.cmpSides.appendChild(root);
      const q = (sel) => root.querySelector(sel);
      return {
        root,
        status: q(".cmp-status"),
        live: q(".cmp-live"),
        tree: q(".cmp-tree"),
        frontier: q(".cmp-frontier"),
        fcount: q(".cmp-fcount"),
        workLabel: q(".cmp-block:nth-of-type(3) .cmp-work-label") || q(".cmp-work-label"),
        board: q(".cmp-board"),
        graph: q(".cmp-graph"),
        solution: q(".cmp-solution"),
      };
    });
    state.compare.sides.forEach((side) => {
      side.workLabel = side.root.querySelectorAll(".cmp-work-label")[1];
    });
  }

  function renderCompareSide(i, t) {
    const run = state.compare.runs[i];
    const side = state.compare.sides[i];
    const trace = run.trace;
    const nodes = trace.nodes;
    const labels = ALGO_LABELS[run.algorithm];
    const k = Math.min(t, run.n);
    const stepIdx = run.tickEnd[k];
    const step = trace.steps[stepIdx];
    const done = t >= run.n;
    const solved = trace.status === "solved";
    const cur = k >= 1 ? nodes[trace.steps[run.dequeueIdx[k - 1]].cur_id] : nodes[0];

    const res = !done ? { text: "đang chạy", cls: "pill-neutral" }
      : trace.adversarial && solved ? { text: "✓ Đã tính v*", cls: "pill-emerald" }
      : trace.csp && solved ? { text: "✓ Tô xong", cls: "pill-emerald" }
      : trace.csp && trace.status === "failure" ? { text: "✕ Vô nghiệm", cls: "pill-rose" }
      : resultLabel(trace.status);
    side.status.textContent = res.text;
    side.status.className = `cmp-status status-pill ${res.cls}`;
    const kind = runKind(run);
    side.live.textContent = kind === "csp"
      ? `gán ${step.metrics.assigns} · quay lui ${step.metrics.backtracks} · kiểm tra ${step.metrics.checks} · cắt ${step.metrics.pruned}`
      : kind === "adv"
      ? `mở ${step.metrics.expanded} · lá ${step.metrics.leaves_eval} · cắt ✂ ${step.metrics.pruned_branches}`
      : `mở rộng ${step.metrics.expanded} · sinh ${step.metrics.generated} · explored ${step.explored_ids.length} · bỏ qua ${step.metrics.skipped_explored + step.metrics.skipped_frontier}`;

    drawSearchTree(side.tree, trace, stepIdx, { transform: null, pinnedId: null, showPruned: true, interactive: false });

    const ids = step.frontier_ids;
    const fresh = new Set();
    if (k >= 1) {
      const startIdx = run.dequeueIdx[k - 1];
      for (const id of ids) {
        if (nodes[id].parent_id === cur.id && nodes[id].created_step > startIdx) fresh.add(id);
      }
    }
    const nextIdx = run.algorithm === "dfs" || kind !== "search" ? ids.length - 1 : 0;
    side.fcount.textContent = String(ids.length);
    renderCardStrip(side.frontier, ids, nodes, {
      head: CMP_HEAD,
      tail: CMP_TAIL,
      cost: isUcs(run.algorithm),
      emptyText: `${labels.container} rỗng.`,
      optsFor: (id, idx) => {
        if (fresh.has(id)) return { cls: "card-new", tag: { text: "MỚI", cls: "pill-emerald" }, highlight: true };
        const nd = nodes[id];
        if (nd.superseded_step !== null && nd.superseded_step !== undefined && nd.superseded_step <= stepIdx) {
          return { cls: "card-stale", tag: { text: "CŨ", cls: "pill-neutral" } };
        }
        if (idx === nextIdx) return { cls: "card-front", tag: { text: labels.next, cls: "pill-amber" } };
        return {};
      },
    });

    const goalNode = done && solved ? nodes[trace.solution_ids[trace.solution_ids.length - 1]] : null;
    const shown = goalNode || cur;
    if (side.graph) {
      drawVacuumGraph(side.graph, trace, stepIdx);
    } else {
      renderState(side.board, shown.state, {
        targetBoard: trace.target_board,
        boardCls: goalNode ? "board-goal" : null,
      });
    }
    const where = isUcs(run.algorithm) ? `g = ${shown.path_cost}` : `tầng ${shown.depth}`;
    const wasDiscarded = shown.discarded_step !== null && shown.discarded_step !== undefined && shown.discarded_step <= stepIdx;
    side.workLabel.textContent = goalNode
      ? `🎯 Nút đích #${shown.id} · ${where}`
      : k === 0
        ? `Nút gốc #${shown.id} · ${where}`
        : wasDiscarded
          ? `Nút CŨ #${shown.id} bị bỏ qua · ${where}`
          : `Nút vừa mở rộng #${shown.id} · ${where}`;

    if (done && solved && kind !== "search") {
      side.solution.textContent = kind === "csp"
        ? `Nghiệm: ${trace.solution_ids.slice(1).map((id) => nodes[id].action).join(" · ")}`
        : `Nước đi chọn: ${trace.best_action || "—"} (v* = ${trace.root_value})`;
      side.solution.classList.remove("hidden");
    } else if (done && solved) {
      const path = trace.solution_ids.slice(1).map((id) => MOVE_ARROWS[nodes[id].action] || nodes[id].action);
      side.solution.textContent = path.length
        ? `Lời giải (${path.length} bước, chi phí ${trace.summary.solution_cost}): ${path.join(" ")}`
        : "Nút gốc đã là đích (0 bước).";
      side.solution.classList.remove("hidden");
    } else {
      side.solution.classList.add("hidden");
    }
  }

  const CMP_CHART = { W: 360, H: 150, padL: 30, padR: 10, padT: 10, padB: 20 };

  function drawCompareChart(svg, getSeries, t) {
    const { W, H, padL, padR, padT, padB } = CMP_CHART;
    const NS = "http://www.w3.org/2000/svg";
    svg.innerHTML = "";
    const runs = state.compare.runs;
    const maxX = Math.max(1, state.compare.maxTick);
    let maxY = 1;
    for (const r of runs) for (const v of getSeries(r)) maxY = Math.max(maxY, v);
    const xOf = (i) => padL + (i / maxX) * (W - padL - padR);
    const yOf = (v) => padT + (1 - v / maxY) * (H - padT - padB);
    const mk = (tag, attrs) => {
      const el = document.createElementNS(NS, tag);
      for (const [key, val] of Object.entries(attrs)) el.setAttribute(key, String(val));
      return el;
    };

    for (const frac of [0, 0.5, 1]) {
      const v = Math.round(maxY * frac);
      const y = yOf(v);
      svg.appendChild(mk("line", { x1: padL, x2: W - padR, y1: y, y2: y, stroke: "#e2e8f0" }));
      const lbl = mk("text", { x: padL - 5, y: y + 3, "text-anchor": "end", "font-size": 9, fill: "#64748b" });
      lbl.textContent = String(v);
      svg.appendChild(lbl);
    }
    const xl = mk("text", { x: W / 2, y: H - 4, "text-anchor": "middle", "font-size": 9, fill: "#64748b" });
    xl.textContent = "lần mở rộng nút";
    svg.appendChild(xl);

    for (const r of runs) {
      const series = getSeries(r);
      const color = ALGO_COLORS[r.algorithm];
      svg.appendChild(
        mk("polyline", {
          fill: "none",
          stroke: color,
          "stroke-width": 2,
          points: series.map((v, i) => `${xOf(i).toFixed(1)},${yOf(v).toFixed(1)}`).join(" "),
        })
      );
      const last = series.length - 1;
      svg.appendChild(
        mk("circle", {
          cx: xOf(last),
          cy: yOf(series[last]),
          r: 4,
          fill: r.trace.status === "solved" ? color : "#ffffff",
          stroke: color,
          "stroke-width": 2,
        })
      );
    }

    svg.appendChild(
      mk("line", {
        x1: xOf(t),
        x2: xOf(t),
        y1: padT,
        y2: H - padB,
        stroke: "#0f172a",
        "stroke-width": 1.2,
        "stroke-dasharray": "3 2",
      })
    );
  }

  function renderCompare() {
    const cmp = state.compare;
    const maxTick = cmp.maxTick;
    state.currentStep = Math.max(0, Math.min(state.currentStep, maxTick));
    const t = state.currentStep;

    els.stepSlider.max = String(maxTick);
    els.stepSlider.value = String(t);
    els.stepCounter.textContent = `${t} / ${maxTick}`;
    els.firstBtn.disabled = els.prevBtn.disabled = t === 0;
    els.nextBtn.disabled = els.lastBtn.disabled = t === maxTick;
    els.solvabilityChip.classList.add("hidden");
    applyFocus(null);

    if (!cmp.runs.length) {
      els.eventBadge.textContent = "SO SÁNH";
      els.eventBadge.className = "status-pill pill-neutral";
      els.eventMessage.textContent = "Chưa có dữ liệu để so sánh.";
      return;
    }

    els.eventBadge.textContent = t === 0 ? "KHỞI TẠO" : `SAU ${t} LẦN MỞ RỘNG`;
    els.eventBadge.className = "status-pill pill-indigo";
    els.eventMessage.textContent = cmp.runs
      .map((run) => {
        const k = Math.min(t, run.n);
        return `${ALGO_LABELS[run.algorithm].name}: tầng ${run.depthSeries[k]}, frontier ${run.frontierSeries[k]}${t >= run.n && t > 0 ? " (xong)" : ""}`;
      })
      .join("   |   ");

    cmp.runs.forEach((_, i) => renderCompareSide(i, t));
    drawCompareChart(els.cmpDepthChart, (r) => r.depthSeries, t);
    drawCompareChart(els.cmpFrontierChart, (r) => r.frontierSeries, t);
  }

  async function runCompare(forceRun = false) {
    stopPlayback();
    hideAlert();
    els.runBtn.disabled = true;
    els.runBtn.textContent = "Đang chạy...";
    try {
      const base = buildPayload(forceRun);
      // Đổi bài toán khi đang so sánh: chọn lại cặp thuật toán hợp lệ cho bài mới
      if (!state.compare.algos.every((key) => compareList().includes(key))) {
        state.compare.algos = state.problem === "map_coloring" ? ["csp_bt", "csp_mac"]
          : state.problem === "adversarial" ? ["minimax", "alpha_beta"] : ["bfs", "dfs"];
      }
      syncComparePickers();
      const results = await Promise.all(
        state.compare.algos.map((algorithm) =>
          apiJson("/api/solve", { method: "POST", body: JSON.stringify({ ...base, algorithm }) })
        )
      );
      buildCompareSides(results[0].problem, results[0].rooms);

      if (results[0].status === "unsolvable_blocked") {
        state.compare.runs = [];
        state.compare.maxTick = 0;
        state.trace = { compare: true, steps: [{ is_macro: true }], nodes: [] };
        state.currentStep = 0;
        els.cmpSummary.innerHTML = "";
        els.cmpInsight.innerHTML = "";
        els.cmpSides.innerHTML = "";
        state.compare.sides = [];
        els.cmpDepthChart.innerHTML = "";
        els.cmpFrontierChart.innerHTML = "";
        renderStep();
        showAlert("", "Bảng này VÔ NGHIỆM (không thể đi tới đích)!", results[0].solvability.explanation, {
          label: `Vẫn so sánh (giới hạn ${base.max_nodes} nút)`,
          cls: "btn btn-danger btn-sm",
          onClick: () => runCompare(true),
        });
        return;
      }

      state.compare.runs = results.map((trace, i) => deriveRun(state.compare.algos[i], trace));
      state.compare.maxTick = Math.max(...state.compare.runs.map((r) => r.n));
      state.trace = {
        compare: true,
        steps: Array.from({ length: state.compare.maxTick + 1 }, () => ({ is_macro: true })),
        nodes: [],
      };
      state.currentStep = 0;
      renderCompareSummary();
      renderCompareInsight();
      renderCompareLegends();
      renderStep();
    } catch (err) {
      showAlert("", "Không thể so sánh", err.message);
    } finally {
      els.runBtn.disabled = false;
      els.runBtn.textContent = "↻ Chạy lại";
    }
  }

  function populateComparePickers() {
    syncComparePickers();
  }

  function syncComparePickers() {
    for (const sel of [els.cmpAlgoA, els.cmpAlgoB]) {
      sel.innerHTML = "";
      for (const key of compareList()) {
        const opt = document.createElement("option");
        opt.value = key;
        opt.textContent = ALGO_LABELS[key].name;
        sel.appendChild(opt);
      }
    }
    els.cmpAlgoA.value = state.compare.algos[0];
    els.cmpAlgoB.value = state.compare.algos[1];
  }

  function onComparePicked(side) {
    const picked = [els.cmpAlgoA.value, els.cmpAlgoB.value];
    if (picked[0] === picked[1]) {
      picked[1 - side] = compareList().find((key) => key !== picked[side]);
    }
    state.compare.algos = picked;
    syncComparePickers();
    if (state.compare.enabled) runCompare(false);
  }

  function renderCompareLegends() {
    for (const box of [els.cmpLegendDepth, els.cmpLegendFrontier]) {
      box.innerHTML = "";
      for (const algo of state.compare.algos) {
        const item = document.createElement("span");
        item.className = "cmp-legend-item";
        const dot = document.createElement("i");
        dot.style.background = ALGO_COLORS[algo];
        item.append(dot, document.createTextNode(ALGO_LABELS[algo].name));
        box.appendChild(item);
      }
    }
  }

  function setCompareMode(on) {
    stopPlayback();
    hideAlert();
    state.compare.enabled = on;
    document.querySelector(".app-shell").classList.toggle("compare-on", on);
    document.body.classList.toggle("compare-on", on);
    if (on) {
      state.compare.algos = isCsp(state.algorithm)
        ? (state.algorithm === "csp_bt" ? ["csp_bt", "csp_mac"] : ["csp_bt", state.algorithm])
        : isAdv(state.algorithm)
        ? (state.algorithm === "expectimax" ? ["minimax", "expectimax"] : ["minimax", "alpha_beta"])
        : isBeam(state.algorithm)
        ? ["hill_climbing", "local_beam"]
        : isLocal(state.algorithm)
        ? ["hill_climbing", "simulated_annealing"]
        : isAndOr(state.algorithm)
        ? ["dfs", "and_or"]
        : isUcs(state.algorithm)
        ? ["bfs", state.algorithm]
        : state.algorithm === "greedy" || state.algorithm === "astar"
        ? ["greedy", "astar"]
        : isRbfs(state.algorithm)
        ? ["astar", "rbfs"]
        : ["bfs", "dfs"];
      syncComparePickers();
      setPredictMode(false);
    }
    els.compareBtn.setAttribute("aria-pressed", String(on));
    els.compareBtn.classList.toggle("btn-primary", on);
    els.compareBtn.classList.toggle("btn-secondary", !on);
    state.trace = null;
    state.currentStep = 0;
    if (on) runCompare(false);
    else runSearch(false);
  }

  function activePredictQuestion() {
    const pr = state.predict;
    if (!pr.enabled || !pr.pending || pr.pending.stepIdx !== state.currentStep) return null;
    return pr.pending;
  }

  function questionBefore(idx) {
    const steps = state.trace.steps;
    const cur = steps[idx];
    const nxt = steps[idx + 1];
    if (!nxt || isLimited(state.trace.algorithm) || isRbfs(state.trace.algorithm) || isLocal(state.trace.algorithm) || isAndOr(state.trace.algorithm)) return null;
    if (nxt.event_type === "dequeue" && cur.frontier_ids.length > 1) {
      return { type: "pop", stepIdx: idx, answerId: nxt.cur_id, answered: false };
    }
    if (isBF(state.trace.algorithm)) return null;
    if (cur.event_type === "gen_child" && ["skip_explored", "skip_frontier", "check_pass", "dup_frontier"].includes(nxt.event_type)) {
      return {
        type: "dup",
        stepIdx: idx,
        childId: cur.candidate_id,
        answer: nxt.event_type === "check_pass" ? "new" : nxt.event_type === "dup_frontier" ? "frontier" : "dup",
        where: nxt.event_type === "skip_explored" ? "explored" : "frontier",
        collisionId: nxt.collision_id,
        answered: false,
      };
    }
    return null;
  }

  function syncPredictQuestion() {
    const pr = state.predict;
    if (!pr.enabled || !state.trace || state.trace.compare) {
      pr.pending = null;
      return;
    }
    if (pr.pending && pr.pending.stepIdx === state.currentStep) return;
    const q = questionBefore(state.currentStep);
    pr.pending = q && !pr.answered.has(`${q.stepIdx}:${q.type}`) ? q : null;
  }

  function resetPredictQuestions() {
    state.predict.pending = null;
    state.predict.answered.clear();
  }

  function flashCaption() {
    els.caption.classList.remove("flash");
    void els.caption.offsetWidth;
    els.caption.classList.add("flash");
  }

  function predictExplanation(q) {
    const algo = state.trace.algorithm;
    if (q.type === "pop") {
      const rule =
        algo === "dfs"
          ? "DFS lấy nút ở ĐỈNH ngăn xếp (vào gần đây nhất → ra trước, LIFO)."
          : isUcs(algo)
          ? "UCS lấy nút có chi phí g NHỎ NHẤT trong frontier (hòa thì nút vào hàng trước)."
          : algo === "greedy"
          ? "Greedy lấy nút có h NHỎ NHẤT (gần đích nhất theo ước lượng; hòa thì nút vào hàng trước)."
          : algo === "astar"
          ? "A* lấy nút có f = g + h NHỎ NHẤT (đã đi + còn phải đi theo ước lượng; hòa thì nút vào hàng trước)."
          : "BFS lấy nút ở ĐẦU hàng đợi (vào sớm nhất → ra trước, FIFO).";
      return q.skipped
        ? `Đáp án: #${q.answerId}. ${rule}`
        : q.correct
          ? `Đúng! #${q.answerId} sẽ được pop. ${rule}`
          : `Chưa đúng: bạn chọn #${q.choice}, đáp án là #${q.answerId}. ${rule}`;
    }
    const detail =
      q.answer === "dup"
        ? `#${q.childId} trùng với #${q.collisionId} ${q.where === "explored" ? "đã được mở rộng xong (nằm trong explored)" : "đang chờ sẵn trong frontier"} → bị bỏ qua.`
        : q.answer === "frontier"
        ? `#${q.childId} chưa explored nhưng cùng trạng thái với #${q.collisionId} đang chờ trong frontier → xét tiếp xem đường nào rẻ hơn.`
        : algo === "ucs_fast"
        ? `#${q.childId} chưa có trong explored → chưa bị bỏ qua, sẽ xét tiếp với best_cost.`
        : `#${q.childId} chưa có trong explored lẫn frontier → là trạng thái MỚI, sẽ được thêm vào.`;
    return q.skipped ? `Đáp án: ${detail}` : q.correct ? `Đúng! ${detail}` : `Chưa đúng. ${detail}`;
  }

  function answerPredict(choice, { skip = false } = {}) {
    const pr = state.predict;
    const q = activePredictQuestion();
    if (!q || q.answered) return;
    q.answered = true;
    q.choice = choice;
    q.skipped = skip;
    q.correct = !skip && (q.type === "pop" ? choice === q.answerId : choice === q.answer);
    pr.answered.add(`${q.stepIdx}:${q.type}`);
    if (!skip) {
      pr.score.total += 1;
      if (q.correct) pr.score.right += 1;
    }
    renderStep();
  }

  function renderPredictPrompt() {
    const pr = state.predict;
    els.caption.classList.remove("predict", "predict-right", "predict-wrong");
    els.predictActions.innerHTML = "";
    els.predictActions.classList.add("hidden");
    els.predictScore.classList.toggle("hidden", !pr.enabled || pr.score.total === 0);
    els.predictScore.textContent = `Đúng ${pr.score.right}/${pr.score.total}`;

    const q = activePredictQuestion();
    if (!q) return;
    const addBtn = (label, cls, onClick) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = `btn btn-sm ${cls}`;
      b.textContent = label;
      b.addEventListener("click", onClick);
      els.predictActions.appendChild(b);
    };

    if (!q.answered) {
      els.caption.classList.add("predict");
      els.eventBadge.textContent = "🎯 DỰ ĐOÁN";
      els.eventBadge.className = "status-pill pill-indigo";
      if (q.type === "pop") {
        els.eventMessage.textContent = "Nút nào sẽ được POP tiếp theo? Bấm vào một thẻ trong frontier.";
      } else {
        const algo = state.trace.algorithm;
        if (algo === "ucs") {
          els.eventMessage.textContent = `Nút con #${q.childId}: đã explored, đang chờ trong frontier, hay là trạng thái mới?`;
          addBtn("✗ Đã explored → bỏ qua", "btn-secondary", () => answerPredict("dup"));
          addBtn("🔁 Đã có trong frontier → so g", "btn-secondary", () => answerPredict("frontier"));
          addBtn("✓ Mới → thêm vào", "btn-secondary", () => answerPredict("new"));
        } else if (algo === "ucs_fast") {
          els.eventMessage.textContent = `Nút con #${q.childId} đã nằm trong explored hay chưa?`;
          addBtn("✗ Đã explored → bỏ qua", "btn-secondary", () => answerPredict("dup"));
          addBtn("✓ Chưa explored → xét tiếp", "btn-secondary", () => answerPredict("new"));
        } else {
          els.eventMessage.textContent = `Nút con #${q.childId} sẽ bị bỏ qua (trùng) hay là trạng thái mới?`;
          addBtn("✗ Trùng → bỏ qua", "btn-secondary", () => answerPredict("dup"));
          addBtn("✓ Mới → thêm vào", "btn-secondary", () => answerPredict("new"));
        }
      }
      addBtn("Bỏ qua", "btn-secondary", () => answerPredict(null, { skip: true }));
    } else {
      els.caption.classList.add(q.correct ? "predict-right" : q.skipped ? "predict" : "predict-wrong");
      els.eventBadge.textContent = q.skipped ? "ĐÁP ÁN" : q.correct ? "ĐÚNG ✓" : "CHƯA ĐÚNG ✗";
      els.eventBadge.className = `status-pill ${q.skipped ? "pill-indigo" : q.correct ? "pill-emerald" : "pill-rose"}`;
      els.eventMessage.textContent = predictExplanation(q);
      addBtn("Tiếp tục ▶", "btn-primary", () => stepBy(1));
    }
    els.predictActions.classList.remove("hidden");
  }

  function setPredictMode(on) {
    const pr = state.predict;
    pr.enabled = on;
    pr.pending = null;
    pr.answered.clear();
    pr.score = { right: 0, total: 0 };
    document.querySelector(".app-shell").classList.toggle("predict-on", on);
    document.body.classList.toggle("predict-on", on);
    els.predictBtn.setAttribute("aria-pressed", String(on));
    els.predictBtn.classList.toggle("btn-primary", on);
    els.predictBtn.classList.toggle("btn-secondary", !on);
    if (on) {
      state.stepMode = "micro";
      els.stepModeSelector.querySelectorAll(".seg-btn").forEach((b) => {
        b.classList.toggle("active", b.dataset.mode === "micro");
      });
      stopPlayback();
    }
    if (state.trace && !state.trace.compare) renderStep();
    else renderPredictPrompt();
  }

  const vacRooms = () => state.vacStart.dirt.length;

  function presetsFor(problem) {
    return state.presets.filter((q) => q.problem === problem && (problem !== "vacuum" || q.rooms === vacRooms()));
  }

  function defaultPresetFor(problem) {
    const list = presetsFor(problem);
    const n = vacRooms();
    const preferred = problem === "vacuum" ? (n === 2 ? "v_both_a" : `v${n}_all_left`) : "p8_branch";
    return list.find((q) => q.id === preferred) || list[0] || null;
  }

  function populatePresets() {
    els.presetSelect.innerHTML = "";
    for (const pr of presetsFor(state.problem)) {
      const opt = document.createElement("option");
      opt.value = pr.id;
      opt.textContent = pr.name;
      els.presetSelect.appendChild(opt);
    }
    const customOpt = document.createElement("option");
    customOpt.value = "__custom__";
    customOpt.textContent = "— Tùy biến —";
    els.presetSelect.appendChild(customOpt);
  }

  function syncVacuumControls() {
    const n = vacRooms();

    els.vacRoomsSelector.innerHTML = "";
    for (const count of state.vacuumRooms) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "seg-btn" + (count === n ? " active" : "");
      btn.dataset.rooms = String(count);
      btn.textContent = `${count} phòng`;
      els.vacRoomsSelector.appendChild(btn);
    }

    els.vacRobotSelector.innerHTML = "";
    for (let i = 0; i < n; i++) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "seg-btn" + (state.vacStart.robot === i ? " active" : "");
      btn.dataset.room = String(i);
      btn.textContent = `Robot ở ${ROOM_NAMES[i]}`;
      els.vacRobotSelector.appendChild(btn);
    }

    els.vacDirtToggles.innerHTML = "";
    state.vacStart.dirt.forEach((dirty, i) => {
      const label = document.createElement("label");
      label.className = "toggle-chip";
      const box = document.createElement("input");
      box.type = "checkbox";
      box.dataset.room = String(i);
      box.checked = dirty;
      const text = document.createElement("span");
      text.textContent = `Phòng ${ROOM_NAMES[i]} bẩn`;
      label.append(box, text);
      els.vacDirtToggles.appendChild(label);
    });
  }

  function applyPreset(preset) {
    if (preset.problem === "vacuum") {
      state.vacStart = { robot: preset.start_state.robot, dirt: preset.start_state.dirt.slice() };
      syncVacuumControls();
    } else if (preset.problem === "map_coloring") {
      state.mapId = preset.map_id || "australia";
      if (preset.num_colors) els.cspColorsSelect.value = String(preset.num_colors);
    } else if (preset.problem === "adversarial") {
      state.gameId = preset.game_id || "aima_52";
    } else {
      state.size = preset.size;
      els.sizeSelector.querySelectorAll(".seg-btn").forEach((btn) => {
        btn.classList.toggle("active", Number(btn.dataset.size) === preset.size);
      });
      state.startBoard = cloneBoard(preset.start_board);
      state.targetBoard = cloneBoard(preset.target_board);
    }
  }

  const BF_NOTES = {
    greedy:
      "Greedy best-first: hàng đợi ưu tiên theo <b>f = h</b> (chỉ nhìn còn bao xa). Nhanh nhưng <b>không đảm bảo tối ưu</b> vì bỏ qua chi phí đã đi. <b>reached</b> là tập trạng thái đã từng được sinh. Kiểm tra đích khi pop (Late Goal).",
    astar:
      "A*: hàng đợi ưu tiên theo <b>f = g + h</b>. Tối ưu khi h chấp nhận được. <b>reached</b> ghi g nhỏ nhất của mỗi trạng thái; nút cũ (g lớn hơn reached) được giữ lại trong hàng đợi và bị <b>bỏ qua khi pop</b>. Kiểm tra đích khi pop (Late Goal).",
    hill_climbing:
      "Hill-Climbing (Leo đồi – Steepest-Ascent): tối đa hóa <b>VALUE(s) = −h(s)</b>. Chỉ giữ 1 trạng thái <b>current</b> (bộ nhớ O(1)), luôn nhảy sang láng giềng tốt nhất và dừng ngay khi không còn láng giềng nào tốt hơn (dễ kẹt ở cực trị địa phương hoặc plateau).",
    simulated_annealing:
      "Simulated Annealing (Tôi luyện mô phỏng): chọn <b>ngẫu nhiên 1 láng giềng</b>. Nếu <b>ΔE = VALUE(next) − VALUE(current) &gt; 0</b> thì nhận luôn; ngược lại vẫn có thể nhận với xác suất <b>p = e^(ΔE / T)</b> khi nhiệt độ <b>T = T₀ · α^t</b> giảm dần để thoát cực trị địa phương.",
    local_beam:
      "Local Beam Search (Tìm kiếm chùm cục bộ): khởi tạo <b>k trạng thái ngẫu nhiên</b>, ở mỗi vòng sinh toàn bộ láng giềng không trùng của cả k trạng thái rồi giữ lại <b>top k</b> có <b>VALUE = −h</b> cao nhất.",
    and_or:
      "AND-OR Graph Search (AIMA mục 4.3): dùng cho môi trường <b>bất định</b> (Erratic Vacuum World — nút <b>AND</b> phải giải đủ mọi kết quả có thể) và trả về <b>kế hoạch có điều kiện</b>. Trên n-Puzzle tất định, mỗi nút AND chỉ có 1 nhánh.",
    sensorless_bfs:
      "Sensorless BFS (AIMA mục 4.4): agent <b>không có cảm biến</b>, tìm trên <b>tập niềm tin (belief state)</b> để ra chuỗi hành động chắc chắn đưa mọi trạng thái khả dĩ về đích.",
    sensorless_dfs:
      "Sensorless DFS (AIMA mục 4.4): duyệt sâu trên tập niềm tin kèm <b>best_depth</b> và giới hạn <b>max_depth</b>. Bộ nhớ thấp nhưng có thể đi vòng trước khi tìm ra đường.",
    po_bfs:
      "Partial-Observable BFS (AIMA mục 4.4): mở rộng theo lớp các belief được phân tách theo cảm biến và <b>lan truyền ngược lời giải</b> (propagate) về gốc ngay khi mọi nhánh con đã solved.",
    po_dfs:
      "Partial-Observable DFS (AIMA mục 4.4): tìm kiếm đệ quy <b>OR / AND</b> trên belief state — nút AND phải giải đủ mọi nhóm cảm biến trả về sau mỗi hành động.",
    csp_bt:
      "CSP Backtracking thuần (Russell Fig. 6.5): chọn từng biến chưa gán, thử từng màu không trùng hàng xóm đã gán; nếu bế tắc thì quay lui. Không cắt tỉa miền trước.",
    csp_fc:
      "CSP Forward Checking: sau mỗi phép gán, loại ngay màu xung đột khỏi miền các hàng xóm chưa gán. Nếu có biến bị rỗng miền (∅) thì quay lui sớm ngay lập tức.",
    csp_ac3:
      "CSP AC-3 tiền xử lý + Backtracking (Russell Fig. 6.3): chạy hàng đợi cung trên toàn đồ thị trước khi gán biến — phát hiện ngay mâu thuẫn trên các vùng đã khóa màu.",
    csp_mac:
      "CSP MAC (Maintaining Arc Consistency): sau mỗi phép gán, duy trì <b>nhất quán cung</b> bằng hàng đợi AC-3 để lan truyền cắt tỉa dây chuyền sang cả các biến chưa gán cách xa hơn.",
    minimax:
      "Minimax (Russell Fig. 5.3): người chơi <b>MAX (▲)</b> tối đa hóa utility, đối thủ <b>MIN (▼)</b> tối thiểu hóa utility trên toàn bộ cây trò chơi.",
    alpha_beta:
      "Alpha-Beta Pruning (Russell Fig. 5.7): cho cùng kết quả như Minimax nhưng duy trì cửa sổ <b>[α, β]</b> và cắt bỏ nhánh thừa ngay khi <b>v ≥ β</b> (ở MAX) hoặc <b>v ≤ α</b> (ở MIN).",
    expectimax:
      "Expectimax (Russell 5.5): thay đối thủ MIN bằng nút <b>CHANCE (●)</b> tính giá trị kỳ vọng <b>E[v] = Σ p · v</b> theo phân phối xác suất.",
  };
  const algorithm_note = (algorithm) => BF_NOTES[algorithm];

  function populateHeuristics() {
    const list = state.heuristics[state.problem] || [];
    const sel = els.heuristicSelect;
    const previous = sel.value;
    const signature = list.map((h) => h.id).join("|");
    if (sel.dataset.signature !== signature) {
      sel.innerHTML = "";
      for (const h of list) {
        const opt = document.createElement("option");
        opt.value = h.id;
        opt.textContent = h.label;
        sel.appendChild(opt);
      }
      sel.dataset.signature = signature;
      if (list.some((h) => h.id === previous)) sel.value = previous;
    }
    const chosen = list.find((h) => h.id === sel.value) || list[0];
    els.heuristicHint.textContent = chosen ? chosen.description : "";
  }

  function updateAlgoLabels() {
    const labels = ALGO_LABELS[state.algorithm];
    els.codeTitle.textContent = `Mã giả ${labels.name}`;
    els.frontierKind.textContent = labels.kind;
    els.axisOut.textContent = labels.out;
    els.axisIn.textContent = labels.in;
    els.algoSelector.querySelectorAll(".seg-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.algo === state.algorithm);
    });
    const ucs = isUcs(state.algorithm);
    const rec = isRec(state.algorithm);
    const it = isIt(state.algorithm);
    const bf = isBF(state.algorithm);
    const rbfs = isRbfs(state.algorithm);
    const local = isLocal(state.algorithm);
    const andOr = isAndOr(state.algorithm);
    const belief = isBelief(state.algorithm);
    const po = isPo(state.algorithm);
    const csp = isCsp(state.algorithm);
    const adv = isAdv(state.algorithm);
    const inf = bf || rbfs;
    const limited = rec || it;
    els.graphSearchToggle.disabled = ucs || local || andOr || belief || csp || adv;
    els.graphSearchToggle.closest(".option-toggle").classList.toggle("is-locked", ucs || local || andOr || belief || csp || adv);
    els.earlyGoalToggle.disabled = ucs || limited || inf || local || andOr || belief || csp || adv;
    els.earlyGoalToggle.closest(".option-toggle").classList.toggle("is-locked", ucs || limited || inf || local || andOr || belief || csp || adv);
    els.ucsOptionNote.classList.toggle("hidden", !ucs);
    els.recOptionNote.classList.toggle("hidden", !limited);
    els.infOptionNote.classList.toggle("hidden", !inf && !local && !andOr && !belief && !csp && !adv);
    els.heuristicBlock.classList.toggle("hidden", !inf && !local);
    els.saOptionsBlock.classList.toggle("hidden", state.algorithm !== "simulated_annealing");
    els.beamOptionsBlock.classList.toggle("hidden", state.algorithm !== "local_beam");
    els.beliefOptionsBlock.classList.toggle("hidden", !belief);
    els.cspOptionsBlock.classList.toggle("hidden", !csp);
    els.sensorModeWrap.classList.toggle("hidden", !(po && state.problem === "npuzzle"));
    if (belief) populateBeliefModes();
    if (inf || local || andOr || belief || csp || adv) {
      els.infOptionNote.innerHTML = rbfs
        ? "RBFS là best-first <b>đệ quy</b>: chỉ giữ MỘT đường đi trong bộ nhớ. Khi f của nhánh đang đi vượt <b>alternative</b> (nhánh anh em tốt nhì) nó <b>quay lui</b>, quên nhánh nhưng ghi nhớ f tốt nhất của nhánh đó, và có thể phải sinh lại nó sau. Kiểm tra đích khi gọi (Late Goal)."
        : algorithm_note(state.algorithm);
    }
    populateHeuristics();
    if (limited) {
      els.recOptionNote.innerHTML = it
        ? "DLS lặp và IDS lặp <b>không đệ quy</b>: một vòng <code>while frontier</code> với ba mảng <b>frontier</b> (ngăn xếp), <b>seen</b> (trạng thái đang chờ trong frontier → tầng) và <b>explored</b> (trạng thái đã xét xong → tầng). Ô bên dưới bật explored + seen (bản tối ưu); tắt đi là Tree Search, mọi nút con đều được push (chưa tối ưu)."
        : "DLS và IDS là thuật toán <b>đệ quy</b>: không có frontier, <b>ngăn xếp lời gọi</b> thay thế nó. Ô bên dưới bật <b>kiểm tra chu trình</b> (bản tối ưu); tắt đi là đúng mã giả gốc (bản chưa tối ưu).";
    }
    els.depthLimitBlock.classList.toggle("hidden", state.algorithm !== "dls" && state.algorithm !== "dls_it" && !andOr && state.algorithm !== "sensorless_dfs" && !po);
    if (els.depthLimitHint) {
      els.depthLimitHint.textContent = andOr
        ? "số hành động tối đa trên mỗi nhánh (AND-OR dừng khi len(path) ≥ l)"
        : belief
        ? "giới hạn độ sâu l cho tìm kiếm trên tập niềm tin (khuyến nghị 6)"
        : "tầng (IDS tự tăng 0, 1, 2, ...)";
    }
    els.graphSearchLabel.textContent = it
      ? "Dùng explored + seen"
      : bf
      ? "Dùng reached"
      : rbfs
      ? "Kiểm tra chu trình trên đường đi"
      : rec
      ? "Kiểm tra chu trình (is_cycle)"
      : "Graph Search";
    els.graphSearchHint.textContent = bf
      ? "Bỏ qua nút con có trạng thái đã có trong reached (A* vẫn nhận lại đường rẻ hơn). Tắt đi là Tree Search: Greedy lặp vô tận trên các trạng thái cũ."
      : rbfs
      ? "Bỏ qua nút con trùng một trạng thái đang nằm trên đường đi hiện tại. Tắt đi là đúng mã giả gốc (chưa tối ưu)."
      : it
      ? "Không push child đã có trong explored hoặc seen ở tầng ≤ (đường ngắn hơn thì nhận lại). Tắt đi là Tree Search (chưa tối ưu)."
      : rec
      ? "Bỏ qua nút con trùng một tổ tiên trên đường đi hiện tại. Tắt đi là đúng mã giả gốc (chưa tối ưu)."
      : "Bỏ qua trạng thái đã gặp. Tắt đi để thấy cây phình to (Tree Search).";
    els.exploredKind.textContent = labels.explored || "đã mở rộng xong";
    document.getElementById("legendFrontier").textContent = state.algorithm === "local_beam" ? "Trong beam (top k)" : local ? "Trạng thái current" : andOr || po ? "Ngăn xếp / hàng đợi belief" : belief ? "Belief chờ xét" : rec || rbfs ? "Trên ngăn xếp lời gọi" : it ? "Trên ngăn xếp" : bf ? "Trong hàng đợi ưu tiên" : "Trong frontier";
    document.getElementById("legendExplored").textContent = state.algorithm === "local_beam" ? "Bị loại khỏi beam" : local ? "Quỹ đạo đã đi" : andOr || belief ? "Đã xét xong" : rbfs ? "Đã quay lui (bị quên)" : rec ? "Đã trả về xong" : it || bf ? "Đã mở rộng" : "Đã duyệt";
    els.kpiMaxFrontierLabel.textContent = limited || rbfs || local || andOr || belief ? labels.frontierTitle : "Hàng đợi dài nhất";
    els.seenTitle.textContent = bf ? "reached" : "seen";
    els.seenKind.textContent = bf
      ? state.algorithm === "astar" ? "trạng thái → g nhỏ nhất đã thấy" : "các trạng thái đã từng được sinh"
      : "trạng thái đang chờ trong frontier → tầng";
    if (window.SearchWhatIf) window.SearchWhatIf.reset();
  }

  function populateBeliefModes() {
    const sel = els.beliefModeSelect;
    const items = state.problem === "vacuum"
      ? [
          { id: "all", label: "Tất cả trạng thái (mù hoàn toàn — 8 với 2 phòng)" },
          { id: "obs_current", label: "Khớp cảm biến vị trí hiện tại" },
        ]
      : [
          { id: "diff_blank", label: "2 bảng khác vị trí ô trống ((2,1) & (1,2))" },
          { id: "same_blank", label: "2 bảng cùng ô trống (1,1) — kiểm chứng cảm biến" },
          { id: "three_boards", label: "3 bảng khả dĩ (quan sát belief thu gọn)" },
          { id: "current", label: "Bảng hiện tại + 1 bước trượt kế bên" },
        ];
    const sig = state.problem + "|" + items.map((x) => x.id).join(",");
    if (sel.dataset.signature !== sig) {
      sel.innerHTML = "";
      for (const item of items) {
        const opt = document.createElement("option");
        opt.value = item.id;
        opt.textContent = item.label;
        sel.appendChild(opt);
      }
      sel.dataset.signature = sig;
    }
  }

  async function setProblem(problem, { run = true } = {}) {
    state.problem = problem;
    if (problem === "map_coloring" && !isCsp(state.algorithm)) {
      state.algorithm = "csp_bt";
      updateAlgoLabels();
    } else if (problem === "adversarial" && !isAdv(state.algorithm)) {
      state.algorithm = "minimax";
      updateAlgoLabels();
    } else if (problem !== "map_coloring" && problem !== "adversarial" && (isCsp(state.algorithm) || isAdv(state.algorithm))) {
      state.algorithm = "bfs";
      updateAlgoLabels();
    }
    populateHeuristics();
    populateBeliefModes();
    els.sensorModeWrap.classList.toggle("hidden", !(isPo(state.algorithm) && problem === "npuzzle"));
    els.problemSelector.querySelectorAll(".seg-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.problem === problem);
    });
    document.querySelectorAll(".np-only").forEach((el) => el.classList.toggle("hidden", problem !== "npuzzle"));
    document.querySelectorAll(".vac-only").forEach((el) => el.classList.toggle("hidden", problem !== "vacuum"));
    populatePresets();
    const def = defaultPresetFor(problem);
    if (def) {
      els.presetSelect.value = def.id;
      applyPreset(def);
    }
    if (run) await runSearch(false);
  }

  async function setVacRooms(count) {
    if (count === vacRooms()) return;
    stopPlayback();
    state.vacStart = { robot: 0, dirt: Array(count).fill(true) };
    populatePresets();
    const def = defaultPresetFor("vacuum");
    if (def) {
      els.presetSelect.value = def.id;
      applyPreset(def);
    } else {
      syncVacuumControls();
    }
    await runSearch(false);
  }

  function onVacuumStartEdited() {
    syncVacuumControls();
    els.presetSelect.value = "__custom__";
    runSearch(false);
  }

  function stepBy(delta, invert = false) {
    const macro = (state.stepMode === "macro") !== invert;
    if (macro) stepMacro(delta);
    else stepMicro(delta);
  }

  function moveStep(delta, macro) {
    if (!state.trace || !state.trace.steps.length) return false;
    const q = activePredictQuestion();
    if (delta > 0 && !macro && q && !q.answered) {
      flashCaption();
      return false;
    }
    const steps = state.trace.steps;
    let idx = state.currentStep + delta;
    if (macro) {
      while (idx > 0 && idx < steps.length - 1 && !steps[idx].is_macro) idx += delta;
    }
    const next = Math.max(0, Math.min(steps.length - 1, idx));
    if (next === state.currentStep) return false;
    state.currentStep = next;
    renderStep();
    return true;
  }

  function stepMicro(delta) {
    if (!state.trace || !state.trace.steps.length) return;
    stopPlayback();
    moveStep(delta, false);
  }

  function stepMacro(delta) {
    if (!state.trace || !state.trace.steps.length) return;
    stopPlayback();
    moveStep(delta, true);
  }

  async function doShuffle() {
    stopPlayback();
    try {
      const steps = Math.max(1, Math.min(30, Number(els.shuffleSteps.value) || 5));
      els.shuffleSteps.value = String(steps);
      const data = await apiJson("/api/shuffle", {
        method: "POST",
        body: JSON.stringify({
          size: state.size,
          steps,
          target_board: state.targetBoard,
        }),
      });
      state.startBoard = data.start_board;
      state.targetBoard = data.target_board;
      els.presetSelect.value = "__custom__";
      await runSearch(false);
    } catch (err) {
      showAlert("", "Lỗi xáo trộn bảng", err.message);
    }
  }

  function getDraftBoard() {
    return state.editor.activeTarget === "start"
      ? state.editor.draftStart
      : state.editor.draftTarget;
  }

  function setDraftBoard(board) {
    if (state.editor.activeTarget === "start") {
      state.editor.draftStart = board;
    } else {
      state.editor.draftTarget = board;
    }
  }

  async function refreshEditorStatus() {
    try {
      const res = await apiJson("/api/check", {
        method: "POST",
        body: JSON.stringify({
          start_board: state.editor.draftStart,
          target_board: state.editor.draftTarget,
        }),
      });
      const solv = res.solvability;
      els.editorStatus.className = `editor-status ${solv.solvable ? "ok" : "err"}`;
      els.editorStatus.textContent = solv.explanation;
      els.applyEditorBtn.disabled = false;
    } catch (err) {
      els.editorStatus.className = "editor-status err";
      els.editorStatus.textContent = err.message;
      els.applyEditorBtn.disabled = true;
    }
  }

  function renderEditorBoard() {
    const board = getDraftBoard();
    const size = board.length;
    els.editorBoardWrap.innerHTML = "";
    els.editorBoardWrap.style.gridTemplateColumns = `repeat(${size}, auto)`;

    let br = 0;
    let bc = 0;
    for (let r = 0; r < size; r++) {
      for (let c = 0; c < size; c++) {
        if (board[r][c] === 0) {
          br = r;
          bc = c;
        }
      }
    }

    for (let r = 0; r < size; r++) {
      for (let c = 0; c < size; c++) {
        const val = board[r][c];
        if (state.editor.mode === "slide") {
          const btn = document.createElement("button");
          btn.type = "button";
          const adjacent = Math.abs(r - br) + Math.abs(c - bc) === 1;
          btn.className = "editor-tile-btn" + (val === 0 ? " blank" : adjacent ? " movable" : "");
          btn.textContent = val === 0 ? "0" : String(val);
          if (adjacent) {
            btn.addEventListener("click", () => {
              board[br][bc] = val;
              board[r][c] = 0;
              renderEditorBoard();
              refreshEditorStatus();
            });
          }
          els.editorBoardWrap.appendChild(btn);
        } else {
          const inp = document.createElement("input");
          inp.type = "number";
          inp.className = "editor-tile-input";
          inp.min = "0";
          inp.max = String(size * size - 1);
          inp.value = String(val);
          inp.addEventListener("input", () => {
            const parsed = Number.parseInt(inp.value, 10);
            board[r][c] = Number.isNaN(parsed) ? -1 : parsed;
            refreshEditorStatus();
          });
          els.editorBoardWrap.appendChild(inp);
        }
      }
    }
  }

  function openEditorModal() {
    stopPlayback();
    state.editor.draftStart = cloneBoard(state.startBoard);
    state.editor.draftTarget = cloneBoard(state.targetBoard);
    state.editor.activeTarget = "start";
    els.editorModal.querySelectorAll(".editor-tabs .seg-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.target === "start");
    });
    renderEditorBoard();
    refreshEditorStatus();
    els.editorModal.classList.remove("hidden");
  }

  function closeEditorModal() {
    els.editorModal.classList.add("hidden");
  }

  function setupEventListeners() {
    els.sizeSelector.addEventListener("click", (e) => {
      const btn = e.target.closest(".seg-btn");
      if (!btn) return;
      const newSize = Number(btn.dataset.size);
      if (newSize !== state.size) {
        setSize(newSize, true);
        runSearch(false);
      }
    });

    els.compareBtn.addEventListener("click", () => setCompareMode(!state.compare.enabled));
    els.predictBtn.addEventListener("click", () => setPredictMode(!state.predict.enabled));
    for (const chart of [els.cmpDepthChart, els.cmpFrontierChart]) {
      chart.addEventListener("click", (e) => {
        if (!state.compare.enabled || !state.compare.runs.length) return;
        const rect = chart.getBoundingClientRect();
        const { W, padL, padR } = CMP_CHART;
        const x = ((e.clientX - rect.left) / rect.width) * W;
        const norm = Math.max(0, Math.min(1, (x - padL) / (W - padL - padR)));
        stopPlayback();
        state.currentStep = Math.round(norm * state.compare.maxTick);
        renderStep();
      });
    }

    els.problemSelector.addEventListener("click", (e) => {
      const btn = e.target.closest(".seg-btn");
      if (!btn || btn.dataset.problem === state.problem) return;
      stopPlayback();
      setProblem(btn.dataset.problem);
    });

    els.algoSelector.addEventListener("click", (e) => {
      const btn = e.target.closest(".seg-btn");
      if (!btn || btn.dataset.algo === state.algorithm) return;
      state.algorithm = btn.dataset.algo;
      if (isCsp(state.algorithm) && state.problem !== "map_coloring") {
        setProblem("map_coloring", { run: false });
      } else if (isAdv(state.algorithm) && state.problem !== "adversarial") {
        setProblem("adversarial", { run: false });
      } else if (!isCsp(state.algorithm) && !isAdv(state.algorithm) && (state.problem === "map_coloring" || state.problem === "adversarial")) {
        setProblem("npuzzle", { run: false });
      }
      if ((state.algorithm === "and_or" || isBelief(state.algorithm)) && Number(els.depthLimitInput.value) < 5) {
        els.depthLimitInput.value = "6";
      }
      if (window.SearchWhatIf) window.SearchWhatIf.reset();
      updateAlgoLabels();
      runSearch(false);
    });
    els.beliefModeSelect.addEventListener("change", () => runSearch(false));
    els.sensorModeSelect.addEventListener("change", () => runSearch(false));
    els.cspColorsSelect.addEventListener("change", () => runSearch(false));
    els.cspVarOrderSelect.addEventListener("change", () => runSearch(false));

    els.vacRoomsSelector.addEventListener("click", (e) => {
      const btn = e.target.closest(".seg-btn");
      if (!btn) return;
      setVacRooms(Number(btn.dataset.rooms));
    });
    els.vacRobotSelector.addEventListener("click", (e) => {
      const btn = e.target.closest(".seg-btn");
      if (!btn) return;
      state.vacStart.robot = Number(btn.dataset.room);
      onVacuumStartEdited();
    });
    els.vacDirtToggles.addEventListener("change", (e) => {
      const box = e.target.closest("input[type=checkbox]");
      if (!box) return;
      state.vacStart.dirt[Number(box.dataset.room)] = box.checked;
      onVacuumStartEdited();
    });
    els.cmpAlgoA.addEventListener("change", () => onComparePicked(0));
    els.cmpAlgoB.addEventListener("change", () => onComparePicked(1));

    els.presetSelect.addEventListener("change", () => {
      const preset = state.presets.find((q) => q.id === els.presetSelect.value);
      if (!preset) return;
      applyPreset(preset);
      runSearch(false);
    });

    els.shuffleBtn.addEventListener("click", doShuffle);
    els.runBtn.addEventListener("click", () => runSearch(false));
    els.depthLimitInput.addEventListener("change", () => runSearch(false));
    els.depthCard.addEventListener("toggle", () => {
      if (!state.trace || state.trace.compare || !state.trace.steps.length) return;
      renderDepthTable(state.trace.steps[state.currentStep], state.trace);
    });
    els.graphSearchToggle.addEventListener("change", () => {
      if (window.SearchWhatIf) window.SearchWhatIf.reset();
      runSearch(false);
    });
    els.heuristicSelect.addEventListener("change", () => {
      populateHeuristics();
      if (usesHeuristic(state.algorithm) || (state.compare.enabled && state.compare.algos.some(usesHeuristic))) runSearch(false);
    });
    for (const inp of [els.saT0Input, els.saAlphaInput, els.saSeedInput]) {
      inp.addEventListener("change", () => {
        if (state.algorithm === "simulated_annealing" || (state.compare.enabled && state.compare.algos.includes("simulated_annealing"))) {
          runSearch(false);
        }
      });
    }
    els.saRandSeedBtn.addEventListener("click", () => {
      els.saSeedInput.value = String(Math.floor(Math.random() * 900000) + 1);
      if (state.algorithm === "simulated_annealing" || (state.compare.enabled && state.compare.algos.includes("simulated_annealing"))) {
        runSearch(false);
      }
    });
    for (const inp of [els.beamKInput, els.beamSeedInput]) {
      inp.addEventListener("change", () => {
        if (state.algorithm === "local_beam" || (state.compare.enabled && state.compare.algos.includes("local_beam"))) {
          runSearch(false);
        }
      });
    }
    els.beamRandSeedBtn.addEventListener("click", () => {
      els.beamSeedInput.value = String(Math.floor(Math.random() * 900000) + 1);
      if (state.algorithm === "local_beam" || (state.compare.enabled && state.compare.algos.includes("local_beam"))) {
        runSearch(false);
      }
    });
    els.localChartSvg.addEventListener("click", (e) => {
      if (!state.trace || state.trace.steps.length <= 1) return;
      const rect = els.localChartSvg.getBoundingClientRect();
      const relX = (e.clientX - rect.left) / rect.width;
      const padRatioL = 42 / 640;
      const padRatioR = 16 / 640;
      const norm = Math.max(0, Math.min(1, (relX - padRatioL) / (1 - padRatioL - padRatioR)));
      stopPlayback();
      state.currentStep = Math.round(norm * (state.trace.steps.length - 1));
      renderStep();
    });
    els.earlyGoalToggle.addEventListener("change", () => {
      if (window.SearchWhatIf) window.SearchWhatIf.reset();
      runSearch(false);
    });

    els.firstBtn.addEventListener("click", () => {
      stopPlayback();
      state.currentStep = 0;
      renderStep();
    });
    els.lastBtn.addEventListener("click", () => {
      if (!state.trace || !state.trace.steps.length) return;
      stopPlayback();
      state.currentStep = state.trace.steps.length - 1;
      renderStep();
    });
    els.prevBtn.addEventListener("click", () => stepBy(-1));
    els.nextBtn.addEventListener("click", () => stepBy(1));
    els.playBtn.addEventListener("click", togglePlayback);

    els.stepModeSelector.addEventListener("click", (e) => {
      const btn = e.target.closest(".seg-btn");
      if (!btn) return;
      state.stepMode = btn.dataset.mode;
      els.stepModeSelector.querySelectorAll(".seg-btn").forEach((b) => {
        b.classList.toggle("active", b === btn);
      });
    });

    els.analysisCard.addEventListener("toggle", () => {
      if (!els.analysisCard.open || !state.trace) return;
      renderMemoryChart();
    });

    els.optionsBtn.addEventListener("click", () => {
      const open = els.optionsPanel.classList.toggle("hidden") === false;
      els.optionsBtn.setAttribute("aria-expanded", String(open));
    });

    els.stepSlider.addEventListener("input", () => {
      stopPlayback();
      state.currentStep = Number(els.stepSlider.value) || 0;
      renderStep();
    });

    els.speedSelect.addEventListener("change", () => {
      if (state.playTimer !== null) {
        stopPlayback();
        togglePlayback();
      }
    });

    document.querySelectorAll(".tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const tab = btn.dataset.tab;
        state.activeTab = tab;
        document.querySelectorAll(".tab-btn").forEach((b) => {
          const active = b.dataset.tab === tab;
          b.classList.toggle("active", active);
          b.setAttribute("aria-selected", String(active));
        });
        document.querySelectorAll(".tab-panel").forEach((p) => {
          p.classList.toggle("active", p.id === `tab-${tab}`);
        });
        if (tab === "tree") {
          fitTreeToViewport();
        } else if (tab === "telemetry") {
          renderMemoryChart();
        }
      });
    });

    els.closePinnedBtn.addEventListener("click", () => {
      state.pinnedNodeId = null;
      renderPinnedNode();
      if (state.activeTab === "tree") renderSearchTree();
    });
    els.jumpCreatedBtn.addEventListener("click", () => {
      if (!state.trace || state.pinnedNodeId === null) return;
      const node = state.trace.nodes[state.pinnedNodeId];
      if (node && node.created_step !== null) {
        stopPlayback();
        state.currentStep = node.created_step;
        renderStep();
      }
    });
    els.jumpExpandedBtn.addEventListener("click", () => {
      if (!state.trace || state.pinnedNodeId === null) return;
      const node = state.trace.nodes[state.pinnedNodeId];
      if (node && node.expanded_step !== null) {
        stopPlayback();
        state.currentStep = node.expanded_step;
        renderStep();
      }
    });

    els.showPrunedToggle.addEventListener("change", renderSearchTree);
    els.treeZoomIn.addEventListener("click", () => {
      state.treeAutoFit = false;
      state.treeTransform.scale = Math.min(2.5, state.treeTransform.scale * 1.2);
      renderSearchTree();
    });
    els.treeZoomOut.addEventListener("click", () => {
      state.treeAutoFit = false;
      state.treeTransform.scale = Math.max(0.1, state.treeTransform.scale / 1.2);
      renderSearchTree();
    });
    els.treeZoomFit.addEventListener("click", fitTreeToViewport);

    let dragging = false;
    let dragStart = { x: 0, y: 0 };
    els.treeViewport.addEventListener("mousedown", (e) => {
      dragging = true;
      state.treeAutoFit = false;
      dragStart = { x: e.clientX - state.treeTransform.x, y: e.clientY - state.treeTransform.y };
    });
    window.addEventListener("mousemove", (e) => {
      if (!dragging) return;
      state.treeTransform.x = e.clientX - dragStart.x;
      state.treeTransform.y = e.clientY - dragStart.y;
      renderSearchTree();
    });
    window.addEventListener("mouseup", () => {
      dragging = false;
    });
    els.treeViewport.addEventListener("wheel", (e) => {
      e.preventDefault();
      const factor = e.deltaY < 0 ? 1.12 : 0.89;
      state.treeAutoFit = false;
      state.treeTransform.scale = Math.min(2.5, Math.max(0.1, state.treeTransform.scale * factor));
      renderSearchTree();
    }, { passive: false });

    els.memoryChartSvg.addEventListener("click", (e) => {
      if (!state.trace || state.trace.steps.length <= 1) return;
      const rect = els.memoryChartSvg.getBoundingClientRect();
      const relX = (e.clientX - rect.left) / rect.width;
      const padRatioL = 42 / 640;
      const padRatioR = 16 / 640;
      const norm = Math.max(0, Math.min(1, (relX - padRatioL) / (1 - padRatioL - padRatioR)));
      stopPlayback();
      state.currentStep = Math.round(norm * (state.trace.steps.length - 1));
      renderStep();
    });

    els.editBoardBtn.addEventListener("click", openEditorModal);
    els.closeEditorBtn.addEventListener("click", closeEditorModal);
    els.cancelEditorBtn.addEventListener("click", closeEditorModal);
    els.editorModal.addEventListener("click", (e) => {
      if (e.target === els.editorModal) closeEditorModal();
    });

    els.editorModal.querySelectorAll(".editor-tabs .seg-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.editor.activeTarget = btn.dataset.target;
        els.editorModal.querySelectorAll(".editor-tabs .seg-btn").forEach((b) => {
          b.classList.toggle("active", b === btn);
        });
        renderEditorBoard();
      });
    });

    els.editorModal.querySelectorAll('input[name="editMode"]').forEach((rad) => {
      rad.addEventListener("change", () => {
        state.editor.mode = rad.value;
        renderEditorBoard();
      });
    });

    els.resetGoalBtn.addEventListener("click", () => {
      setDraftBoard(makeGoalBoard(state.size));
      renderEditorBoard();
      refreshEditorStatus();
    });

    els.applyEditorBtn.addEventListener("click", () => {
      state.startBoard = cloneBoard(state.editor.draftStart);
      state.targetBoard = cloneBoard(state.editor.draftTarget);
      els.presetSelect.value = "__custom__";
      closeEditorModal();
      runSearch(false);
    });

    window.addEventListener("keydown", (e) => {
      const tag = document.activeElement?.tagName;
      if (tag === "INPUT" || tag === "SELECT" || tag === "TEXTAREA") return;
      if (!els.editorModal.classList.contains("hidden")) {
        if (e.key === "Escape") closeEditorModal();
        return;
      }
      if (e.key === " ") {
        e.preventDefault();
        togglePlayback();
      } else if (e.key === "ArrowRight") {
        e.preventDefault();
        stepBy(1, e.shiftKey);
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        stepBy(-1, e.shiftKey);
      } else if (e.key === "Home") {
        e.preventDefault();
        stopPlayback();
        state.currentStep = 0;
        renderStep();
      } else if (e.key === "End" && state.trace?.steps.length) {
        e.preventDefault();
        stopPlayback();
        state.currentStep = state.trace.steps.length - 1;
        renderStep();
      }
    });
  }

  async function init() {
    setupEventListeners();
    try {
      const data = await apiJson("/api/presets");
      state.presets = data.presets || [];
      state.heuristics = data.heuristics || {};
      state.vacuumRooms = data.vacuum_rooms || state.vacuumRooms;
      populateComparePickers();
      syncVacuumControls();
      updateAlgoLabels();
      await setProblem("npuzzle");
      hideAlert();
    } catch (err) {
      showAlert("", "Không chạy được phần Python", err.message);
    }
  }

  init();
})();
