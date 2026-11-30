// @ts-check
import { Spring, SpringGroup, HERO_SPRING } from "./spring.js";
import { placeholderSVG } from "./placeholders.js";

/**
 * HeroNMonogram — three architectural frames that assemble into a solid white "N".
 *
 *   State 1  Separated pillars: three 110×360 frames, 36px apart, line-art visible.
 *   State 2  Assembled "N" (hover the monogram / tap on touch / Enter or Space):
 *            left + right slide inward (still vertical), the centre frame rotates to −24°
 *            and stretches to scaleY 1.08, all three illustrations mask to solid #FFF,
 *            and "ARRATIVES × Niya" eases in beside the N's bottom-right foot (under the N on
 *            phones). The N never moves sideways: it assembles in place, centred on the page.
 *   State 3  Peek (while assembled): hovering / focusing one stroke reveals only that
 *            building, and its name, place and coordinates appear directly beneath it.
 *
 * Motion: spring { stiffness 210, damping 26, mass 1 } for geometry and wordmark;
 * illustrations mask/unmask with a 0.25s ease.
 */

/** @typedef {{ id: string, name: string, src: string, label: string, place: string, coords: string, kind: "gate" | "library" | "tower" }} FrameSpec */

/** @type {FrameSpec[]} */
export const DEFAULT_FRAMES = [
  { id: "01", name: "India Gate, New Delhi", src: "public/images/india-gate.png", kind: "gate",
    label: "India Gate", place: "Delhi, India", coords: "28.61° N, 77.23° E" },
  { id: "02", name: "PK Kelkar Library, IIT Kanpur", src: "public/images/pk-kelkar.png", kind: "library",
    label: "PK Kelkar Library", place: "IIT Kanpur, India", coords: "26.51° N, 80.23° E" },
  { id: "03", name: "Mathildenhöhe Wedding Tower (Five-Finger Tower), Darmstadt", src: "public/images/five-finger.png", kind: "tower",
    label: "Mathildenhöhe", place: "Darmstadt, Germany", coords: "49.88° N, 8.67° E" },
];

const DIAGONAL_DEG = -24;
const DIAGONAL_SCALE_Y = 1.08;
const GAP_RATIO = 36 / 360;          // 36px gap at the 360px desktop height
const WORDMARK_GAP_RATIO = 24 / 360; // space between the N's right foot and "ARRATIVES"
/** Same breakpoint as hero.css: at or below it the wordmark sits under the N instead of beside it. */
const NARROW = matchMedia("(max-width: 720px)");
/** Phone loop: buildings apart → the N forms and fades to white → hold → apart again, on repeat. */
const LOOP_APART_MS = 1800;              // the three buildings standing apart
const LOOP_FORMED_MS = 3400;             // the N forming, fading to white, then holding
/**
 * Phones and other no-hover devices: no hover means no reveal, so the N forms on its own in a
 * loop (buildings apart → N → solid white N → apart again), with no interaction.
 * On phones (≤720px) the finished N is shown at 30% opacity (hero.css).
 */
const STATIC = matchMedia("(max-width: 720px), (hover: none)");

export class HeroNMonogram {
  /**
   * @param {HTMLElement} root  empty container element to render into
   * @param {{ frames?: FrameSpec[] }} [options]
   */
  constructor(root, options = {}) {
    this.root = root;
    this.frames = options.frames ?? DEFAULT_FRAMES;
    this.assembled = false;
    /** @type {number | null} */
    this.peek = null;
    this.lastPointer = "mouse";
    /** @type {{ x: number, y: number, type: string } | null} */
    this.pointer = null;
    this.keyboardPeek = false;
    this.reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");

    this.build();

    this.springs = {
      left: new Spring(0, HERO_SPRING),
      right: new Spring(0, HERO_SPRING),
      rotate: new Spring(0, HERO_SPRING),
      scaleY: new Spring(1, HERO_SPRING),
      words: new Spring(0, HERO_SPRING),   // 0 → hidden, 1 → shown
    };
    this.group = new SpringGroup(this.springs, () => this.render());

    this.static = false;
    this.applyMode();
    STATIC.addEventListener("change", () => this.applyMode());

    this.layout(true);
    new ResizeObserver(() => this.layout(true)).observe(this.stage);
    // the wordmark is measured to fit the window, so re-measure when the web font arrives and on resize
    document.fonts?.ready.then(() => this.layout(true));
    addEventListener("resize", () => this.layout(true));
    this.bindEvents();
  }

  // ---------------------------------------------------------------- DOM
  build() {
    const root = this.root;
    root.classList.add("hnm");
    root.tabIndex = 0;
    root.setAttribute("role", "button");
    root.setAttribute("aria-pressed", "false");
    root.setAttribute("aria-label", "Narratives by Niya monogram — three buildings that assemble into the letter N. Press to assemble.");

    const frame = (/** @type {FrameSpec} */ f, /** @type {number} */ i) => `
      <figure class="hnm__frame hnm__frame--${["left", "center", "right"][i]}" data-index="${i}" aria-label="Plate ${f.id}: ${f.name}">
        <img class="hnm__art" src="${f.src}" alt="${f.name}, architectural line drawing" decoding="async" draggable="false">
      </figure>`;

    root.innerHTML = `
      <div class="hnm__stage">
        <div class="hnm__letter">
          ${frame(this.frames[0], 0)}
          <div class="hnm__diagonal">${frame(this.frames[1], 1)}</div>
          ${frame(this.frames[2], 2)}
        </div>
        <p class="hnm__wordmark" aria-hidden="true">
          <span class="hnm__arratives">Arratives</span><span class="hnm__by"><span class="hnm__cross">×</span><span class="hnm__niya">Niya</span></span>
        </p>
        <p class="hnm__plate" aria-live="polite"></p>
      </div>`;

    this.stage = /** @type {HTMLElement} */ (root.querySelector(".hnm__stage"));
    this.frameEls = /** @type {HTMLElement[]} */ ([...root.querySelectorAll(".hnm__frame")]);
    this.wordmark = /** @type {HTMLElement} */ (root.querySelector(".hnm__wordmark"));
    this.plate = /** @type {HTMLElement} */ (root.querySelector(".hnm__plate"));

    // clean architectural placeholder if an illustration hasn't been dropped into /public/images yet
    this.frameEls.forEach((el, i) => {
      const img = /** @type {HTMLImageElement} */ (el.querySelector("img"));
      const swap = () => { img.replaceWith(placeholderSVG(this.frames[i].kind, this.frames[i].name)); };
      img.addEventListener("error", swap, { once: true });
      if (img.complete && img.naturalWidth === 0 && img.src) swap();
    });
  }

  // ------------------------------------------------------------ geometry
  /**
   * Horizontal offsets of the side pillars (from the stage centre).
   * Assembled: the pillars stop exactly where the tilted centre stroke meets them —
   * the stroke's outer edge, where it crosses the pillars' top/bottom, lines up with
   * the pillars' outer edges, so the N reads as one solid letterform.
   */
  geometry() {
    const w = this.frameEls[0].offsetWidth;
    const h = this.frameEls[0].offsetHeight;
    const theta = Math.abs(DIAGONAL_DEG) * Math.PI / 180;
    const separated = w + h * GAP_RATIO;
    const assembled = (h / 2) * Math.tan(theta) + (w / 2) / Math.cos(theta) - w / 2;
    return { w, h, separated, assembled };
  }

  /** @param {boolean} [instant] */
  layout(instant = false) {
    const g = this.geometry();
    this.g = g;
    const side = this.assembled ? g.assembled : g.separated;
    this.springs.left.set(-side);
    this.springs.right.set(side);
    this.springs.rotate.set(this.assembled ? DIAGONAL_DEG : 0);
    this.springs.scaleY.set(this.assembled ? DIAGONAL_SCALE_Y : 1);
    this.springs.words.set(this.assembled ? 1 : 0);

    this.fitWordmark(g);

    if (instant || this.reducedMotion.matches) this.group.settle();
    else this.group.start();
  }

  /**
   * "ARRATIVES × Niya" at 15% of the N's height.
   *   Desktop: beside the N's bottom-right foot, caps on the N's bottom edge; shrunk only as much
   *            as needed to stop at the right page margin. The N itself stays centred, so the hover
   *            area is widened symmetrically to reach over the wordmark.
   *   Phones:  centred under the N, shrunk only to stay between the margins.
   * @param {{ w: number, h: number, assembled: number }} g
   */
  fitWordmark(g) {
    const root = this.root;
    const ideal = g.h * 0.15;
    root.style.setProperty("--hnm-word-size", `${ideal}px`);
    const vw = document.documentElement.clientWidth;
    const margin = Math.max(20, vw * 0.0557);                          // golden page margin (vw / φ⁶)
    const halfN = g.assembled + g.w / 2;
    const gap = g.h * WORDMARK_GAP_RATIO;
    this.wordUnder = NARROW.matches;
    root.style.setProperty("--hnm-foot-x", `${halfN + gap}px`);
    root.style.setProperty("--hnm-half-n", `${halfN}px`);
    const room = this.wordUnder ? vw - 2 * margin : vw / 2 - halfN - gap - margin;
    let wordW = this.wordmark.scrollWidth;
    if (wordW > room && room > 0) {
      root.style.setProperty("--hnm-word-size", `${ideal * room / wordW}px`);
      wordW = this.wordmark.scrollWidth;
    }
    const reach = this.wordUnder ? Math.max(this.stage.offsetWidth, wordW) : 2 * (halfN + gap + wordW);
    root.style.setProperty("--hnm-comp-w", `${Math.ceil(Math.max(this.stage.offsetWidth, reach))}px`);
    // real rendered height (browsers without `text-box` trimming draw a taller line box)
    root.style.setProperty("--hnm-word-h", `${this.wordmark.offsetHeight}px`);
  }

  render() {
    const s = this.springs;
    const [left, center, right] = this.frameEls;
    left.style.transform = `translate3d(calc(-50% + ${s.left.value}px), -50%, 0)`;
    right.style.transform = `translate3d(calc(-50% + ${s.right.value}px), -50%, 0)`;
    center.style.transform = `translate3d(-50%, -50%, 0) rotate(${s.rotate.value}deg) scaleY(${s.scaleY.value})`;
    const t = Math.max(0, Math.min(1, s.words.value));
    this.wordmark.style.opacity = String(t);
    // beside the foot it slides in from the N; under the N (phones) it rises into place
    this.wordmark.style.transform = this.wordUnder
      ? `translate3d(0, ${(1 - t) * 12}px, 0)`
      : `translate3d(${(1 - t) * -18}px, 0, 0)`;
    // the label rides under whichever stroke is peeked, following it while it moves
    this.placePlate();
    // strokes move under a still cursor while assembling — keep the peek honest every frame
    this.syncPeekToPointer();
  }

  /** Horizontal centre of the peeked stroke (stage coordinates, from the stage centre). */
  placePlate() {
    if (this.peek === null) return;
    const s = this.springs;
    const x = [s.left.value, 0, s.right.value][this.peek];
    this.plate.style.setProperty("--hnm-plate-x", `${x}px`);
  }

  /**
   * State 3 follows whatever stroke is actually under the mouse right now
   * (hit-testing respects the pillars sitting in front of the diagonal).
   */
  syncPeekToPointer() {
    const p = this.pointer;
    if (!p || p.type === "touch" || this.keyboardPeek) return;
    if (!this.assembled) return;
    const hit = document.elementFromPoint(p.x, p.y);
    const frameEl = /** @type {HTMLElement | null} */ (hit && hit.closest(".hnm__frame"));
    const index = frameEl && this.root.contains(frameEl) ? Number(frameEl.dataset.index) : null;
    this.setPeek(index);
  }

  // -------------------------------------------------------------- states
  /** Static showcase (phones / no hover) vs. interactive (desktop with a mouse). */
  applyMode() {
    this.static = STATIC.matches;
    const root = this.root;
    root.classList.toggle("hnm--static", this.static);
    if (this.static) {
      this.setPeek(null);
      root.tabIndex = -1;
      root.setAttribute("role", "img");
      root.removeAttribute("aria-pressed");
      root.setAttribute("aria-label", "Narratives by Niya: the letter N built from three buildings — India Gate, PK Kelkar Library and the Mathildenhöhe tower");
      this.frameEls.forEach(el => { el.tabIndex = -1; });
      this.assembled = false;            // force a fresh assemble below
      this.startLoop();
    } else {
      this.stopLoop();
      root.tabIndex = 0;
      root.setAttribute("role", "button");
      root.setAttribute("aria-label", "Narratives by Niya monogram — three buildings that assemble into the letter N. Press to assemble.");
      this.setAssembled(false);
      root.setAttribute("aria-pressed", "false");
      this.group.settle();
    }
  }

  /**
   * Phones: the N forms and comes apart on repeat. Reduced motion shows the finished N, still.
   * The loop waits while the tab is hidden so it never runs unseen.
   */
  startLoop() {
    this.stopLoop();
    if (this.reducedMotion.matches) {
      this.setAssembled(true);
      this.group.settle();
      return;
    }
    this.root.classList.remove("is-assembled");
    this.layout(true);                   // start with the three buildings apart
    const step = () => {
      if (!this.static) return;
      if (document.hidden) { this.loopTimer = setTimeout(step, 500); return; }
      const next = !this.assembled;
      this.setAssembled(next);
      this.loopTimer = setTimeout(step, next ? LOOP_FORMED_MS : LOOP_APART_MS);
    };
    this.loopTimer = setTimeout(step, LOOP_APART_MS);
  }

  stopLoop() {
    clearTimeout(this.loopTimer);
  }

  /** @param {boolean} on */
  setAssembled(on) {
    if (this.assembled === on) return;
    this.assembled = on;
    this.root.classList.toggle("is-assembled", on);
    if (!this.static) {
      this.root.setAttribute("aria-pressed", String(on));
      this.frameEls.forEach(el => { el.tabIndex = on ? 0 : -1; });
    }
    if (!on) this.setPeek(null);
    this.layout();
  }

  /** @param {number | null} index */
  setPeek(index) {
    if (index !== null && (!this.assembled || this.static)) index = null;
    if (this.peek === index) return;
    this.peek = index;
    this.frameEls.forEach((el, i) => el.classList.toggle("is-peek", i === index));
    this.root.classList.toggle("is-peeking", index !== null);
    if (index !== null) {
      const f = this.frames[index];
      this.plate.innerHTML = "";
      for (const [cls, text] of [["name", f.label], ["place", f.place], ["coords", f.coords]]) {
        const line = document.createElement("span");
        line.className = `hnm__plate-${cls}`;
        line.textContent = text;
        this.plate.append(line);
      }
      this.placePlate();
    }
  }

  // -------------------------------------------------------------- events
  bindEvents() {
    const root = this.root;
    const isTouch = () => this.lastPointer === "touch";

    root.addEventListener("pointerdown", e => { this.lastPointer = e.pointerType; });
    // the static showcase (phones / no hover) ignores all of the interactions below

    // State 2 on hover (mouse / pen) — starts on the frames themselves; the wider root keeps it
    this.stage.addEventListener("pointerenter", e => {
      if (this.static) return;
      this.lastPointer = e.pointerType;
      this.pointer = { x: e.clientX, y: e.clientY, type: e.pointerType };
      if (!isTouch()) this.setAssembled(true);
    });
    root.addEventListener("pointerleave", e => {
      if (this.static || e.pointerType === "touch") return;
      this.pointer = null;
      this.setAssembled(false);
    });

    // State 3 peek — one stroke at a time, always the stroke under the mouse
    root.addEventListener("pointermove", e => {
      if (this.static) return;
      this.pointer = { x: e.clientX, y: e.clientY, type: e.pointerType };
      this.keyboardPeek = false;
      this.syncPeekToPointer();
    });
    this.frameEls.forEach((el, i) => {
      el.addEventListener("focus", () => { if (el.matches(":focus-visible")) { this.keyboardPeek = true; this.setPeek(i); } });
      el.addEventListener("blur", () => { if (this.keyboardPeek && this.peek === i) this.setPeek(null); });
    });

    // Touch: first tap assembles; tapping a stroke toggles its peek; tapping elsewhere separates
    root.addEventListener("click", e => {
      if (this.static || !isTouch()) return;
      const target = /** @type {HTMLElement} */ (e.target);
      const frameEl = /** @type {HTMLElement | null} */ (target.closest(".hnm__frame"));
      if (!this.assembled) { this.setAssembled(true); return; }
      if (frameEl) {
        const i = Number(frameEl.dataset.index);
        this.setPeek(this.peek === i ? null : i);
      } else {
        this.setAssembled(false);
      }
    });

    // Keyboard: Enter / Space toggles the N; Tab moves across strokes to peek; Esc separates
    root.addEventListener("keydown", e => {
      if (this.static) return;
      if ((e.key === "Enter" || e.key === " ") && e.target === root) {
        e.preventDefault();
        this.setAssembled(!this.assembled);
      } else if (e.key === "Escape" && this.assembled) {
        this.setAssembled(false);
        root.focus();
      }
    });
    root.addEventListener("focusout", e => {
      if (this.static) return;
      if (this.lastPointer !== "touch" && !root.contains(/** @type {Node | null} */ (e.relatedTarget)) && !root.matches(":hover")) {
        this.setAssembled(false);
      }
    });

    this.reducedMotion.addEventListener("change", () => { if (this.static) this.startLoop(); else this.layout(true); });
  }
}
