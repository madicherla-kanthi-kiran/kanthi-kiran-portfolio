(function () {
  "use strict";

  var DATA = window.PORTFOLIO_DATA || {};
  var motionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (typeof text === "string") node.textContent = text;
    return node;
  }

  function clearNode(node) {
    while (node && node.firstChild) {
      node.removeChild(node.firstChild);
    }
  }

  function safeUrl(raw) {
    if (typeof raw !== "string") return "#";
    var url = raw.trim();
    if (!url || url.indexOf("//") === 0) return "#";
    if (/^[a-zA-Z][a-zA-Z0-9+.-]*:/.test(url)) {
      try {
        var parsed = new URL(url, window.location.origin);
        if (
          parsed.protocol === "https:" ||
          parsed.protocol === "http:" ||
          parsed.protocol === "mailto:" ||
          parsed.protocol === "tel:"
        ) {
          return url;
        }
      } catch (_err) {
        return "#";
      }
      return "#";
    }
    return url;
  }

  /* Tab Switching & URL Hash Sync */
  function initLabTabs() {
    var tabsWrap = document.getElementById("labTabs");
    var panels = document.querySelectorAll(".lab-panel");
    var metaDesc = document.getElementById("labMetaDesc");
    var metaSource = document.getElementById("labMetaSource");
    if (!tabsWrap || panels.length === 0) return;

    var labs = DATA.playgrounds || [];

    function activateTab(id) {
      var activeLab = labs.find(function (l) {
        return l.id === id;
      }) || labs[0];
      var targetId = activeLab ? activeLab.id : "rag";

      tabsWrap.querySelectorAll(".tab").forEach(function (btn) {
        var active = btn.dataset.lab === targetId;
        btn.classList.toggle("active", active);
        btn.setAttribute("aria-selected", active ? "true" : "false");
        btn.tabIndex = active ? 0 : -1;
      });

      panels.forEach(function (panel) {
        var active = panel.id === "panel-" + targetId;
        panel.classList.toggle("is-active", active);
      });

      if (activeLab && metaDesc) {
        metaDesc.textContent = activeLab.description || "";
      }
      if (activeLab && metaSource) {
        if (activeLab.source) {
          metaSource.setAttribute("href", safeUrl(activeLab.source));
          metaSource.classList.remove("is-hidden");
        } else {
          metaSource.classList.add("is-hidden");
        }
      }

      if (window.location.hash !== "#" + targetId) {
        history.replaceState(null, "", "#" + targetId);
      }
    }

    window.activatePlaygroundTab = activateTab;

    clearNode(tabsWrap);
    labs.forEach(function (lab) {
      var btn = el("button", "tab", lab.label);
      btn.type = "button";
      btn.dataset.lab = lab.id;
      btn.id = "tab-" + lab.id;
      btn.setAttribute("role", "tab");
      btn.setAttribute("aria-controls", "panel-" + lab.id);
      var panel = document.getElementById("panel-" + lab.id);
      if (panel) panel.setAttribute("aria-labelledby", btn.id);
      btn.addEventListener("click", function () {
        activateTab(lab.id);
      });
      tabsWrap.appendChild(btn);
    });

    var initialHash = window.location.hash.replace(/^#/, "");
    activateTab(initialHash || "rag");

    window.addEventListener("hashchange", function () {
      var next = window.location.hash.replace(/^#/, "");
      if (next) activateTab(next);
    });
    tabsWrap.addEventListener("keydown", function (e) {
      if (["ArrowRight", "ArrowLeft", "Home", "End"].indexOf(e.key) === -1) return;
      var btns = Array.prototype.slice.call(tabsWrap.querySelectorAll(".tab"));
      var i = btns.indexOf(document.activeElement);
      if (i === -1) return;
      e.preventDefault();
      var next = e.key === "Home" ? 0 : e.key === "End" ? btns.length - 1
        : (i + (e.key === "ArrowRight" ? 1 : -1) + btns.length) % btns.length;
      btns[next].focus();
      activateTab(btns[next].dataset.lab);
    });
  }

  /* =========================================================
     1. Hybrid RAG Search & RRF Lab
     ========================================================= */
  function initRagLab() {
    var queryInput = document.getElementById("ragQuery");
    var docsInput = document.getElementById("ragDocs");
    var alphaSlider = document.getElementById("ragAlpha");
    var alphaVal = document.getElementById("ragAlphaVal");
    var statusEl = document.getElementById("ragStatus");
    var resultsEl = document.getElementById("ragResults");
    var presetsEl = document.getElementById("ragPresets");
    if (!queryInput || !docsInput || !alphaSlider || !resultsEl) return;

    var presets = [
      "fabric defect sobel inspection",
      "quantum max-cut simulated annealing",
      "circuit breaker rate limiter",
      "python ast secret entropy scanner"
    ];

    presets.forEach(function (q) {
      var btn = el("button", "tab", q);
      btn.type = "button";
      btn.addEventListener("click", function () {
        queryInput.value = q;
        runSearch();
      });
      if (presetsEl) presetsEl.appendChild(btn);
    });

    function tokenize(text) {
      var m = text.toLowerCase().match(/[a-z0-9]+/g);
      return m ? m : [];
    }

    function computeBm25(docTokens, qTokens, k1, b) {
      var n = docTokens.length;
      if (n === 0 || qTokens.length === 0) return docTokens.map(function () { return 0; });
      var totalLen = docTokens.reduce(function (acc, t) { return acc + t.length; }, 0);
      var avgdl = totalLen / n || 1;
      var df = Object.create(null);

      docTokens.forEach(function (tokens) {
        var seen = Object.create(null);
        tokens.forEach(function (tok) {
          if (!seen[tok]) {
            seen[tok] = true;
            df[tok] = (df[tok] || 0) + 1;
          }
        });
      });

      return docTokens.map(function (tokens) {
        var dl = tokens.length;
        var tf = Object.create(null);
        tokens.forEach(function (tok) {
          tf[tok] = (tf[tok] || 0) + 1;
        });
        var score = 0;
        qTokens.forEach(function (term) {
          var freq = tf[term] || 0;
          if (freq === 0) return;
          var docFreq = df[term] || 0;
          var idf = Math.log((n - docFreq + 0.5) / (docFreq + 0.5) + 1);
          var denom = freq + k1 * (1 - b + b * (dl / avgdl));
          score += denom > 0 ? (idf * freq * (k1 + 1)) / denom : 0;
        });
        return score;
      });
    }

    function computeTfidfCosine(docTokens, qTokens) {
      var n = docTokens.length;
      if (n === 0 || qTokens.length === 0) return docTokens.map(function () { return 0; });
      var df = Object.create(null);
      docTokens.forEach(function (tokens) {
        var seen = Object.create(null);
        tokens.forEach(function (tok) {
          if (!seen[tok]) {
            seen[tok] = true;
            df[tok] = (df[tok] || 0) + 1;
          }
        });
      });
      function idf(term) {
        return Math.log((n + 1) / ((df[term] || 0) + 1)) + 1;
      }

      var qTf = Object.create(null);
      qTokens.forEach(function (t) { qTf[t] = (qTf[t] || 0) + 1; });
      var qW = Object.create(null);
      var qNormSq = 0;
      Object.keys(qTf).forEach(function (t) {
        var w = qTf[t] * idf(t);
        qW[t] = w;
        qNormSq += w * w;
      });
      var qNorm = Math.sqrt(qNormSq);
      if (qNorm === 0) return docTokens.map(function () { return 0; });

      return docTokens.map(function (tokens) {
        var dTf = Object.create(null);
        tokens.forEach(function (t) { dTf[t] = (dTf[t] || 0) + 1; });
        var dot = 0;
        var dNormSq = 0;
        Object.keys(dTf).forEach(function (t) {
          var w = dTf[t] * idf(t);
          dNormSq += w * w;
          if (qW[t]) dot += w * qW[t];
        });
        var dNorm = Math.sqrt(dNormSq);
        return dNorm === 0 ? 0 : dot / (qNorm * dNorm);
      });
    }

    function appendHighlightedText(container, text, qTokensSet) {
      var parts = text.split(/([a-zA-Z0-9]+)/);
      parts.forEach(function (part) {
        if (!part) return;
        if (qTokensSet[part.toLowerCase()]) {
          container.appendChild(el("mark", "rag-highlight", part));
        } else {
          container.appendChild(document.createTextNode(part));
        }
      });
    }

    function runSearch() {
      var alpha = parseFloat(alphaSlider.value);
      if (isNaN(alpha)) alpha = 0.5;
      if (alphaVal) alphaVal.textContent = alpha.toFixed(2);

      var docs = docsInput.value
        .split(/\r?\n/)
        .map(function (line) { return line.trim(); })
        .filter(Boolean);
      var query = queryInput.value.trim();

      clearNode(resultsEl);

      if (docs.length === 0) {
        statusEl.className = "status-banner is-empty";
        statusEl.textContent = "Corpus is empty. Add at least one document line to search.";
        return;
      }
      if (!query) {
        statusEl.className = "status-banner is-error";
        statusEl.textContent = "Enter a search query or pick a preset above.";
        return;
      }

      var docTokens = docs.map(tokenize);
      var qTokens = tokenize(query);
      if (qTokens.length === 0) {
        statusEl.className = "status-banner is-error";
        statusEl.textContent = "Query must contain alphanumeric keywords.";
        return;
      }

      var bm25 = computeBm25(docTokens, qTokens, 1.5, 0.75);
      var cosine = computeTfidfCosine(docTokens, qTokens);

      var bm25Order = docs.map(function (_d, i) { return i; }).sort(function (a, b) { return bm25[b] - bm25[a]; });
      var cosOrder = docs.map(function (_d, i) { return i; }).sort(function (a, b) { return cosine[b] - cosine[a]; });

      var bm25Rank = [];
      var cosRank = [];
      bm25Order.forEach(function (docIdx, rank) { bm25Rank[docIdx] = rank + 1; });
      cosOrder.forEach(function (docIdx, rank) { cosRank[docIdx] = rank + 1; });

      var rrfK = 12;
      var ranked = docs.map(function (text, idx) {
        var rrfBm25 = 1 / (rrfK + bm25Rank[idx]);
        var rrfCos = 1 / (rrfK + cosRank[idx]);
        var fused = alpha * rrfBm25 + (1 - alpha) * rrfCos;
        return {
          idx: idx,
          text: text,
          bm25: bm25[idx],
          cosine: cosine[idx],
          fused: fused
        };
      });

      ranked.sort(function (a, b) { return b.fused - a.fused; });

      var qSet = Object.create(null);
      qTokens.forEach(function (t) { qSet[t] = true; });

      statusEl.className = "status-banner is-success";
      statusEl.textContent =
        "Ranked " + docs.length + " chunks · Weight: " +
        Math.round(alpha * 100) + "% BM25 / " + Math.round((1 - alpha) * 100) + "% TF-IDF Cosine.";

      ranked.forEach(function (row, pos) {
        var card = el("div", "rag-result");
        var scores = el("div", "rag-scores");
        scores.appendChild(el("span", "", "#" + (pos + 1) + " · Doc " + (row.idx + 1)));
        scores.appendChild(el("span", "", "RRF: " + row.fused.toFixed(4)));
        scores.appendChild(el("span", "", "BM25: " + row.bm25.toFixed(3)));
        scores.appendChild(el("span", "", "Cosine: " + row.cosine.toFixed(3)));
        card.appendChild(scores);

        var p = document.createElement("p");
        appendHighlightedText(p, row.text, qSet);
        card.appendChild(p);
        resultsEl.appendChild(card);
      });
    }

    queryInput.addEventListener("input", runSearch);
    docsInput.addEventListener("input", runSearch);
    alphaSlider.addEventListener("input", runSearch);
    runSearch();
  }

  /* =========================================================
     2. VisionGuard CV Defect Canvas Inspector
     ========================================================= */
  function initVisionLab() {
    var srcCanvas = document.getElementById("cvSourceCanvas");
    var edgeCanvas = document.getElementById("cvEdgeCanvas");
    var threshSlider = document.getElementById("cvThreshold");
    var threshVal = document.getElementById("cvThresholdVal");
    var presetBtns = document.querySelectorAll("[data-cv-preset]");
    var readoutEl = document.getElementById("cvReadout");
    if (!srcCanvas || !edgeCanvas || !threshSlider || !readoutEl) return;

    var W = 128;
    var H = 128;
    var currentPreset = "tear";

    function seededRand(seed) {
      var s = seed % 2147483647;
      if (s <= 0) s += 2147483646;
      return function () {
        s = (s * 16807) % 2147483647;
        return (s - 1) / 2147483646;
      };
    }

    function generateFabric(preset) {
      var rng = seededRand(preset === "clean" ? 11 : preset === "tear" ? 42 : preset === "pinhole" ? 77 : 99);
      var grid = [];
      for (var y = 0; y < H; y++) {
        var row = new Uint8Array(W);
        for (var x = 0; x < W; x++) {
          var weave = x % 4 === 0 || y % 4 === 0 ? 7 : 0;
          var noise = Math.floor((rng() - 0.5) * 10);
          row[x] = Math.max(0, Math.min(255, 198 + weave + noise));
        }
        grid.push(row);
      }

      if (preset === "tear") {
        for (var ty = 34; ty < 62; ty++) {
          var cx = 42 + Math.floor((ty - 34) * 1.15);
          for (var tx = cx - 4; tx <= cx + 4; tx++) {
            if (tx >= 0 && tx < W) grid[ty][tx] = 28 + Math.floor(rng() * 14);
          }
        }
        for (var ay = 82; ay < 98; ay++) {
          for (var ax = 78; ax < 104; ax++) {
            grid[ay][ax] = 35 + Math.floor(rng() * 16);
          }
        }
      } else if (preset === "pinhole") {
        var holes = [[32, 36, 4], [76, 44, 5], [58, 90, 4], [96, 84, 3]];
        holes.forEach(function (h) {
          for (var py = h[1] - h[2]; py <= h[1] + h[2]; py++) {
            for (var px = h[0] - h[2]; px <= h[0] + h[2]; px++) {
              if (px >= 0 && px < W && py >= 0 && py < H) {
                if ((px - h[0]) * (px - h[0]) + (py - h[1]) * (py - h[1]) <= h[2] * h[2]) {
                  grid[py][px] = 22;
                }
              }
            }
          }
        });
      } else if (preset === "stain") {
        for (var sy = 38; sy < 94; sy++) {
          for (var sx = 34; sx < 92; sx++) {
            var d = Math.hypot(sx - 63, sy - 65);
            if (d < 26) {
              grid[sy][sx] = Math.max(40, Math.floor(92 + d * 1.6 + (rng() - 0.5) * 12));
            }
          }
        }
      }
      return grid;
    }

    function runInspection() {
      var threshold = parseInt(threshSlider.value, 10) || 120;
      if (threshVal) threshVal.textContent = String(threshold);

      var grid = generateFabric(currentPreset);
      var srcCtx = srcCanvas.getContext("2d");
      var edgeCtx = edgeCanvas.getContext("2d");

      var srcImg = srcCtx.createImageData(W, H);
      var edgeImg = edgeCtx.createImageData(W, H);
      var mask = [];
      for (var y = 0; y < H; y++) {
        mask.push(new Uint8Array(W));
        for (var x = 0; x < W; x++) {
          var v = grid[y][x];
          var idx = (y * W + x) * 4;
          srcImg.data[idx] = v;
          srcImg.data[idx + 1] = v;
          srcImg.data[idx + 2] = v;
          srcImg.data[idx + 3] = 255;
        }
      }

      var activePixels = 0;
      for (var ry = 1; ry < H - 1; ry++) {
        for (var rx = 1; rx < W - 1; rx++) {
          var gx =
            -grid[ry - 1][rx - 1] + grid[ry - 1][rx + 1] -
            2 * grid[ry][rx - 1] + 2 * grid[ry][rx + 1] -
            grid[ry + 1][rx - 1] + grid[ry + 1][rx + 1];
          var gy =
            -grid[ry - 1][rx - 1] - 2 * grid[ry - 1][rx] - grid[ry - 1][rx + 1] +
            grid[ry + 1][rx - 1] + 2 * grid[ry + 1][rx] + grid[ry + 1][rx + 1];
          var mag = Math.min(255, Math.round(Math.hypot(gx, gy)));
          var eIdx = (ry * W + rx) * 4;
          var isEdge = mag >= threshold;
          if (isEdge) {
            mask[ry][rx] = 1;
            activePixels++;
            edgeImg.data[eIdx] = 96;
            edgeImg.data[eIdx + 1] = 165;
            edgeImg.data[eIdx + 2] = 250;
          } else {
            edgeImg.data[eIdx] = Math.floor(mag * 0.25);
            edgeImg.data[eIdx + 1] = Math.floor(mag * 0.3);
            edgeImg.data[eIdx + 2] = Math.floor(mag * 0.45);
          }
          edgeImg.data[eIdx + 3] = 255;
        }
      }

      srcCtx.putImageData(srcImg, 0, 0);
      edgeCtx.putImageData(edgeImg, 0, 0);

      var visited = [];
      for (var vy = 0; vy < H; vy++) visited.push(new Uint8Array(W));
      var boxes = [];
      for (var by = 1; by < H - 1; by++) {
        for (var bx = 1; bx < W - 1; bx++) {
          if (mask[by][bx] === 1 && visited[by][bx] === 0) {
            var queue = [[bx, by]];
            visited[by][bx] = 1;
            var minX = bx, maxX = bx, minY = by, maxY = by, count = 0;
            while (queue.length > 0) {
              var pt = queue.shift();
              var cx = pt[0], cy = pt[1];
              count++;
              if (cx < minX) minX = cx;
              if (cx > maxX) maxX = cx;
              if (cy < minY) minY = cy;
              if (cy > maxY) maxY = cy;

              for (var dy = -2; dy <= 2; dy++) {
                for (var dx = -2; dx <= 2; dx++) {
                  var nx = cx + dx, ny = cy + dy;
                  if (nx >= 1 && nx < W - 1 && ny >= 1 && ny < H - 1 && !visited[ny][nx] && mask[ny][nx] === 1) {
                    visited[ny][nx] = 1;
                    queue.push([nx, ny]);
                  }
                }
              }
            }
            if (count >= 12) {
              boxes.push({ x: minX, y: minY, w: maxX - minX + 1, h: maxY - minY + 1, area: count });
            }
          }
        }
      }

      [srcCtx, edgeCtx].forEach(function (ctx) {
        ctx.strokeStyle = "#fb7185";
        ctx.lineWidth = 1.5;
        boxes.forEach(function (b) {
          ctx.strokeRect(b.x - 2, b.y - 2, b.w + 4, b.h + 4);
        });
      });

      var defectPct = (activePixels / (W * H)) * 100;
      var grade = "Grade A (Pass)";
      var badgeClass = "badge badge-emerald";
      if (boxes.length >= 2 || defectPct > 3.2) {
        grade = "Reject (Defect Alert)";
        badgeClass = "badge badge-rose";
      } else if (boxes.length === 1 || defectPct > 0.8) {
        grade = "Grade B (Inspect)";
        badgeClass = "badge badge-amber";
      }

      clearNode(readoutEl);
      readoutEl.appendChild(el("span", badgeClass, grade));
      readoutEl.appendChild(el("span", "chip", "Regions: " + boxes.length));
      readoutEl.appendChild(el("span", "chip", "Edge Density: " + defectPct.toFixed(2) + "%"));
    }

    presetBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        currentPreset = btn.dataset.cvPreset || "tear";
        presetBtns.forEach(function (b) { b.classList.toggle("active", b === btn); });
        runInspection();
      });
    });

    threshSlider.addEventListener("input", runInspection);
    runInspection();
  }

  /* =========================================================
     3. Quantum Bell State & Noise Lab
     ========================================================= */
  function initQuantumLab() {
    var gateBtns = document.querySelectorAll("[data-q-gate]");
    var bellBtn = document.getElementById("qPresetBell");
    var clearBtn = document.getElementById("qPresetZero");
    var depSlider = document.getElementById("qDepol");
    var flipSlider = document.getElementById("qBitFlip");
    var depVal = document.getElementById("qDepolVal");
    var flipVal = document.getElementById("qBitFlipVal");
    var probsEl = document.getElementById("qProbs");
    var metricsEl = document.getElementById("qMetrics");
    var stateFormula = document.getElementById("qStateFormula");
    if (!probsEl || !metricsEl || !depSlider || !flipSlider) return;

    var gates = { h1: true, cnot: true, x0: false, z1: false };
    var INV_SQRT2 = 1 / Math.SQRT2;
    var BASIS = ["00", "01", "10", "11"];

    function applySingleGate(state, matrix, targetBit) {
      var out = [
        [0, 0],
        [0, 0],
        [0, 0],
        [0, 0]
      ];
      for (var i = 0; i < 4; i++) {
        var bit = (i >> targetBit) & 1;
        var ar = state[i][0];
        var ai = state[i][1];
        for (var nb = 0; nb < 2; nb++) {
          var j = (i & ~(1 << targetBit)) | (nb << targetBit);
          var g = matrix[nb][bit];
          out[j][0] += g * ar;
          out[j][1] += g * ai;
        }
      }
      return out;
    }

    function applyCnot(state) {
      var out = [
        [0, 0],
        [0, 0],
        [0, 0],
        [0, 0]
      ];
      for (var i = 0; i < 4; i++) {
        var ctrl = (i >> 1) & 1;
        var j = ctrl ? i ^ 1 : i;
        out[j][0] += state[i][0];
        out[j][1] += state[i][1];
      }
      return out;
    }

    function simulate() {
      var depRate = parseFloat(depSlider.value);
      var flipRate = parseFloat(flipSlider.value);
      if (isNaN(depRate)) depRate = 0;
      if (isNaN(flipRate)) flipRate = 0;

      if (depVal) depVal.textContent = depRate.toFixed(2);
      if (flipVal) flipVal.textContent = flipRate.toFixed(2);

      var H = [
        [INV_SQRT2, INV_SQRT2],
        [INV_SQRT2, -INV_SQRT2]
      ];
      var X = [
        [0, 1],
        [1, 0]
      ];
      var Z = [
        [1, 0],
        [0, -1]
      ];

      var state = [
        [1, 0],
        [0, 0],
        [0, 0],
        [0, 0]
      ];
      if (gates.h1) state = applySingleGate(state, H, 1);
      if (gates.cnot) state = applyCnot(state);
      if (gates.x0) state = applySingleGate(state, X, 0);
      if (gates.z1) state = applySingleGate(state, Z, 1);

      var idealProbs = state.map(function (amp) {
        return amp[0] * amp[0] + amp[1] * amp[1];
      });

      /* Apply bit-flip channel on qubit 0 (matches quantum-noise bit_flip) + depolarizing channel */
      var flippedProbs = [0, 0, 0, 0];
      for (var i = 0; i < 4; i++) {
        var partner = i ^ 1;
        flippedProbs[i] = (1 - flipRate) * idealProbs[i] + flipRate * idealProbs[partner];
      }

      var noisyProbs = flippedProbs.map(function (p) {
        return (1 - depRate) * p + depRate * 0.25;
      });

      /* Bhattacharyya classical fidelity F = (sum sqrt(p_ideal * p_noisy))^2 */
      var overlap = 0;
      for (var k = 0; k < 4; k++) {
        overlap += Math.sqrt(Math.max(0, idealProbs[k] * noisyProbs[k]));
      }
      var fidelityPct = Math.min(100, Math.max(0, overlap * overlap * 100));

      /* Expectation <Z_0> = P(q0=0) - P(q0=1) */
      var expZ0 = (noisyProbs[0] + noisyProbs[2]) - (noisyProbs[1] + noisyProbs[3]);

      /* Entanglement check for ideal state: |det(M)| where M = [[a00,a01],[a10,a11]] */
      var concurrence = 2 * Math.abs(
        state[0][0] * state[3][0] - state[1][0] * state[2][0]
      );

      /* Format ideal statevector ket */
      if (stateFormula) {
        var terms = [];
        for (var t = 0; t < 4; t++) {
          var a = state[t][0];
          if (Math.abs(a) > 0.001) {
            var sign = a < 0 ? "-" : "+";
            var magStr = Math.abs(a).toFixed(3);
            terms.push((terms.length === 0 && sign === "+" ? "" : sign + " ") + magStr + "|" + BASIS[t] + "⟩");
          }
        }
        stateFormula.textContent = "|ψ⟩ = " + (terms.join(" ") || "0");
      }

      clearNode(probsEl);
      BASIS.forEach(function (label, idx) {
        var pct = noisyProbs[idx] * 100;
        var idealPct = idealProbs[idx] * 100;
        var row = el("div", "prob-row");
        var head = el("div", "prob-head");
        head.appendChild(el("span", "", "|" + label + "⟩"));
        head.appendChild(
          el("span", "muted", pct.toFixed(1) + "% (ideal " + idealPct.toFixed(1) + "%)")
        );
        row.appendChild(head);

        var track = el("div", "prob-track");
        var fill = el("span", "prob-fill");
        fill.style.setProperty("--bar-w", pct.toFixed(2) + "%");
        track.appendChild(fill);
        row.appendChild(track);
        probsEl.appendChild(row);
      });

      clearNode(metricsEl);
      metricsEl.appendChild(
        el(
          "span",
          fidelityPct >= 85 ? "badge badge-emerald" : fidelityPct >= 55 ? "badge badge-amber" : "badge badge-rose",
          "Fidelity: " + fidelityPct.toFixed(1) + "%"
        )
      );
      metricsEl.appendChild(el("span", "chip", "<Z₀>: " + expZ0.toFixed(4)));
      metricsEl.appendChild(
        el("span", "chip", concurrence > 0.9 ? "Entangled (Bell)" : "Product State")
      );
    }

    function syncGateButtons() {
      gateBtns.forEach(function (btn) {
        var key = btn.dataset.qGate;
        var isOn = Boolean(gates[key]);
        btn.classList.toggle("active", isOn);
        btn.setAttribute("aria-pressed", isOn ? "true" : "false");
      });
    }

    gateBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var key = btn.dataset.qGate;
        if (!key) return;
        gates[key] = !gates[key];
        syncGateButtons();
        simulate();
      });
    });

    if (bellBtn) {
      bellBtn.addEventListener("click", function () {
        gates = { h1: true, cnot: true, x0: false, z1: false };
        depSlider.value = "0";
        flipSlider.value = "0";
        syncGateButtons();
        simulate();
      });
    }

    if (clearBtn) {
      clearBtn.addEventListener("click", function () {
        gates = { h1: false, cnot: false, x0: false, z1: false };
        syncGateButtons();
        simulate();
      });
    }

    depSlider.addEventListener("input", simulate);
    flipSlider.addEventListener("input", simulate);

    syncGateButtons();
    simulate();
  }

  /* =========================================================
     4. Quantum QUBO Max-Cut & Annealing Explorer
     ========================================================= */
  function initQuboLab() {
    var svg = document.getElementById("quboSvg");
    var chart = document.getElementById("quboChartCanvas");
    var summaryEl = document.getElementById("quboSummary");
    var runBtn = document.getElementById("quboRunBtn");
    var presetBtns = document.querySelectorAll("[data-qubo-preset]");
    if (!svg || !chart || !summaryEl) return;

    var coords = [
      { x: 180, y: 36 },
      { x: 298, y: 120 },
      { x: 254, y: 248 },
      { x: 106, y: 248 },
      { x: 62, y: 120 }
    ];

    var allPairs = [];
    for (var i = 0; i < 5; i++) {
      for (var j = i + 1; j < 5; j++) {
        allPairs.push([i, j]);
      }
    }

    var activeEdges = Object.create(null);
    function setPreset(name) {
      activeEdges = Object.create(null);
      if (name === "cycle") {
        ["0-1", "1-2", "2-3", "3-4", "0-4"].forEach(function (k) { activeEdges[k] = true; });
      } else if (name === "k5") {
        allPairs.forEach(function (p) { activeEdges[p[0] + "-" + p[1]] = true; });
      } else {
        ["0-2", "0-3", "1-2", "1-3", "1-4", "3-4"].forEach(function (k) { activeEdges[k] = true; });
      }
      solveAndRender();
    }

    function solveQubo() {
      var edges = allPairs.filter(function (p) { return activeEdges[p[0] + "-" + p[1]]; });
      var Q = [
        [0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0]
      ];
      edges.forEach(function (e) {
        var u = e[0], v = e[1];
        Q[u][u] -= 1;
        Q[v][v] -= 1;
        Q[u][v] += 1;
        Q[v][u] += 1;
      });

      function evalBits(bits) {
        var total = 0;
        for (var r = 0; r < 5; r++) {
          if (!bits[r]) continue;
          for (var c = 0; c < 5; c++) {
            if (bits[c]) total += Q[r][c];
          }
        }
        return total;
      }

      var bestExactBits = [0, 0, 0, 0, 0];
      var bestExactEnergy = Infinity;
      for (var s = 0; s < 32; s++) {
        var b = [(s >> 4) & 1, (s >> 3) & 1, (s >> 2) & 1, (s >> 1) & 1, s & 1];
        var e = evalBits(b);
        if (e < bestExactEnergy) {
          bestExactEnergy = e;
          bestExactBits = b;
        }
      }

      var saBits = [0, 1, 0, 1, 0].map(function () { return Math.random() < 0.5 ? 0 : 1; });
      var saEnergy = evalBits(saBits);
      var bestSaBits = saBits.slice();
      var bestSaEnergy = saEnergy;
      var history = [];
      var steps = 120;
      for (var step = 0; step < steps; step++) {
        var temp = 4.0 * Math.pow(0.03 / 4.0, step / steps);
        var flip = Math.floor(Math.random() * 5);
        saBits[flip] = 1 - saBits[flip];
        var nextEnergy = evalBits(saBits);
        var delta = nextEnergy - saEnergy;
        if (delta <= 0 || Math.random() < Math.exp(-delta / temp)) {
          saEnergy = nextEnergy;
          if (saEnergy < bestSaEnergy) {
            bestSaEnergy = saEnergy;
            bestSaBits = saBits.slice();
          }
        } else {
          saBits[flip] = 1 - saBits[flip];
        }
        history.push(saEnergy);
      }

      return {
        edges: edges,
        bestExactBits: bestExactBits,
        bestExactEnergy: bestExactEnergy,
        bestSaBits: bestSaBits,
        bestSaEnergy: bestSaEnergy,
        cutWeight: -bestExactEnergy,
        saCut: -bestSaEnergy,
        history: history
      };
    }

    function solveAndRender() {
      var res = solveQubo();
      clearNode(svg);

      var ns = "http://www.w3.org/2000/svg";
      allPairs.forEach(function (pair) {
        var u = pair[0], v = pair[1];
        var key = u + "-" + v;
        var enabled = Boolean(activeEdges[key]);
        var isCut = enabled && res.bestExactBits[u] !== res.bestExactBits[v];

        var line = document.createElementNS(ns, "line");
        line.setAttribute("x1", String(coords[u].x));
        line.setAttribute("y1", String(coords[u].y));
        line.setAttribute("x2", String(coords[v].x));
        line.setAttribute("y2", String(coords[v].y));
        line.setAttribute("tabindex", "0");
        line.setAttribute("role", "button");
        line.setAttribute("aria-label", "Toggle edge " + u + " to " + v);
        line.classList.add("qubo-edge");
        if (!enabled) {
          line.classList.add("is-disabled");
        } else if (isCut) {
          line.classList.add("is-cut");
        }

        function toggle() {
          activeEdges[key] = !activeEdges[key];
          solveAndRender();
        }
        line.addEventListener("click", toggle);
        line.addEventListener("keydown", function (e) {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            toggle();
          }
        });
        svg.appendChild(line);
      });

      coords.forEach(function (pt, idx) {
        var circle = document.createElementNS(ns, "circle");
        circle.setAttribute("cx", String(pt.x));
        circle.setAttribute("cy", String(pt.y));
        circle.setAttribute("r", "18");
        circle.classList.add("qubo-node");
        circle.classList.add(res.bestExactBits[idx] === 0 ? "set-a" : "set-b");
        svg.appendChild(circle);

        var label = document.createElementNS(ns, "text");
        label.setAttribute("x", String(pt.x));
        label.setAttribute("y", String(pt.y));
        label.classList.add("qubo-node-label");
        label.textContent = "q" + idx + ":" + res.bestExactBits[idx];
        svg.appendChild(label);
      });

      var ctx = chart.getContext("2d");
      var cw = chart.width;
      var ch = chart.height;
      ctx.clearRect(0, 0, cw, ch);

      var minVal = Math.min(res.bestExactEnergy, Math.min.apply(null, res.history)) - 1;
      var maxVal = Math.max(0, Math.max.apply(null, res.history)) + 1;
      var span = Math.max(1, maxVal - minVal);

      function toY(val) {
        return ch - 24 - ((val - minVal) / span) * (ch - 44);
      }

      var exactY = toY(res.bestExactEnergy);
      ctx.strokeStyle = "#34d399";
      ctx.setLineDash([5, 4]);
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(16, exactY);
      ctx.lineTo(cw - 16, exactY);
      ctx.stroke();
      ctx.setLineDash([]);

      ctx.strokeStyle = "#60a5fa";
      ctx.lineWidth = 2;
      ctx.beginPath();
      res.history.forEach(function (val, idx) {
        var x = 16 + (idx / (res.history.length - 1)) * (cw - 32);
        var y = toY(val);
        if (idx === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      });
      ctx.stroke();

      ctx.fillStyle = "#94a3b8";
      ctx.font = "11px monospace";
      ctx.fillText("SA Energy Curve (blue) vs Exact Ground State (green)", 16, 16);

      clearNode(summaryEl);
      summaryEl.appendChild(el("span", "badge badge-emerald", "Exact Max-Cut: " + res.cutWeight + "/" + res.edges.length));
      summaryEl.appendChild(el("span", "chip", "Ground Energy: " + res.bestExactEnergy));
      summaryEl.appendChild(el("span", "chip", "SA Best Cut: " + res.saCut));
      summaryEl.appendChild(el("span", "chip", "Bitstring: " + res.bestExactBits.join("")));
    }

    presetBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        presetBtns.forEach(function (b) { b.classList.toggle("active", b === btn); });
        setPreset(btn.dataset.quboPreset || "cycle");
      });
    });

    if (runBtn) runBtn.addEventListener("click", solveAndRender);
    setPreset("cycle");
  }

  /* =========================================================
     5. AppSec SAST, Entropy & Header Auditor
     ========================================================= */
  function initAppSecLab() {
    var pwInput = document.getElementById("secPassword");
    var pwOut = document.getElementById("secPasswordOut");
    var codeInput = document.getElementById("secSnippet");
    var auditOut = document.getElementById("secAuditOut");
    var presetBtns = document.querySelectorAll("[data-sec-preset]");
    if (!pwInput || !pwOut || !codeInput || !auditOut) return;

    function shannonEntropy(str) {
      if (!str) return 0;
      var counts = Object.create(null);
      for (var i = 0; i < str.length; i++) {
        counts[str[i]] = (counts[str[i]] || 0) + 1;
      }
      var len = str.length;
      return Object.keys(counts).reduce(function (sum, ch) {
        var p = counts[ch] / len;
        return sum - p * Math.log2(p);
      }, 0);
    }

    function updatePasswordScore() {
      var pw = pwInput.value;
      clearNode(pwOut);
      if (!pw) {
        pwOut.appendChild(el("div", "status-banner is-empty", "Enter a secret or passphrase to compute Shannon entropy."));
        return;
      }

      var entPerChar = shannonEntropy(pw);
      var totalBits = entPerChar * pw.length;
      var lower = pw.toLowerCase();
      var walks = ["qwerty", "asdfgh", "zxcvbn", "123456", "password", "admin"];
      var walkHit = walks.some(function (w) { return lower.indexOf(w) !== -1; });
      var nistCompliant = pw.length >= 12 && !walkHit;

      var tier = "Weak";
      var badge = "badge badge-rose";
      if (totalBits >= 65 && nistCompliant) {
        tier = "Strong";
        badge = "badge badge-emerald";
      } else if (totalBits >= 42) {
        tier = "Moderate";
        badge = "badge badge-amber";
      }

      var row = el("div", "inline-row");
      row.appendChild(el("span", badge, tier));
      row.appendChild(el("span", "chip", "Shannon: " + entPerChar.toFixed(2) + " bits/char"));
      row.appendChild(el("span", "chip", "Total: " + totalBits.toFixed(1) + " bits"));
      row.appendChild(el("span", "chip", nistCompliant ? "NIST 800-63B Length OK" : "Below NIST 12+ / Pattern Risk"));
      pwOut.appendChild(row);
    }

    function runCodeAudit() {
      var text = codeInput.value;
      clearNode(auditOut);
      if (!text.trim()) {
        auditOut.appendChild(el("div", "status-banner is-empty", "Paste Python/config code or HTTP headers to audit."));
        return;
      }

      var rules = [
        { id: "SEC001", cwe: "CWE-95", sev: "HIGH", re: /\b(eval|exec)\s*\(/g, msg: "Dynamic code execution sink detected." },
        { id: "SEC002", cwe: "CWE-78", sev: "HIGH", re: /\b(os\.system|os\.popen)\s*\(|shell\s*=\s*True/g, msg: "Command injection / shell=True sink detected." },
        { id: "SEC003", cwe: "CWE-89", sev: "HIGH", re: /SELECT\s+.*(\{\w+\}|%\s*s|\+\s*\w+)/gi, msg: "Potential dynamic SQL string interpolation." },
        { id: "SECRET001", cwe: "CWE-798", sev: "CRITICAL", re: /\bAKIA[0-9A-Z]{16}\b|\bghp_[A-Za-z0-9]{16,}\b/g, msg: "Hardcoded AWS/GitHub credential pattern detected." },
        { id: "HDR001", cwe: "CWE-693", sev: "MEDIUM", re: /unsafe-inline|unsafe-eval/gi, msg: "Weakened CSP directive ('unsafe-inline' / 'unsafe-eval')." }
      ];

      var findings = [];
      rules.forEach(function (r) {
        r.re.lastIndex = 0;
        if (r.re.test(text)) {
          findings.push(r);
        }
      });

      if (findings.length === 0) {
        var ok = el("div", "status-banner is-success");
        ok.textContent = "Gate Passed: 0 SAST, Secret, or Weak CSP findings detected.";
        auditOut.appendChild(ok);
        return;
      }

      findings.forEach(function (f) {
        var box = el("div", "status-banner is-error");
        box.textContent = "[" + f.sev + " · " + f.id + " · " + f.cwe + "] " + f.msg;
        auditOut.appendChild(box);
      });
    }

    var snippets = {
      vuln:
        'import os\n' +
        'AWS_KEY = "AKIA1234567890ABCDEF"\n' +
        'def run_query(user_id):\n' +
        '    sql = f"SELECT * FROM users WHERE id = {user_id}"\n' +
        '    os.system("echo " + user_id)\n' +
        "Content-Security-Policy: script-src 'self' 'unsafe-inline'",
      hardened:
        'import subprocess\n' +
        'def safe_status(service: str):\n' +
        '    return subprocess.run(["systemctl", "status", service], shell=False, check=True)\n' +
        "Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self'; object-src 'none'"
    };

    presetBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var key = btn.dataset.secPreset === "hardened" ? "hardened" : "vuln";
        codeInput.value = snippets[key];
        runCodeAudit();
      });
    });

    pwInput.addEventListener("input", updatePasswordScore);
    codeInput.addEventListener("input", runCodeAudit);
    codeInput.value = snippets.vuln;
    updatePasswordScore();
    runCodeAudit();
  }

  /* =========================================================
     6. Rate Limiter & Sliding-Window Circuit Breaker Simulator
     ========================================================= */
  function initRateLimitLab() {
    var capSlider = document.getElementById("rlCapacity");
    var rateSlider = document.getElementById("rlRate");
    var capVal = document.getElementById("rlCapacityVal");
    var rateVal = document.getElementById("rlRateVal");
    var fillEl = document.getElementById("rlBucketFill");
    var metricsEl = document.getElementById("rlMetrics");
    var logEl = document.getElementById("rlLog");
    var oneBtn = document.getElementById("rlOneBtn");
    var burstBtn = document.getElementById("rlBurstBtn");
    var resetBtn = document.getElementById("rlResetBtn");
    var healthBtns = document.querySelectorAll("[data-cb-health]");
    var probeBtn = document.getElementById("cbProbeBtn");
    var cbMetricsEl = document.getElementById("cbMetrics");
    if (!capSlider || !rateSlider || !fillEl || !metricsEl || !logEl) return;

    var tokens = parseFloat(capSlider.value) || 8;
    var lastTime = performance.now();
    var allowedCount = 0;
    var deniedCount = 0;
    var openBlockedCount = 0;
    var reqSeq = 0;

    /* Sliding-window Circuit Breaker matching projects/circuit-breaker/breaker.py */
    var cb = {
      state: "CLOSED",
      downstream: "healthy",
      windowSize: 10,
      minCalls: 4,
      failureRate: 0.5,
      failureThreshold: 3,
      successThreshold: 2,
      window: [],
      consecutiveFailures: 0,
      consecutiveProbeSuccesses: 0,
      trips: 0
    };

    function windowFailRate() {
      if (cb.window.length === 0) return 0;
      var fails = cb.window.reduce(function (acc, ok) { return acc + (ok ? 0 : 1); }, 0);
      return fails / cb.window.length;
    }

    function callBreaker() {
      if (cb.state === "OPEN") {
        openBlockedCount++;
        return { code: 503, label: "503 Circuit OPEN (Fast-Fail Fallback)", cls: "open-circuit" };
      }

      var downstreamOk =
        cb.downstream === "healthy" ? true : cb.downstream === "failing" ? false : Math.random() >= 0.55;

      if (cb.state === "HALF_OPEN") {
        if (downstreamOk) {
          cb.consecutiveProbeSuccesses++;
          if (cb.consecutiveProbeSuccesses >= cb.successThreshold) {
            cb.state = "CLOSED";
            cb.window = [];
            cb.consecutiveFailures = 0;
            cb.consecutiveProbeSuccesses = 0;
            return { code: 200, label: "200 OK (Probe Passed → CLOSED)", cls: "ok" };
          }
          return { code: 200, label: "200 OK (HALF_OPEN Probe 1/2)", cls: "ok" };
        }
        cb.state = "OPEN";
        cb.consecutiveProbeSuccesses = 0;
        cb.trips++;
        return { code: 502, label: "502 Probe Failed → Re-OPENED", cls: "limited" };
      }

      /* CLOSED state */
      cb.window.push(downstreamOk);
      if (cb.window.length > cb.windowSize) cb.window.shift();

      if (downstreamOk) {
        cb.consecutiveFailures = 0;
        return { code: 200, label: "200 OK (Downstream Healthy)", cls: "ok" };
      }

      cb.consecutiveFailures++;
      var rate = windowFailRate();
      var shouldTrip =
        cb.consecutiveFailures >= cb.failureThreshold ||
        (cb.window.length >= cb.minCalls && rate >= cb.failureRate);

      if (shouldTrip) {
        cb.state = "OPEN";
        cb.consecutiveFailures = 0;
        cb.trips++;
        return { code: 502, label: "502 Downstream Fail → Tripped OPEN", cls: "limited" };
      }
      return { code: 502, label: "502 Downstream Fail (Recorded)", cls: "limited" };
    }

    function refill() {
      var now = performance.now();
      var cap = parseFloat(capSlider.value) || 8;
      var rate = parseFloat(rateSlider.value) || 2;
      var dt = Math.max(0, (now - lastTime) / 1000);
      lastTime = now;
      tokens = Math.min(cap, tokens + dt * rate);
      updateView();
    }

    function updateView() {
      var cap = parseFloat(capSlider.value) || 8;
      var rate = parseFloat(rateSlider.value) || 2;
      if (capVal) capVal.textContent = String(cap);
      if (rateVal) rateVal.textContent = rate.toFixed(1) + "/s";
      var pct = Math.max(0, Math.min(100, (tokens / cap) * 100));
      fillEl.style.setProperty("--bucket-pct", pct.toFixed(1) + "%");

      clearNode(metricsEl);
      metricsEl.appendChild(el("span", "chip", "Tokens: " + tokens.toFixed(2) + " / " + cap));
      metricsEl.appendChild(el("span", "badge badge-emerald", "200 OK: " + allowedCount));
      metricsEl.appendChild(el("span", "badge badge-rose", "429 Limited: " + deniedCount));
      metricsEl.appendChild(el("span", "badge badge-amber", "503 Breaker: " + openBlockedCount));

      if (cbMetricsEl) {
        clearNode(cbMetricsEl);
        var stateCls =
          cb.state === "CLOSED"
            ? "badge badge-emerald"
            : cb.state === "HALF_OPEN"
              ? "badge badge-amber"
              : "badge badge-rose";
        cbMetricsEl.appendChild(el("span", stateCls, "Breaker: " + cb.state));
        cbMetricsEl.appendChild(
          el("span", "chip", "Window Fail: " + Math.round(windowFailRate() * 100) + "% (" + cb.window.length + "/" + cb.windowSize + ")")
        );
        cbMetricsEl.appendChild(el("span", "chip", "Trips: " + cb.trips));
      }
    }

    function sendRequests(count) {
      refill();
      for (var i = 0; i < count; i++) {
        reqSeq++;
        var row;
        if (tokens < 1) {
          deniedCount++;
          row = el("div", "log-row limited");
          row.appendChild(el("span", "", "REQ #" + reqSeq));
          row.appendChild(el("span", "", "429 Too Many Requests (Token Empty)"));
        } else {
          tokens -= 1;
          var outcome = callBreaker();
          if (outcome.code === 200) allowedCount++;
          row = el("div", "log-row " + outcome.cls);
          row.appendChild(el("span", "", "REQ #" + reqSeq));
          row.appendChild(el("span", "", outcome.label));
        }
        logEl.insertBefore(row, logEl.firstChild);
      }
      while (logEl.children.length > 30) {
        logEl.removeChild(logEl.lastChild);
      }
      updateView();
    }

    if (oneBtn) oneBtn.addEventListener("click", function () { sendRequests(1); });
    if (burstBtn) burstBtn.addEventListener("click", function () { sendRequests(15); });
    if (probeBtn) {
      probeBtn.addEventListener("click", function () {
        if (cb.state === "OPEN") {
          cb.state = "HALF_OPEN";
          cb.consecutiveProbeSuccesses = 0;
          var row = el("div", "log-row open-circuit");
          row.appendChild(el("span", "", "CLOCK"));
          row.appendChild(el("span", "", "Reset timeout elapsed → HALF_OPEN"));
          logEl.insertBefore(row, logEl.firstChild);
          updateView();
        }
      });
    }

    healthBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        cb.downstream = btn.dataset.cbHealth || "healthy";
        healthBtns.forEach(function (b) { b.classList.toggle("active", b === btn); });
      });
    });

    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        tokens = parseFloat(capSlider.value) || 8;
        allowedCount = 0;
        deniedCount = 0;
        openBlockedCount = 0;
        reqSeq = 0;
        cb.state = "CLOSED";
        cb.window = [];
        cb.consecutiveFailures = 0;
        cb.consecutiveProbeSuccesses = 0;
        cb.trips = 0;
        clearNode(logEl);
        updateView();
      });
    }

    capSlider.addEventListener("input", function () {
      tokens = Math.min(tokens, parseFloat(capSlider.value) || 8);
      updateView();
    });
    rateSlider.addEventListener("input", updateView);

    window.setInterval(refill, 250);
    updateView();
  }

  /* =========================================================
     7. SmartATS Resume Matcher & Async DAG Visualizer
     ========================================================= */
  function initAtsDagLab() {
    var resumeInput = document.getElementById("atsResume");
    var jdInput = document.getElementById("atsJd");
    var atsOut = document.getElementById("atsOut");
    var dagGraph = document.getElementById("dagGraph");
    var dagRunBtn = document.getElementById("dagRunBtn");
    var dagResetBtn = document.getElementById("dagResetBtn");
    if (!resumeInput || !jdInput || !atsOut || !dagGraph) return;

    var TAXONOMY = [
      "python", "java", "javascript", "typescript", "react", "node.js",
      "express", "sql", "mongodb", "machine learning", "deep learning",
      "computer vision", "opencv", "pytorch", "tensorflow", "aws",
      "docker", "git", "rest api", "genai", "llm", "rag", "cyber security"
    ];

    function escapeRegex(s) {
      return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    }

    function extractSkills(text) {
      var lower = text.toLowerCase();
      return TAXONOMY.filter(function (skill) {
        var re = new RegExp("(^|[^a-z0-9+.#])" + escapeRegex(skill) + "($|[^a-z0-9+.#])", "i");
        return re.test(lower);
      });
    }

    function evaluateAts() {
      var rText = resumeInput.value.trim();
      var jText = jdInput.value.trim();
      clearNode(atsOut);

      if (!rText || !jText) {
        atsOut.appendChild(el("div", "status-banner is-empty", "Provide both Resume text and Job Description text to compute boundary-safe skill match."));
        return;
      }

      var rSkills = extractSkills(rText);
      var jSkills = extractSkills(jText);
      if (jSkills.length === 0) {
        atsOut.appendChild(el("div", "status-banner is-error", "No recognized technical skills detected in the Job Description."));
        return;
      }

      var matched = jSkills.filter(function (s) { return rSkills.indexOf(s) !== -1; });
      var missing = jSkills.filter(function (s) { return rSkills.indexOf(s) === -1; });
      var pct = Math.round((matched.length / jSkills.length) * 100);

      atsOut.appendChild(el("span", pct >= 70 ? "badge badge-emerald" : "badge badge-amber", "Match Score: " + pct + "%"));

      var matchWrap = el("div", "chip-row");
      matched.forEach(function (s) { matchWrap.appendChild(el("span", "chip", "✓ " + s)); });
      missing.forEach(function (s) { matchWrap.appendChild(el("span", "chip", "Missing: " + s)); });
      atsOut.appendChild(matchWrap);
    }

    resumeInput.addEventListener("input", evaluateAts);
    jdInput.addEventListener("input", evaluateAts);
    evaluateAts();

    var dagNodes = [
      { id: "ingest", title: "1. Ingest & Normalize Docs", deps: "Root" },
      { id: "bm25", title: "2a. Okapi BM25 Indexer", deps: "← Ingest" },
      { id: "vector", title: "2b. TF-IDF Vectorizer", deps: "← Ingest" },
      { id: "rrf", title: "3. Reciprocal Rank Fusion", deps: "← BM25 + Vector" },
      { id: "gate", title: "4. AppSec Policy & Grounding Gate", deps: "← RRF Fusion" }
    ];
    var states = Object.create(null);
    var dagTimer = null;

    function resetDag() {
      window.clearTimeout(dagTimer);
      dagNodes.forEach(function (n) { states[n.id] = "pending"; });
      renderDag();
    }

    function renderDag() {
      clearNode(dagGraph);
      dagNodes.forEach(function (n) {
        var st = states[n.id] || "pending";
        var row = el("div", "dag-node" + (st === "running" ? " is-running" : st === "done" ? " is-done" : ""));
        var left = document.createElement("div");
        left.appendChild(el("strong", "", n.title));
        left.appendChild(el("div", "muted mono", n.deps));
        row.appendChild(left);

        var badgeCls = st === "done" ? "badge badge-emerald" : st === "running" ? "badge badge-amber" : "badge";
        row.appendChild(el("span", badgeCls, st.toUpperCase()));
        dagGraph.appendChild(row);
      });
    }

    function runDag() {
      resetDag();
      var waves = [["ingest"], ["bm25", "vector"], ["rrf"], ["gate"]];
      var delay = motionQuery.matches ? 80 : 480;
      var wIdx = 0;

      function nextWave() {
        if (wIdx >= waves.length) return;
        var wave = waves[wIdx];
        wave.forEach(function (id) { states[id] = "running"; });
        renderDag();
        dagTimer = window.setTimeout(function () {
          wave.forEach(function (id) { states[id] = "done"; });
          renderDag();
          wIdx++;
          nextWave();
        }, delay);
      }
      nextWave();
    }

    if (dagRunBtn) dagRunBtn.addEventListener("click", runDag);
    if (dagResetBtn) dagResetBtn.addEventListener("click", resetDag);
    resetDag();
  }

  /* =========================================================
     8. Scaled Dot-Product Attention & Vector Index Quantization Lab
     ========================================================= */
  function initAttentionVectorLab() {
    var queryBtnsWrap = document.getElementById("attnQueryBtns");
    var causalToggle = document.getElementById("attnCausalToggle");
    var matrixEl = document.getElementById("attnMatrix");
    var outEl = document.getElementById("attnOutput");
    var dimSelect = document.getElementById("vecDim");
    var countSelect = document.getElementById("vecCount");
    var runVecBtn = document.getElementById("vecRunBtn");
    var vecOut = document.getElementById("vecResults");
    if (!queryBtnsWrap || !matrixEl || !outEl || !vecOut) return;

    var TOKENS = ["fabric", "sobel", "edge", "defect", "grade"];
    /* 4D semantic embeddings (Q/K) + 3D value vectors (V) */
    var Q = [
      [1.2, 0.3, 0.1, 0.2],
      [0.4, 1.3, 0.9, 0.1],
      [0.2, 1.1, 1.4, 0.3],
      [0.9, 0.6, 0.8, 1.2],
      [0.8, 0.2, 0.4, 1.3]
    ];
    var K = [
      [1.3, 0.2, 0.1, 0.1],
      [0.3, 1.4, 1.0, 0.2],
      [0.2, 1.0, 1.5, 0.2],
      [0.8, 0.7, 0.9, 1.3],
      [0.7, 0.2, 0.3, 1.4]
    ];
    var V = [
      [1.0, 0.0, 0.0],
      [0.2, 1.0, 0.2],
      [0.0, 0.9, 0.4],
      [0.5, 0.3, 1.0],
      [0.8, 0.1, 0.9]
    ];

    var selectedQuery = 1;
    var useCausalMask = false;

    function softmaxRow(scores) {
      var finite = scores.filter(function (s) { return s > -1e8; });
      var maxVal = finite.length ? Math.max.apply(null, finite) : 0;
      var exps = scores.map(function (s) { return s <= -1e8 ? 0 : Math.exp(s - maxVal); });
      var sum = exps.reduce(function (a, b) { return a + b; }, 0) || 1;
      return exps.map(function (e) { return e / sum; });
    }

    function renderAttention() {
      var d = Q[0].length;
      var scale = Math.sqrt(d);
      var weightsMatrix = [];

      for (var i = 0; i < TOKENS.length; i++) {
        var scores = [];
        for (var j = 0; j < TOKENS.length; j++) {
          if (useCausalMask && j > i) {
            scores.push(-1e9);
          } else {
            var dot = 0;
            for (var c = 0; c < d; c++) dot += Q[i][c] * K[j][c];
            scores.push(dot / scale);
          }
        }
        weightsMatrix.push(softmaxRow(scores));
      }

      clearNode(queryBtnsWrap);
      TOKENS.forEach(function (tok, idx) {
        var btn = el("button", "tab" + (idx === selectedQuery ? " active" : ""), "q" + idx + ": " + tok);
        btn.type = "button";
        btn.setAttribute("aria-pressed", idx === selectedQuery ? "true" : "false");
        btn.addEventListener("click", function () {
          selectedQuery = idx;
          renderAttention();
        });
        queryBtnsWrap.appendChild(btn);
      });

      clearNode(matrixEl);
      var header = el("div", "attn-row");
      header.appendChild(el("div", "attn-header-cell", "Q \\ K"));
      TOKENS.forEach(function (tok) {
        header.appendChild(el("div", "attn-header-cell", tok));
      });
      matrixEl.appendChild(header);

      weightsMatrix.forEach(function (rowWeights, rIdx) {
        var row = el("div", "attn-row" + (rIdx === selectedQuery ? " is-selected" : ""));
        row.appendChild(
          el("div", "attn-row-label" + (rIdx === selectedQuery ? " is-selected" : ""), TOKENS[rIdx])
        );
        rowWeights.forEach(function (w, cIdx) {
          var cell = el("div", "attn-cell", useCausalMask && cIdx > rIdx ? "—" : w.toFixed(2));
          var alpha = useCausalMask && cIdx > rIdx ? 0.04 : 0.08 + w * 0.72;
          cell.style.setProperty("--attn-a", alpha.toFixed(3));
          row.appendChild(cell);
        });
        matrixEl.appendChild(row);
      });

      /* Compute context vector Attention(Q_sel, K, V) */
      var selW = weightsMatrix[selectedQuery];
      var ctxVec = [0, 0, 0];
      for (var vi = 0; vi < TOKENS.length; vi++) {
        for (var k = 0; k < 3; k++) {
          ctxVec[k] += selW[vi] * V[vi][k];
        }
      }

      var topKeyIdx = 0;
      selW.forEach(function (w, idx) {
        if (w > selW[topKeyIdx]) topKeyIdx = idx;
      });

      clearNode(outEl);
      outEl.appendChild(
        el("span", "badge badge-emerald", "Peak Focus: \"" + TOKENS[selectedQuery] + "\" → \"" + TOKENS[topKeyIdx] + "\" (" + (selW[topKeyIdx] * 100).toFixed(1) + "%)")
      );
      outEl.appendChild(
        el("span", "chip", "Context Vec: [" + ctxVec.map(function (v) { return v.toFixed(3); }).join(", ") + "]")
      );
    }

    if (causalToggle) {
      causalToggle.addEventListener("click", function () {
        useCausalMask = !useCausalMask;
        causalToggle.classList.toggle("active", useCausalMask);
        causalToggle.setAttribute("aria-pressed", useCausalMask ? "true" : "false");
        causalToggle.textContent = useCausalMask ? "Causal Mask: ON" : "Causal Mask: OFF";
        renderAttention();
      });
    }

    /* Part B: Vector Index Float64 vs Int8 Scalar Quantization */
    function seededRand(seed) {
      var s = seed % 2147483647;
      if (s <= 0) s += 2147483646;
      return function () {
        s = (s * 16807) % 2147483647;
        return (s - 1) / 2147483646;
      };
    }

    function cosine(a, b) {
      var dot = 0, na = 0, nb = 0;
      for (var i = 0; i < a.length; i++) {
        dot += a[i] * b[i];
        na += a[i] * a[i];
        nb += b[i] * b[i];
      }
      var denom = Math.sqrt(na) * Math.sqrt(nb);
      return denom > 0 ? dot / denom : 0;
    }

    function quantizeVec(vec) {
      var peak = 0;
      for (var i = 0; i < vec.length; i++) {
        var av = Math.abs(vec[i]);
        if (av > peak) peak = av;
      }
      var scale = peak > 0 ? peak / 127.0 : 1.0;
      var codes = new Int8Array(vec.length);
      for (var j = 0; j < vec.length; j++) {
        codes[j] = Math.max(-127, Math.min(127, Math.round(vec[j] / scale)));
      }
      return { codes: codes, scale: scale };
    }

    function dequantizeVec(q) {
      var out = new Array(q.codes.length);
      for (var i = 0; i < q.codes.length; i++) {
        out[i] = q.codes[i] * q.scale;
      }
      return out;
    }

    function topK(vectors, query, k) {
      var scored = vectors.map(function (v, idx) {
        return { idx: idx, score: cosine(v, query) };
      });
      scored.sort(function (a, b) { return b.score - a.score; });
      return scored.slice(0, k).map(function (r) { return r.idx; });
    }

    function runVectorBenchmark() {
      var dim = parseInt(dimSelect ? dimSelect.value : "32", 10) || 32;
      var count = parseInt(countSelect ? countSelect.value : "500", 10) || 500;
      var k = 10;
      var rng = seededRand(42 + dim + count);

      var vectors = [];
      for (var i = 0; i < count; i++) {
        var v = new Array(dim);
        for (var d = 0; d < dim; d++) v[d] = rng() * 2 - 1;
        vectors.push(v);
      }

      var quantized = vectors.map(quantizeVec);
      var dequantized = quantized.map(dequantizeVec);

      var queries = 12;
      var hits = 0;
      for (var q = 0; q < queries; q++) {
        var qVec = vectors[(q * 37) % count].map(function (val) {
          return val + (rng() - 0.5) * 0.15;
        });
        var exactTop = topK(vectors, qVec, k);
        var quantTop = topK(dequantized, qVec, k);
        var exactSet = Object.create(null);
        exactTop.forEach(function (id) { exactSet[id] = true; });
        quantTop.forEach(function (id) { if (exactSet[id]) hits++; });
      }

      var recall = hits / (queries * k);
      var floatBytes = count * dim * 8;
      var int8Bytes = count * dim + count * 8;
      var ratio = floatBytes / int8Bytes;

      clearNode(vecOut);
      var grid = el("div", "quant-compare-grid");

      var b1 = el("div", "metric-box");
      b1.appendChild(el("span", "", "Recall@" + k + " (Int8 vs Float64)"));
      b1.appendChild(el("b", "", recall.toFixed(3)));
      grid.appendChild(b1);

      var b2 = el("div", "metric-box");
      b2.appendChild(el("span", "", "Compression Ratio"));
      b2.appendChild(el("b", "", ratio.toFixed(2) + "x smaller"));
      grid.appendChild(b2);

      var b3 = el("div", "metric-box");
      b3.appendChild(el("span", "", "Float64 Index RAM"));
      b3.appendChild(el("b", "", (floatBytes / 1024).toFixed(1) + " KB"));
      grid.appendChild(b3);

      var b4 = el("div", "metric-box");
      b4.appendChild(el("span", "", "Int8 + Scale RAM"));
      b4.appendChild(el("b", "", (int8Bytes / 1024).toFixed(1) + " KB"));
      grid.appendChild(b4);

      vecOut.appendChild(grid);
    }

    if (dimSelect) dimSelect.addEventListener("change", runVectorBenchmark);
    if (countSelect) countSelect.addEventListener("change", runVectorBenchmark);
    if (runVecBtn) runVecBtn.addEventListener("click", runVectorBenchmark);

    renderAttention();
    runVectorBenchmark();
  }

  /* =========================================================
     9. MLOps Drift Gate & PSI / KS Simulator
     ========================================================= */
  function initDriftLab() {
    var shiftInput = document.getElementById("driftShift");
    var scaleInput = document.getElementById("driftScale");
    var shiftVal = document.getElementById("driftShiftVal");
    var scaleVal = document.getElementById("driftScaleVal");
    var out = document.getElementById("driftMetricsOut");
    var canvas = document.getElementById("driftCanvas");
    var btnStable = document.getElementById("driftPresetStable");
    var btnWarn = document.getElementById("driftPresetWarn");
    var btnCritical = document.getElementById("driftPresetCritical");
    if (!shiftInput || !scaleInput || !out || !canvas || !canvas.getContext) return;

    function normCdf(z) {
      var t = 1 / (1 + 0.2316419 * Math.abs(z));
      var d = 0.3989423 * Math.exp((-z * z) / 2);
      var p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274))));
      return z > 0 ? 1 - p : p;
    }

    function renderDrift() {
      var shift = parseFloat(shiftInput.value) || 0;
      var scale = parseFloat(scaleInput.value) || 1;
      if (shiftVal) shiftVal.textContent = shift.toFixed(2);
      if (scaleVal) scaleVal.textContent = scale.toFixed(2);

      // 10 reference-quantile equal-probability bins over [-3, 3]
      var bins = 10;
      var refCounts = [];
      var curCounts = [];
      var psi = 0;
      var maxKs = 0;
      var edges = [-3.0, -1.2816, -0.8416, -0.5244, -0.2533, 0.0, 0.2533, 0.5244, 0.8416, 1.2816, 3.0];

      for (var i = 0; i < bins; i++) {
        var rMass = 1 / bins;
        var pLo = normCdf((edges[i] - shift) / scale);
        var pHi = normCdf((edges[i + 1] - shift) / scale);
        var cMass = Math.max(0.0005, i === 0 ? pHi : i === bins - 1 ? 1 - pLo : pHi - pLo);
        refCounts.push(rMass);
        curCounts.push(cMass);
        psi += (cMass - rMass) * Math.log(cMass / rMass);
        var refCdf = (i + 1) / bins;
        var curCdf = normCdf((edges[i + 1] - shift) / scale);
        maxKs = Math.max(maxKs, Math.abs(refCdf - curCdf));
      }

      var status = "PASS (Promote Candidate)";
      var badgeCls = "badge badge-emerald";
      if (psi >= 0.25) {
        status = "REJECT / EXIT 2 (Critical Shift)";
        badgeCls = "badge badge-rose";
      } else if (psi >= 0.1) {
        status = "WARN (Investigate Shift)";
        badgeCls = "badge badge-amber";
      }

      clearNode(out);
      var row = el("div", "inline-row");
      row.appendChild(el("span", badgeCls, status));
      row.appendChild(el("span", "chip", "PSI: " + psi.toFixed(3)));
      row.appendChild(el("span", "chip", "KS Stat: " + maxKs.toFixed(3)));
      out.appendChild(row);

      var ctx = canvas.getContext("2d");
      var w = canvas.width;
      var h = canvas.height;
      ctx.clearRect(0, 0, w, h);
      var pad = 28;
      var plotW = w - pad * 2;
      var plotH = h - 44;
      var maxMass = Math.max.apply(null, refCounts.concat(curCounts, [0.22]));
      var slotW = plotW / bins;

      for (var b = 0; b < bins; b++) {
        var rx = pad + b * slotW + 3;
        var bw = (slotW - 10) / 2;
        var rh = (refCounts[b] / maxMass) * plotH;
        var ch = (curCounts[b] / maxMass) * plotH;
        ctx.fillStyle = "rgba(96, 165, 250, 0.75)";
        ctx.fillRect(rx, h - 22 - rh, bw, rh);
        ctx.fillStyle = psi >= 0.25 ? "rgba(251, 113, 133, 0.85)" : psi >= 0.1 ? "rgba(251, 191, 36, 0.85)" : "rgba(52, 211, 153, 0.85)";
        ctx.fillRect(rx + bw + 2, h - 22 - ch, bw, ch);
      }
      ctx.fillStyle = "#94a3b8";
      ctx.font = "11px monospace";
      ctx.fillText("Reference Quantiles (Blue) vs Live Distribution", pad, 14);
    }

    function applyPreset(s, sc) {
      shiftInput.value = String(s);
      scaleInput.value = String(sc);
      renderDrift();
    }

    shiftInput.addEventListener("input", renderDrift);
    scaleInput.addEventListener("input", renderDrift);
    if (btnStable) btnStable.addEventListener("click", function () { applyPreset(0.15, 1.0); });
    if (btnWarn) btnWarn.addEventListener("click", function () { applyPreset(0.55, 1.15); });
    if (btnCritical) btnCritical.addEventListener("click", function () { applyPreset(1.35, 1.4); });
    renderDrift();
  }

  /* =========================================================
     10. Cloud-Native K8s HPA & Probe Simulator
     ========================================================= */
  function initCloudLab() {
    var rpsInput = document.getElementById("cloudRps");
    var rpsVal = document.getElementById("cloudRpsVal");
    var dbBtn = document.getElementById("cloudDbToggle");
    var out = document.getElementById("cloudOut");
    if (!rpsInput || !out) return;

    var dbBrownout = false;

    function renderCloud() {
      var rps = parseInt(rpsInput.value, 10) || 450;
      if (rpsVal) rpsVal.textContent = String(rps);

      var capacityPerPod = 180;
      var targetUtil = 0.65;
      var desired = Math.max(3, Math.min(12, Math.ceil(rps / (capacityPerPod * targetUtil))));
      var cpuPct = Math.min(99, Math.round((rps / (desired * capacityPerPod)) * 100));

      clearNode(out);
      var badges = el("div", "inline-row");
      badges.appendChild(el("span", "badge badge-emerald", "/health Liveness: 200 OK"));
      badges.appendChild(
        el("span", dbBrownout ? "badge badge-rose" : "badge badge-emerald", dbBrownout ? "/ready Readiness: 503 Hold" : "/ready Readiness: 200 Traffic OK")
      );
      badges.appendChild(el("span", "chip", "HPA Pods: " + desired + " / 12 (PDB min=2)"));
      badges.appendChild(el("span", "chip", "CPU Load: " + cpuPct + "%"));
      out.appendChild(badges);

      var note = el(
        "p",
        "muted",
        dbBrownout
          ? "PostgreSQL brownout active: /health stays green so Kubernetes avoids destructive pod restart loops while /ready removes pods from Ingress rotation."
          : "All " + desired + " non-root pods (uid 10001) pass liveness and readiness probes, serving " + Math.round(rps / desired) + " req/s per replica."
      );
      out.appendChild(note);

      var podsGrid = el("div", "quant-compare-grid");
      for (var p = 1; p <= desired; p++) {
        var box = el("div", "metric-box");
        box.appendChild(el("span", "", "pod-api-" + p + " (uid 10001)"));
        box.appendChild(el("b", "", dbBrownout ? "ALIVE / NOT READY" : "READY · " + cpuPct + "% CPU"));
        podsGrid.appendChild(box);
      }
      out.appendChild(podsGrid);
    }

    rpsInput.addEventListener("input", renderCloud);
    if (dbBtn) {
      dbBtn.addEventListener("click", function () {
        dbBrownout = !dbBrownout;
        dbBtn.setAttribute("aria-pressed", dbBrownout ? "true" : "false");
        dbBtn.classList.toggle("active", dbBrownout);
        dbBtn.textContent = "Simulate PostgreSQL Brownout: " + (dbBrownout ? "ON" : "OFF");
        renderCloud();
      });
    }
    renderCloud();
  }

  document.addEventListener("DOMContentLoaded", function () {
    if (!document.getElementById("labsWorkspace")) return;
    initLabTabs();
    initRagLab();
    initVisionLab();
    initQuantumLab();
    initQuboLab();
    initAppSecLab();
    initRateLimitLab();
    initAtsDagLab();
    initAttentionVectorLab();
    initDriftLab();
    initCloudLab();
  });
})();
