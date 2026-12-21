(function () {
  "use strict";

  var DATA = window.PORTFOLIO_DATA || {};
  var motionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");

  function reducedMotion() {
    return motionQuery.matches;
  }

  function safeUrl(raw, allowSvgData) {
    if (typeof raw !== "string") return "#";
    var url = raw.trim();
    if (!url) return "#";
    if (allowSvgData && url.indexOf("data:image/svg+xml") === 0) {
      return url;
    }
    if (url.indexOf("//") === 0) return "#";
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

  function escapeSvgText(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function buildPortraitFallbackSvg() {
    var svg =
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 500">' +
      "<defs>" +
      '<linearGradient id="g1" x1="0" y1="0" x2="1" y2="1">' +
      '<stop offset="0%" stop-color="#0f172a"/>' +
      '<stop offset="55%" stop-color="#172554"/>' +
      '<stop offset="100%" stop-color="#2e1065"/>' +
      "</linearGradient>" +
      '<linearGradient id="g2" x1="0" y1="0" x2="1" y2="0">' +
      '<stop offset="0%" stop-color="#60a5fa"/>' +
      '<stop offset="100%" stop-color="#a78bfa"/>' +
      "</linearGradient>" +
      "</defs>" +
      '<rect width="400" height="500" rx="28" fill="url(#g1)"/>' +
      '<circle cx="200" cy="196" r="88" fill="none" stroke="url(#g2)" stroke-width="3" opacity="0.65"/>' +
      '<circle cx="200" cy="196" r="72" fill="#0b1222" stroke="rgba(148,163,184,0.3)" stroke-width="1.5"/>' +
      '<text x="200" y="208" text-anchor="middle" fill="#f1f5f9" font-family="monospace" font-size="44" font-weight="700" letter-spacing="4">MKK</text>' +
      '<text x="200" y="338" text-anchor="middle" fill="#f1f5f9" font-family="sans-serif" font-size="20" font-weight="700">Madicherla Kanthi Kiran</text>' +
      '<text x="200" y="368" text-anchor="middle" fill="#94a3b8" font-family="monospace" font-size="13">AI / ML · CV · FULL-STACK</text>' +
      '<rect x="115" y="396" width="170" height="32" rx="16" fill="rgba(96,165,250,0.16)" stroke="rgba(96,165,250,0.45)"/>' +
      '<text x="200" y="417" text-anchor="middle" fill="#60a5fa" font-family="monospace" font-size="12" font-weight="700">VIT-AP · 2022–2027</text>' +
      "</svg>";
    return "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg);
  }

  function buildCertificateFallbackSvg(title, issuer, code) {
    var safeTitle = escapeSvgText(title).slice(0, 34);
    var safeIssuer = escapeSvgText(issuer).slice(0, 42);
    var safeCode = escapeSvgText(code || "VERIFIED");
    var svg =
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 300">' +
      "<defs>" +
      '<linearGradient id="cg" x1="0" y1="0" x2="1" y2="1">' +
      '<stop offset="0%" stop-color="#0b1222"/>' +
      '<stop offset="100%" stop-color="#172554"/>' +
      "</linearGradient>" +
      "</defs>" +
      '<rect width="480" height="300" rx="18" fill="url(#cg)"/>' +
      '<rect x="16" y="16" width="448" height="268" rx="12" fill="none" stroke="rgba(96,165,250,0.42)" stroke-width="1.5"/>' +
      '<rect x="34" y="36" width="110" height="26" rx="13" fill="rgba(52,211,153,0.16)" stroke="rgba(52,211,153,0.45)"/>' +
      '<text x="89" y="53" text-anchor="middle" fill="#34d399" font-family="monospace" font-size="11" font-weight="700">' +
      safeCode +
      "</text>" +
      '<circle cx="418" cy="58" r="22" fill="rgba(167,139,250,0.16)" stroke="rgba(167,139,250,0.5)"/>' +
      '<text x="418" y="63" text-anchor="middle" fill="#a78bfa" font-family="monospace" font-size="12" font-weight="700">MKK</text>' +
      '<text x="34" y="128" fill="#60a5fa" font-family="monospace" font-size="12" font-weight="700">VERIFIED CREDENTIAL</text>' +
      '<text x="34" y="165" fill="#f1f5f9" font-family="sans-serif" font-size="20" font-weight="700">' +
      safeTitle +
      "</text>" +
      '<text x="34" y="198" fill="#94a3b8" font-family="sans-serif" font-size="14">' +
      safeIssuer +
      "</text>" +
      '<line x1="34" y1="234" x2="446" y2="234" stroke="rgba(148,163,184,0.22)"/>' +
      '<text x="34" y="258" fill="#94a3b8" font-family="monospace" font-size="11">Madicherla Kanthi Kiran · Portfolio Credential</text>' +
      "</svg>";
    return "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg);
  }

  function attachImageFallback(img, fallbackDataUri) {
    if (!img) return;
    function applyFallback() {
      if (img.dataset.fallbackApplied === "1") return;
      img.dataset.fallbackApplied = "1";
      img.src = safeUrl(fallbackDataUri, true);
    }
    img.addEventListener("error", applyFallback);
    if (img.complete && img.naturalWidth === 0) {
      applyFallback();
    }
  }

  var toastTimer = null;
  function showToast(message) {
    var toast = document.getElementById("toast");
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add("is-visible");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(function () {
      toast.classList.remove("is-visible");
    }, 2400);
  }

  function copyEmailToClipboard() {
    var email = DATA.email || "rockingkanthi12345@gmail.com";
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(email).then(
        function () {
          showToast("Email copied: " + email);
        },
        function () {
          showToast("Email: " + email);
        }
      );
    } else {
      showToast("Email: " + email);
    }
  }

  /* Neural Constellation Background Canvas */
  function initNeuralCanvas() {
    var canvas = document.getElementById("bgCanvas");
    if (!canvas || !canvas.getContext) return;
    var ctx = canvas.getContext("2d");
    var rafId = null;
    var nodes = [];
    var pointer = { x: -9999, y: -9999, active: false };

    function resize() {
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      var w = window.innerWidth;
      var h = window.innerHeight;
      canvas.width = Math.floor(w * dpr);
      canvas.height = Math.floor(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

      var targetCount = w < 720 ? 22 : 46;
      if (nodes.length !== targetCount) {
        nodes = [];
        for (var i = 0; i < targetCount; i++) {
          nodes.push({
            x: Math.random() * w,
            y: Math.random() * h,
            vx: (Math.random() - 0.5) * 0.42,
            vy: (Math.random() - 0.5) * 0.42,
            r: 1.4 + Math.random() * 1.8
          });
        }
      }
    }

    function drawFrame() {
      if (reducedMotion() || document.hidden) {
        rafId = null;
        return;
      }
      var w = window.innerWidth;
      var h = window.innerHeight;
      ctx.clearRect(0, 0, w, h);

      var maxDist = w < 720 ? 115 : 145;
      for (var i = 0; i < nodes.length; i++) {
        var n = nodes[i];
        n.x += n.vx;
        n.y += n.vy;
        if (n.x < 0 || n.x > w) n.vx *= -1;
        if (n.y < 0 || n.y > h) n.vy *= -1;
        n.x = Math.max(0, Math.min(w, n.x));
        n.y = Math.max(0, Math.min(h, n.y));
      }

      for (var a = 0; a < nodes.length; a++) {
        var curTheme = document.documentElement.dataset.theme || "dark";
        var isLightTheme = curTheme === "light";
        var isCyberTheme = curTheme === "midnight";
        var na = nodes[a];
        for (var b = a + 1; b < nodes.length; b++) {
          var nb = nodes[b];
          var dx = na.x - nb.x;
          var dy = na.y - nb.y;
          var dist = Math.hypot(dx, dy);
          if (dist < maxDist) {
            var alpha = (1 - dist / maxDist) * (isLightTheme ? 0.18 : 0.24);
            var edgeColor = isLightTheme
              ? "rgba(37, 99, 235, "
              : isCyberTheme
                ? "rgba(45, 212, 191, "
                : "rgba(96, 165, 250, ";
            ctx.strokeStyle = edgeColor + alpha.toFixed(3) + ")";
            ctx.lineWidth = 1;
            ctx.beginPath();
            ctx.moveTo(na.x, na.y);
            ctx.lineTo(nb.x, nb.y);
            ctx.stroke();
          }
        }
        if (pointer.active) {
          var pdx = na.x - pointer.x;
          var pdy = na.y - pointer.y;
          var pdist = Math.hypot(pdx, pdy);
          if (pdist < 175) {
            var palpha = (1 - pdist / 175) * (isLightTheme ? 0.28 : 0.36);
            var ptrColor = isLightTheme
              ? "rgba(124, 58, 237, "
              : isCyberTheme
                ? "rgba(52, 211, 153, "
                : "rgba(167, 139, 250, ";
            ctx.strokeStyle = ptrColor + palpha.toFixed(3) + ")";
            ctx.lineWidth = 1.2;
            ctx.beginPath();
            ctx.moveTo(na.x, na.y);
            ctx.lineTo(pointer.x, pointer.y);
            ctx.stroke();
          }
        }
      }

      for (var k = 0; k < nodes.length; k++) {
        var pt = nodes[k];
        var dotTheme = document.documentElement.dataset.theme || "dark";
        ctx.fillStyle =
          dotTheme === "light"
            ? "rgba(37, 99, 235, 0.55)"
            : dotTheme === "midnight"
              ? "rgba(52, 211, 153, 0.78)"
              : "rgba(147, 197, 253, 0.72)";
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, pt.r, 0, Math.PI * 2);
        ctx.fill();
      }

      rafId = window.requestAnimationFrame(drawFrame);
    }

    resize();
    window.addEventListener("resize", resize, { passive: true });
    window.addEventListener(
      "pointermove",
      function (e) {
        pointer.x = e.clientX;
        pointer.y = e.clientY;
        pointer.active = true;
      },
      { passive: true }
    );
    window.addEventListener("pointerleave", function () {
      pointer.active = false;
    });
    document.addEventListener("visibilitychange", function () {
      if (!document.hidden && !reducedMotion() && rafId === null) {
        rafId = window.requestAnimationFrame(drawFrame);
      }
    });

    if (!reducedMotion()) {
      rafId = window.requestAnimationFrame(drawFrame);
    }
  }

  /* Scroll progress + Spotlight + Card 3D tilt + Magnetic buttons */
  function initPointerAndScrollEffects() {
    var root = document.documentElement;

    function updateProgress() {
      var scrollable = root.scrollHeight - root.clientHeight;
      var pct = scrollable > 0 ? (root.scrollTop / scrollable) * 100 : 0;
      root.style.setProperty("--scroll-pct", Math.min(100, Math.max(0, pct)).toFixed(2) + "%");
    }

    updateProgress();
    window.addEventListener("scroll", updateProgress, { passive: true });

    if (reducedMotion()) return;

    window.addEventListener(
      "pointermove",
      function (e) {
        if (reducedMotion()) return;
        root.style.setProperty("--spot-x", e.clientX + "px");
        root.style.setProperty("--spot-y", e.clientY + "px");
      },
      { passive: true }
    );

    if (window.matchMedia("(pointer: fine)").matches) {
      document.querySelectorAll(".magnetic").forEach(function (btn) {
        btn.addEventListener("pointermove", function (e) {
          if (reducedMotion()) return;
          var r = btn.getBoundingClientRect();
          var dx = (e.clientX - r.left - r.width / 2) * 0.18;
          var dy = (e.clientY - r.top - r.height / 2) * 0.18;
          btn.style.transform = "translate(" + dx.toFixed(1) + "px, " + dy.toFixed(1) + "px)";
        });
        btn.addEventListener("pointerleave", function () {
          btn.style.transform = "";
        });
      });
    }
  }

  function bindCardEffects(card) {
    if (!card || card.dataset.fxBound === "1") return;
    card.dataset.fxBound = "1";
    if (!window.matchMedia("(pointer: fine)").matches) return;

    card.addEventListener("pointermove", function (e) {
      if (reducedMotion()) return;
      var r = card.getBoundingClientRect();
      var px = e.clientX - r.left;
      var py = e.clientY - r.top;
      card.style.setProperty("--mx", px + "px");
      card.style.setProperty("--my", py + "px");
      var x = px / r.width - 0.5;
      var y = py / r.height - 0.5;
      card.style.transform =
        "perspective(920px) rotateY(" +
        (x * 4.5).toFixed(2) +
        "deg) rotateX(" +
        (-y * 4.5).toFixed(2) +
        "deg) translateY(-4px)";
    });

    card.addEventListener("pointerleave", function () {
      card.style.transform = "";
    });
  }

  /* Kinetic Role Cycler */
  function initRoleCycler() {
    var roleEl = document.getElementById("role");
    var roles = DATA.roles || [];
    if (!roleEl || roles.length === 0) return;

    var idx = 0;
    roleEl.textContent = roles[0];
    if (reducedMotion()) return;

    window.setInterval(function () {
      if (reducedMotion() || document.hidden) return;
      idx = (idx + 1) % roles.length;
      roleEl.classList.add("is-fading");
      window.setTimeout(function () {
        roleEl.textContent = roles[idx];
        roleEl.classList.remove("is-fading");
      }, 240);
    }, 2800);
  }

  /* Reveal & Counters */
  function initRevealAndCounters() {
    var revealEls = document.querySelectorAll(".reveal");
    if (reducedMotion() || !("IntersectionObserver" in window)) {
      revealEls.forEach(function (node) {
        node.classList.add("in");
        node.querySelectorAll(".bar-fill").forEach(function (bar) {
          bar.style.setProperty("--bar-w", (bar.dataset.w || "0") + "%");
        });
      });
    } else {
      var io = new IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            if (!entry.isIntersecting) return;
            entry.target.classList.add("in");
            entry.target.querySelectorAll(".bar-fill").forEach(function (bar) {
              bar.style.setProperty("--bar-w", (bar.dataset.w || "0") + "%");
            });
            io.unobserve(entry.target);
          });
        },
        { threshold: 0.1 }
      );
      revealEls.forEach(function (node) {
        io.observe(node);
      });
    }

    var countEls = document.querySelectorAll("[data-count]");
    function formatCount(node, val) {
      var target = parseFloat(node.dataset.count || "0");
      var prefix = node.dataset.prefix || "";
      var suffix = node.dataset.suffix || "";
      var formatted = target % 1 !== 0 ? val.toFixed(1) : String(Math.round(val));
      node.textContent = prefix + formatted + suffix;
    }

    if (reducedMotion() || !("IntersectionObserver" in window)) {
      countEls.forEach(function (node) {
        formatCount(node, parseFloat(node.dataset.count || "0"));
      });
      return;
    }

    var cio = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          var node = entry.target;
          var target = parseFloat(node.dataset.count || "0");
          var start = performance.now();
          var duration = 900;

          function tick(now) {
            var t = Math.min(1, (now - start) / duration);
            var eased = 1 - Math.pow(1 - t, 3);
            formatCount(node, target * eased);
            if (t < 1) {
              window.requestAnimationFrame(tick);
            } else {
              formatCount(node, target);
            }
          }
          window.requestAnimationFrame(tick);
          cio.unobserve(node);
        });
      },
      { threshold: 0.15 }
    );
    countEls.forEach(function (node) {
      cio.observe(node);
    });
  }

  /* Modal Manager (Accessible Dialogs) */
  var activeDialog = null;
  var lastTriggerEl = null;

  function openDialog(backdrop, triggerEl) {
    if (!backdrop) return;
    if (activeDialog && activeDialog !== backdrop) {
      closeActiveDialog(true);
    }
    lastTriggerEl = triggerEl || document.activeElement;
    backdrop.classList.add("is-open");
    activeDialog = backdrop;
    var focusTarget =
      backdrop.querySelector("input, button, [href], [tabindex]:not([tabindex='-1'])") ||
      backdrop;
    window.setTimeout(function () {
      if (focusTarget && focusTarget.focus) focusTarget.focus();
    }, 10);
  }

  function closeActiveDialog(skipRestore) {
    if (!activeDialog) return;
    activeDialog.classList.remove("is-open");
    var menuBtn = document.getElementById("menuBtn");
    if (activeDialog.id === "mobileDrawer" && menuBtn) {
      menuBtn.setAttribute("aria-expanded", "false");
    }
    activeDialog = null;
    if (!skipRestore && lastTriggerEl && lastTriggerEl.focus) {
      lastTriggerEl.focus();
    }
    lastTriggerEl = null;
  }

  function initDialogClosers() {
    document.querySelectorAll(".modal-backdrop").forEach(function (backdrop) {
      backdrop.addEventListener("click", function (e) {
        if (e.target === backdrop) {
          closeActiveDialog(false);
        }
      });
    });

    document.querySelectorAll("[data-close-dialog]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        closeActiveDialog(false);
      });
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && activeDialog) {
        e.preventDefault();
        closeActiveDialog(false);
      }
    });
  }

  /* Project Case-Study Modal */
  function openProjectModal(project, triggerEl) {
    var backdrop = document.getElementById("projectModal");
    if (!backdrop || !project) return;

    var badgeEl = document.getElementById("modalBadge");
    var titleEl = document.getElementById("modalTitle");
    var summaryEl = document.getElementById("modalSummary");
    var problemEl = document.getElementById("modalProblem");
    var archEl = document.getElementById("modalArch");
    var stackEl = document.getElementById("modalStack");
    var metricsEl = document.getElementById("modalMetrics");
    var actionsEl = document.getElementById("modalActions");

    if (badgeEl) badgeEl.textContent = project.badge || "Engineering";
    if (titleEl) titleEl.textContent = project.title || "";
    if (summaryEl) summaryEl.textContent = project.summary || "";
    if (problemEl) problemEl.textContent = project.problem || "";

    if (archEl) {
      clearNode(archEl);
      var steps = project.architecture || [];
      steps.forEach(function (step, idx) {
        archEl.appendChild(el("span", "arch-step", step));
        if (idx < steps.length - 1) {
          archEl.appendChild(el("span", "arch-arrow", "→"));
        }
      });
    }

    if (stackEl) {
      clearNode(stackEl);
      (project.stack || []).forEach(function (tech) {
        stackEl.appendChild(el("span", "chip", tech));
      });
    }

    if (metricsEl) {
      clearNode(metricsEl);
      (project.metrics || []).forEach(function (m) {
        var box = el("div", "metric-box");
        box.appendChild(el("span", "", m.label));
        box.appendChild(el("b", "", m.value));
        metricsEl.appendChild(box);
      });
    }

    if (actionsEl) {
      clearNode(actionsEl);
      if (project.playground) {
        var labLink = el("a", "btn", "Launch Live Demo →");
        labLink.setAttribute("href", safeUrl(project.playground, false));
        actionsEl.appendChild(labLink);
      }
      if (project.github) {
        var ghLink = el("a", "btn ghost", "View Source on GitHub →");
        ghLink.setAttribute("href", safeUrl(project.github, false));
        ghLink.setAttribute("target", "_blank");
        ghLink.setAttribute("rel", "noopener noreferrer");
        actionsEl.appendChild(ghLink);

        var copyRepoBtn = el("button", "btn ghost", "Copy Link");
        copyRepoBtn.type = "button";
        copyRepoBtn.addEventListener("click", function () {
          var urlToCopy = safeUrl(project.github, false);
          if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(urlToCopy).then(
              function () { showToast("Copied repository URL"); },
              function () { showToast(urlToCopy); }
            );
          } else {
            showToast(urlToCopy);
          }
        });
        actionsEl.appendChild(copyRepoBtn);
      } else {
        actionsEl.appendChild(el("span", "code-note", "Case Study / Code on Request"));
      }
    }

    openDialog(backdrop, triggerEl);
  }

  /* Projects Section (Home + Catalog Explorer) */
  function initProjectsSection() {
    var tabsContainer = document.getElementById("projectTabs");
    var grid = document.getElementById("projects");
    var emptyEl = document.getElementById("projectsEmpty");
    var searchInput = document.getElementById("projectSearch");
    var countEl = document.getElementById("projectCount");
    var resetBtn = document.getElementById("resetCatalogFilters");
    var legacyBanner = document.getElementById("legacyLabBanner");
    if (!tabsContainer || !grid || !DATA.projects) return;

    var featuredOnlyAll = grid.dataset.featuredOnly === "true";
    var activeCategory = "all";
    var searchQuery = "";

    function handleCatalogHash() {
      var rawHash = window.location.hash.replace(/^#/, "");
      if (!rawHash) return;

      var matchedLab = (DATA.playgrounds || []).find(function (l) {
        return l.id === rawHash;
      });
      if (matchedLab && legacyBanner) {
        clearNode(legacyBanner);
        legacyBanner.classList.remove("is-hidden");
        var msg = el(
          "span",
          "",
          "Looking for the interactive " + matchedLab.short + " workbench? Labs now live in our dedicated 10-Lab Live Demo Studio."
        );
        var cta = el("a", "btn btn-sm", "Launch " + matchedLab.short + " →");
        cta.setAttribute("href", safeUrl("demo.html#" + matchedLab.id, false));
        legacyBanner.appendChild(msg);
        legacyBanner.appendChild(cta);
      }

      if (rawHash.indexOf("project-") === 0) {
        var projId = rawHash.slice(8);
        var proj = DATA.projects.find(function (p) {
          return p.id === projId;
        });
        if (proj) {
          openProjectModal(proj, document.body);
        }
      }
    }

    function renderTabs() {
      clearNode(tabsContainer);
      (DATA.projectCategories || []).forEach(function (cat) {
        var btn = el("button", "tab" + (cat.id === activeCategory ? " active" : ""), cat.label);
        btn.type = "button";
        btn.setAttribute("aria-pressed", cat.id === activeCategory ? "true" : "false");
        btn.addEventListener("click", function () {
          activeCategory = cat.id;
          renderTabs();
          renderProjects();
        });
        tabsContainer.appendChild(btn);
      });
    }

    function renderProjects() {
      clearNode(grid);
      var q = searchQuery.trim().toLowerCase();
      var filtered = DATA.projects.filter(function (p) {
        var catMatch =
          activeCategory === "all"
            ? !featuredOnlyAll || q.length > 0 || Boolean(p.featured)
            : p.categories && p.categories.indexOf(activeCategory) !== -1;
        if (!catMatch) return false;
        if (!q) return true;
        var haystack = [
          p.title,
          p.badge,
          p.verifiedBadge || "",
          p.summary,
          (p.stack || []).join(" ")
        ]
          .join(" ")
          .toLowerCase();
        return haystack.indexOf(q) !== -1;
      });

      if (countEl) {
        countEl.textContent = "Showing " + filtered.length + " of " + DATA.projects.length + " systems";
      }

      if (emptyEl) {
        if (filtered.length === 0) {
          emptyEl.classList.remove("is-hidden");
        } else {
          emptyEl.classList.add("is-hidden");
        }
      }

      filtered.forEach(function (proj, idx) {
        var card = el("article", "card project-card card-stagger");
        card.style.animationDelay = Math.min(idx * 45, 360) + "ms";
        card.setAttribute("tabindex", "0");
        card.setAttribute("role", "button");
        card.setAttribute("aria-label", "Inspect architecture and case study for " + proj.title);

        var top = el("div", "card-top");
        top.appendChild(el("span", "badge", proj.badge));
        if (proj.verifiedBadge) {
          top.appendChild(el("span", "badge badge-violet", proj.verifiedBadge));
        } else if (proj.playground) {
          top.appendChild(el("span", "badge badge-emerald", "Live Demo"));
        }
        card.appendChild(top);

        card.appendChild(el("h3", "", proj.title));
        card.appendChild(el("p", "", proj.summary));

        if (proj.metrics && proj.metrics.length > 0) {
          var summaryMetrics = proj.metrics
            .map(function (m) {
              return m.label + ": " + m.value;
            })
            .join(" · ");
          card.appendChild(el("div", "metric-line", summaryMetrics));
        }

        var chips = el("div", "chip-row");
        (proj.stack || []).slice(0, 4).forEach(function (item) {
          chips.appendChild(el("span", "chip", item));
        });
        card.appendChild(chips);

        var actions = el("div", "card-actions");
        var caseBtn = el("button", "btn btn-sm", "Architecture");
        caseBtn.type = "button";
        caseBtn.addEventListener("click", function (e) {
          e.stopPropagation();
          openProjectModal(proj, caseBtn);
        });
        actions.appendChild(caseBtn);

        if (proj.playground) {
          var labAnchor = el("a", "btn btn-sm ghost", "Live Demo →");
          labAnchor.setAttribute("href", safeUrl(proj.playground, false));
          labAnchor.addEventListener("click", function (e) {
            e.stopPropagation();
          });
          actions.appendChild(labAnchor);
        }

        if (proj.github) {
          var ghAnchor = el("a", "nav-link", "GitHub →");
          ghAnchor.setAttribute("href", safeUrl(proj.github, false));
          ghAnchor.setAttribute("target", "_blank");
          ghAnchor.setAttribute("rel", "noopener noreferrer");
          ghAnchor.addEventListener("click", function (e) {
            e.stopPropagation();
          });
          actions.appendChild(ghAnchor);
        } else {
          actions.appendChild(el("span", "code-note", "Case Study / Code on Request"));
        }

        card.appendChild(actions);

        card.addEventListener("click", function () {
          openProjectModal(proj, card);
        });
        card.addEventListener("keydown", function (e) {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            openProjectModal(proj, card);
          }
        });

        bindCardEffects(card);
        grid.appendChild(card);
      });
    }

    if (searchInput) {
      searchInput.addEventListener("input", function () {
        searchQuery = searchInput.value;
        renderProjects();
      });
    }

    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        activeCategory = "all";
        searchQuery = "";
        if (searchInput) searchInput.value = "";
        renderTabs();
        renderProjects();
      });
    }

    renderTabs();
    renderProjects();
    var staticCatalog = document.getElementById("staticCatalog");
    if (staticCatalog && grid.children.length > 0) staticCatalog.hidden = true;
    handleCatalogHash();
    window.addEventListener("hashchange", handleCatalogHash);
  }

  /* Expanded Skills Matrix */
  function initSkillsSection() {
    var tabsEl = document.getElementById("skillTabs");
    var gridEl = document.getElementById("skillsGrid");
    if (!tabsEl || !gridEl || !DATA.skillGroups) return;

    var activeSkillCat = "all";

    function renderSkillTabs() {
      clearNode(tabsEl);
      (DATA.skillCategories || []).forEach(function (cat) {
        var btn = el("button", "tab" + (cat.id === activeSkillCat ? " active" : ""), cat.label);
        btn.type = "button";
        btn.setAttribute("aria-pressed", cat.id === activeSkillCat ? "true" : "false");
        btn.addEventListener("click", function () {
          activeSkillCat = cat.id;
          renderSkillTabs();
          renderSkills();
        });
        tabsEl.appendChild(btn);
      });
    }

    function renderSkills() {
      clearNode(gridEl);
      var groups = DATA.skillGroups.filter(function (g) {
        return activeSkillCat === "all" || g.category === activeSkillCat;
      });

      groups.forEach(function (group) {
        var card = el("div", "card");
        card.appendChild(el("h3", "", group.title));
        card.appendChild(el("p", "", group.subtitle));

        (group.bars || []).forEach(function (b) {
          var row = el("div", "skill-bar-row");
          var head = el("div", "skill-bar-head");
          head.appendChild(el("strong", "", b.name));
          head.appendChild(el("span", "", b.pct + "%"));
          row.appendChild(head);

          var track = el("div", "bar");
          var fill = el("i", "bar-fill");
          fill.dataset.w = String(b.pct);
          fill.style.setProperty("--bar-w", b.pct + "%");
          track.appendChild(fill);
          row.appendChild(track);
          card.appendChild(row);
        });

        var chipRow = el("div", "chip-row");
        (group.chips || []).forEach(function (chip) {
          chipRow.appendChild(el("span", "chip", chip));
        });
        card.appendChild(chipRow);
        bindCardEffects(card);
        gridEl.appendChild(card);
      });
    }

    renderSkillTabs();
    renderSkills();
  }

  /* Certificates Grid & Lightbox */
  function openCertificateLightbox(cert, triggerEl) {
    var backdrop = document.getElementById("lightbox");
    var img = document.getElementById("lightImg");
    var titleEl = document.getElementById("lightTitle");
    var issuerEl = document.getElementById("lightIssuer");
    if (!backdrop || !img || !cert) return;

    img.dataset.fallbackApplied = "";
    img.src = safeUrl(cert.file, false);
    img.alt = cert.title;
    attachImageFallback(img, buildCertificateFallbackSvg(cert.title, cert.issuer, cert.code));

    if (titleEl) titleEl.textContent = cert.title;
    if (issuerEl) issuerEl.textContent = cert.issuer;
    openDialog(backdrop, triggerEl);
  }

  function initCertificatesSection() {
    var grid = document.getElementById("certGrid");
    if (!grid || !DATA.certificates) return;

    clearNode(grid);
    DATA.certificates.forEach(function (cert) {
      var fig = el("figure", "cert-card");
      var btn = el("button", "cert-trigger");
      btn.type = "button";
      btn.setAttribute("aria-label", "Inspect certificate: " + cert.title);

      var img = document.createElement("img");
      img.src = safeUrl(cert.file, false);
      img.alt = cert.title;
      img.loading = "lazy";
      attachImageFallback(img, buildCertificateFallbackSvg(cert.title, cert.issuer, cert.code));
      btn.appendChild(img);

      var cap = document.createElement("figcaption");
      cap.appendChild(el("b", "", cert.title));
      cap.appendChild(el("span", "", cert.issuer));
      btn.appendChild(cap);

      btn.addEventListener("click", function () {
        openCertificateLightbox(cert, btn);
      });

      fig.appendChild(btn);
      grid.appendChild(fig);
    });
  }

  /* Contact Form */
  function initContactSection() {
    var copyBtn = document.getElementById("copyEmailBtn");
    var mailBtn = document.getElementById("sendMailBtn");
    var waBtn = document.getElementById("sendWaBtn");
    var statusEl = document.getElementById("contactStatus");

    if (copyBtn) {
      copyBtn.addEventListener("click", copyEmailToClipboard);
    }

    function setContactStatus(kind, message) {
      if (!statusEl) return;
      statusEl.className = "status-banner " + kind;
      statusEl.textContent = message;
    }

    function validateContactInputs() {
      var nameEl = document.getElementById("cname");
      var emailEl = document.getElementById("cemail");
      var subjectEl = document.getElementById("csubject");
      var msgEl = document.getElementById("cmsg");

      var name = nameEl ? nameEl.value.trim() : "";
      var email = emailEl ? emailEl.value.trim() : "";
      var subject = subjectEl ? subjectEl.value.trim() : "";
      var msg = msgEl ? msgEl.value.trim() : "";

      if (name.length < 2) {
        setContactStatus("is-error", "Please enter your name (at least 2 characters).");
        if (nameEl) nameEl.focus();
        return null;
      }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
        setContactStatus("is-error", "Please enter a valid email address so I can reply.");
        if (emailEl) emailEl.focus();
        return null;
      }
      if (msg.length < 5) {
        setContactStatus("is-error", "Please enter a short message (at least 5 characters).");
        if (msgEl) msgEl.focus();
        return null;
      }

      return {
        name: name,
        email: email,
        subject: subject || "Portfolio enquiry",
        message: msg
      };
    }

    if (mailBtn) {
      mailBtn.addEventListener("click", function () {
        var payload = validateContactInputs();
        if (!payload) return;
        var body =
          payload.subject +
          "\n\n" +
          payload.message +
          "\n\nFrom: " +
          payload.name +
          " (" +
          payload.email +
          ")";
        var target =
          "mailto:" +
          encodeURIComponent(DATA.email || "rockingkanthi12345@gmail.com") +
          "?subject=" +
          encodeURIComponent(payload.subject) +
          "&body=" +
          encodeURIComponent(body);
        setContactStatus("is-success", "Opening your email client with the validated message.");
        window.location.href = safeUrl(target, false);
      });
    }

    if (waBtn) {
      waBtn.addEventListener("click", function () {
        var payload = validateContactInputs();
        if (!payload) return;
        var body =
          payload.subject +
          "\n\n" +
          payload.message +
          "\n\n" +
          payload.name +
          " (" +
          payload.email +
          ")";
        var waUrl =
          "https://wa.me/" +
          encodeURIComponent(DATA.whatsappNumber || "919347902449") +
          "?text=" +
          encodeURIComponent(body);
        setContactStatus("is-success", "Opening WhatsApp chat in a new tab.");
        window.open(safeUrl(waUrl, false), "_blank", "noopener,noreferrer");
      });
    }
  }

  /* Command Palette (Ctrl+K / Cmd+K) */
  function initCommandPalette() {
    var backdrop = document.getElementById("cmdPalette");
    var input = document.getElementById("cmdInput");
    var list = document.getElementById("cmdList");
    var empty = document.getElementById("cmdEmpty");
    var openBtn = document.getElementById("cmdTrigger");
    if (!backdrop || !input || !list) return;

    var isDemoPage = Boolean(document.getElementById("labsWorkspace"));
    var isCatalogPage = Boolean(document.getElementById("catalogWorkspace"));
    var isHomePage = !isDemoPage && !isCatalogPage;
    var hasProjectModal = Boolean(document.getElementById("projectModal"));
    var hasCertLightbox = Boolean(document.getElementById("lightbox"));
    var items = [];

    var sectionItems = [
      { label: "Home & Overview", meta: "Section", keywords: "hero bio intro", run: function () { navigateTarget("index.html#home", "#home"); } },
      { label: "About & Engineering Thesis", meta: "Section", keywords: "about vit-ap", run: function () { navigateTarget("index.html#about", "#about"); } },
      { label: "Flagship Projects & Architecture", meta: "Section", keywords: "work portfolio projects", run: function () { navigateTarget("index.html#work", "#work"); } },
      { label: "Verified Benchmarks & Metrics", meta: "Section", keywords: "benchmarks metrics honeywell recall", run: function () { navigateTarget("index.html#benchmarks", "#benchmarks"); } },
      { label: "Expanded Skills & Tools Matrix", meta: "Section", keywords: "skills python pytorch react", run: function () { navigateTarget("index.html#skills", "#skills"); } },
      { label: "Verified Certificates (9)", meta: "Section", keywords: "certificates credentials", run: function () { navigateTarget("index.html#certificates", "#certificates"); } },
      { label: "Education Timeline", meta: "Section", keywords: "education vitap cgpa", run: function () { navigateTarget("index.html#education", "#education"); } },
      { label: "Contact & Availability", meta: "Section", keywords: "contact email whatsapp noc", run: function () { navigateTarget("index.html#contact", "#contact"); } },
      { label: "Engineering Systems Catalog (24+)", meta: "Page", keywords: "catalog projects explorer", run: function () { closeActiveDialog(true); window.location.href = safeUrl("projects.html", false); } },
      { label: "Interactive Live Workbench (10 Labs)", meta: "Page", keywords: "demo labs workbench playgrounds", run: function () { closeActiveDialog(true); window.location.href = safeUrl("demo.html", false); } }
    ];

    function navigateTarget(crossHref, sameHash) {
      closeActiveDialog(true);
      if (isHomePage && sameHash) {
        var target = document.querySelector(sameHash);
        if (target) {
          target.scrollIntoView({ behavior: reducedMotion() ? "auto" : "smooth" });
          return;
        }
      }
      window.location.href = safeUrl(crossHref, false);
    }

    items = items.concat(sectionItems);

    (DATA.playgrounds || []).forEach(function (lab) {
      items.push({
        label: "Live Lab: " + lab.short,
        meta: "Demo Workbench",
        keywords: lab.label + " " + lab.description + " playground lab demo",
        run: function () {
          closeActiveDialog(true);
          if (isDemoPage && typeof window.activatePlaygroundTab === "function") {
            window.activatePlaygroundTab(lab.id);
          } else {
            window.location.href = safeUrl("demo.html#" + lab.id, false);
          }
        }
      });
    });

    (DATA.projects || []).forEach(function (proj) {
      items.push({
        label: proj.title,
        meta: "Project · " + proj.badge,
        keywords: (proj.stack || []).join(" ") + " " + proj.summary + " " + (proj.verifiedBadge || ""),
        run: function () {
          closeActiveDialog(true);
          if (hasProjectModal) {
            openProjectModal(proj, openBtn);
          } else {
            window.location.href = safeUrl("projects.html#project-" + proj.id, false);
          }
        }
      });
    });

    (DATA.certificates || []).forEach(function (cert) {
      items.push({
        label: cert.title,
        meta: "Certificate",
        keywords: cert.issuer + " " + cert.code,
        run: function () {
          closeActiveDialog(true);
          if (hasCertLightbox) {
            openCertificateLightbox(cert, openBtn);
          } else {
            window.location.href = safeUrl("index.html#certificates", false);
          }
        }
      });
    });

    items.push(
      {
        label: "Copy Email (" + (DATA.email || "rockingkanthi12345@gmail.com") + ")",
        meta: "Quick Action",
        keywords: "copy email mail contact",
        run: function () {
          closeActiveDialog(false);
          copyEmailToClipboard();
        }
      },
      {
        label: "Open Resume PDF",
        meta: "Quick Action",
        keywords: "resume cv pdf download",
        run: function () {
          closeActiveDialog(true);
          window.open(safeUrl("resume.pdf", false), "_blank", "noopener,noreferrer");
        }
      },
      {
        label: "Open GitHub Profile",
        meta: "Quick Action",
        keywords: "github code repos",
        run: function () {
          closeActiveDialog(true);
          window.open(safeUrl(DATA.githubProfile, false), "_blank", "noopener,noreferrer");
        }
      },
      {
        label: "Open LinkedIn Profile",
        meta: "Quick Action",
        keywords: "linkedin profile",
        run: function () {
          closeActiveDialog(true);
          window.open(safeUrl(DATA.linkedin, false), "_blank", "noopener,noreferrer");
        }
      }
    );

    var filtered = items.slice();
    var activeIndex = 0;

    function renderList() {
      clearNode(list);
      if (empty) {
        if (filtered.length === 0) {
          empty.classList.remove("is-hidden");
        } else {
          empty.classList.add("is-hidden");
        }
      }

      filtered.slice(0, 14).forEach(function (item, idx) {
        var li = document.createElement("li");
        var btn = el("button", "cmd-item-btn" + (idx === activeIndex ? " is-active" : ""));
        btn.type = "button";
        btn.appendChild(el("span", "", item.label));
        btn.appendChild(el("span", "cmd-item-meta", item.meta));
        btn.addEventListener("click", function () {
          item.run();
        });
        li.appendChild(btn);
        list.appendChild(li);
      });
    }

    function applyFilter() {
      var q = input.value.trim().toLowerCase();
      filtered = items.filter(function (item) {
        if (!q) return true;
        return (
          item.label.toLowerCase().indexOf(q) !== -1 ||
          item.meta.toLowerCase().indexOf(q) !== -1 ||
          item.keywords.toLowerCase().indexOf(q) !== -1
        );
      });
      activeIndex = 0;
      renderList();
    }

    function openPalette(trigger) {
      input.value = "";
      applyFilter();
      openDialog(backdrop, trigger);
    }

    if (openBtn) {
      openBtn.addEventListener("click", function () {
        openPalette(openBtn);
      });
    }

    document.addEventListener("keydown", function (e) {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        if (activeDialog === backdrop) {
          closeActiveDialog(false);
        } else {
          openPalette(document.activeElement);
        }
      }
    });

    input.addEventListener("input", applyFilter);
    input.addEventListener("keydown", function (e) {
      var visibleCount = Math.min(filtered.length, 14);
      if (e.key === "ArrowDown" && visibleCount > 0) {
        e.preventDefault();
        activeIndex = (activeIndex + 1) % visibleCount;
        renderList();
      } else if (e.key === "ArrowUp" && visibleCount > 0) {
        e.preventDefault();
        activeIndex = (activeIndex - 1 + visibleCount) % visibleCount;
        renderList();
      } else if (e.key === "Enter" && visibleCount > 0) {
        e.preventDefault();
        filtered[activeIndex].run();
      }
    });
  }

  /* Mobile Drawer & Back-to-top */
  function initNavigationHelpers() {
    var menuBtn = document.getElementById("menuBtn");
    var drawer = document.getElementById("mobileDrawer");
    if (menuBtn && drawer) {
      menuBtn.addEventListener("click", function () {
        menuBtn.setAttribute("aria-expanded", "true");
        openDialog(drawer, menuBtn);
      });
      drawer.querySelectorAll("a").forEach(function (link) {
        link.addEventListener("click", function () {
          closeActiveDialog(true);
        });
      });
    }

    var topBtn = document.getElementById("topBtn");
    if (topBtn) {
      topBtn.addEventListener("click", function () {
        window.scrollTo({ top: 0, behavior: reducedMotion() ? "auto" : "smooth" });
      });
    }
  }

  function initThemeToggle() {
    var root = document.documentElement;
    var btn = document.getElementById("themeToggle");
    var metaTheme = document.querySelector('meta[name="theme-color"]');
    var order = ["dark", "midnight", "light"];
    var labels = { dark: "Theme: Dark", midnight: "Theme: Cyber", light: "Theme: Light" };
    var metaColors = { dark: "#60a5fa", midnight: "#34d399", light: "#2563eb" };

    function applyTheme(theme) {
      var resolved = order.indexOf(theme) !== -1 ? theme : "dark";
      root.dataset.theme = resolved;
      try {
        localStorage.setItem("kk_theme", resolved);
      } catch (_err) {}
      if (btn) {
        btn.textContent = labels[resolved];
        btn.setAttribute("aria-pressed", resolved !== "dark" ? "true" : "false");
        btn.setAttribute("aria-label", "Cycle color theme (current: " + resolved + ")");
      }
      if (metaTheme) {
        metaTheme.setAttribute("content", metaColors[resolved]);
      }
    }

    var saved = "";
    try {
      saved = localStorage.getItem("kk_theme") || "";
    } catch (_err) {}
    if (!saved && window.matchMedia && window.matchMedia("(prefers-color-scheme: light)").matches) {
      saved = "light";
    }
    applyTheme(saved || "dark");

    if (btn) {
      btn.addEventListener("click", function () {
        var cur = root.dataset.theme || "dark";
        var next = order[(order.indexOf(cur) + 1) % order.length];
        applyTheme(next);
      });
    }
  }

  function initBackendStatus() {
    var statusEl = document.querySelector("[data-backend-status]");
    if (!statusEl || !window.fetch) return;
    var ctrl = "AbortController" in window ? new window.AbortController() : null;
    var timer = ctrl ? window.setTimeout(function () { ctrl.abort(); }, 8000) : null;
    window.fetch("https://kanthi-kiran-api.onrender.com/health", ctrl ? { signal: ctrl.signal } : {})
      .then(function (r) {
        return r.ok ? r.json() : Promise.reject(new Error(String(r.status)));
      })
      .then(function (d) {
        if (d && d.status === "ok") {
          statusEl.textContent = "Live API online";
          statusEl.classList.remove("is-hidden");
        }
      })
      .catch(function () {
        /* Fail silently during cold start so static site remains complete */
      })
      .finally(function () {
        if (timer) window.clearTimeout(timer);
      });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initThemeToggle();
    initBackendStatus();
    var heroImg = document.getElementById("heroPortrait");
    if (heroImg) {
      attachImageFallback(heroImg, buildPortraitFallbackSvg());
    }

    document.querySelectorAll(".card").forEach(bindCardEffects);

    initNeuralCanvas();
    initPointerAndScrollEffects();
    initRoleCycler();
    initDialogClosers();
    initProjectsSection();
    initSkillsSection();
    initCertificatesSection();
    initRevealAndCounters();
    initContactSection();
    initCommandPalette();
    initNavigationHelpers();
  });
})();
